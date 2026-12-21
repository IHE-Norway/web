#!/usr/bin/env python3
"""Validate SEO and indexing policy against built HTML; no network requests."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, urljoin, unquote
import json
import re
import sys
import xml.etree.ElementTree as ET


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ''
        self.in_title = False
        self.in_schema = False
        self.schema = []
        self.metadata = {}
        self.canonicals = []
        self.images_without_alt = 0
        self.h1 = 0
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if fields.get('id'):
            self.ids.add(fields['id'])
        if tag == 'a' and fields.get('href'):
            self.links.append(fields['href'])
        if tag == 'title':
            self.in_title = True
        elif tag == 'meta':
            key = fields.get('name') or fields.get('property')
            if key:
                self.metadata.setdefault(key.lower(), []).append(fields.get('content', ''))
        elif tag == 'link' and fields.get('rel') == 'canonical':
            self.canonicals.append(fields.get('href', ''))
        elif tag == 'img' and 'alt' not in fields:
            self.images_without_alt += 1
        elif tag == 'h1':
            self.h1 += 1
        elif tag == 'script' and fields.get('type') == 'application/ld+json':
            self.in_schema = True
            self.schema.append('')

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False
        elif tag == 'script':
            self.in_schema = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.in_schema:
            self.schema[-1] += data


def config_value(config, key):
    # The repository uses simple, top-level scalar values for these settings.
    m = re.search(r'^' + re.escape(key) + r':[ \t]*([^\r\n]*)', config, flags=re.M)
    return m.group(1).strip().strip('"\'') if m else ''


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else '_site')
    config = Path('_config.yml').read_text(encoding='utf-8')
    url = config_value(config, 'url')
    production = config_value(config, 'production_url')
    baseurl = config_value(config, 'baseurl').rstrip('/')
    launch = config_value(config, 'indexable') == 'true' and url == production and url.startswith('https://') and 'github.io' not in url
    expected_base = url.rstrip('/') + baseurl
    problems = []
    titles = Counter()
    descriptions = Counter()
    seen = {}
    types = set()
    pages = {}

    files = sorted(root.rglob('*.html'))
    if not files:
        print('SEO-feil: ingen genererte HTML-sider.')
        return 1
    for file in files:
        rel = file.relative_to(root).as_posix()
        parser = Page()
        parser.feed(file.read_text(encoding='utf-8'))
        def check(condition, msg):
            if not condition:
                problems.append(f'{rel}: {msg}')
        expected_path = '/' + rel
        if expected_path.endswith('/index.html'):
            expected_path = expected_path[:-len('index.html')]
        expected_url = expected_base + expected_path
        check(parser.canonicals == [expected_url], 'canonical mangler, er duplisert eller feil')
        title = parser.title.strip()
        check(bool(title), 'tittel mangler')
        titles[title] += 1
        desc = parser.metadata.get('description', [])
        check(len(desc) == 1 and bool(desc[0].strip()), 'metabeskrivelse mangler eller er duplisert')
        if desc:
            descriptions[desc[0].strip()] += 1
        check(parser.h1 == 1, 'siden må ha én H1')
        check(parser.images_without_alt == 0, 'bilde mangler alt-attributt')
        robots = parser.metadata.get('robots', [])
        noindex = len(robots) == 1 and 'noindex' in [x.strip().lower() for x in robots[0].split(',')]
        check(len(robots) == 1, 'robots-meta mangler eller er duplisert')
        if not launch or rel in ('404.html', 'nyheter/2026/12/17/nettsted-prototype/index.html'):
            check(noindex, 'påkrevd noindex mangler')
        else:
            check(noindex or 'index' in [x.strip() for x in robots[0].split(',')] if robots else False, 'ugyldig robots-policy')
        for key in ('og:title', 'og:description', 'og:url', 'og:image', 'og:image:alt', 'twitter:card'):
            check(len(parser.metadata.get(key, [])) == 1 and bool(parser.metadata[key][0]), f'{key} mangler eller er duplisert')
        check(parser.metadata.get('og:url') == [expected_url], 'og:url er feil')
        for schema in parser.schema:
            try:
                parsed = json.loads(schema)
                if parsed.get('@context') != 'https://schema.org' or not parsed.get('@type'):
                    raise ValueError('mangler context/type')
                types.add(parsed['@type'])
            except (ValueError, AttributeError) as exc:
                problems.append(f'{rel}: ugyldig JSON-LD: {exc}')
        seen[expected_url] = (noindex, rel)
        pages[expected_url] = parser

    # Check local destinations and reachability independently of the XML sitemap.
    graph = {u: set() for u in pages}
    for source, parser in pages.items():
        for href in parser.links:
            target = urlsplit(urljoin(source, href))
            if target.scheme not in ('http', 'https') or target.netloc != urlsplit(url).netloc:
                continue
            path = unquote(target.path)
            if path.endswith('/index.html'):
                path = path[:-len('index.html')]
            dest = target.scheme + '://' + target.netloc + path
            if dest not in pages and dest + '/' in pages:
                dest += '/'
            if dest in pages:
                graph[source].add(dest)
                if target.fragment and unquote(target.fragment) not in pages[dest].ids:
                    problems.append(f'{source}: manglende anker {href}')
            elif path.startswith(baseurl + '/') and not (root / path[len(baseurl):].lstrip('/')).is_file():
                problems.append(f'{source}: intern lenke uten mål {href}')
    reached = set()
    pending = [expected_base + '/']
    while pending:
        current = pending.pop()
        if current in reached:
            continue
        reached.add(current)
        pending.extend(graph.get(current, set()) - reached)
    for orphan in sorted(set(pages) - reached - {expected_base + '/404.html'}):
        problems.append(f'Side uten navigerbar inngang: {orphan}')

    for value, count in titles.items():
        if count > 1:
            problems.append(f'Duplisert sidetittel: {value}')
    for value, count in descriptions.items():
        if count > 1:
            problems.append(f'Duplisert metabeskrivelse: {value}')

    for required in ('Organization', 'WebSite', 'BreadcrumbList'):
        if required not in types:
            problems.append(f'Strukturerte data mangler: {required}')
    try:
        sitemap = ET.parse(root / 'sitemap.xml')
        locs = [x.text for x in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
        if len(locs) != len(set(locs)):
            problems.append('sitemap.xml: dupliserte adresser')
        if set(locs) - seen.keys():
            problems.append('sitemap.xml: adresser uten tilhørende HTML-side')
        expected = {u for u, (ni, rel) in seen.items() if rel != '404.html' and (not launch or not ni)}
        if set(locs) != expected:
            problems.append('sitemap.xml: samsvarer ikke med sidene og indekseringspolicyen')
    except (OSError, ET.ParseError) as exc:
        problems.append(f'sitemap.xml: {exc}')
    robots_path = root / 'robots.txt'
    if not robots_path.is_file():
        problems.append('robots.txt mangler')
    else:
        robots_txt = robots_path.read_text(encoding='utf-8')
        if re.search(r'^\s*Disallow:\s*/\s*$', robots_txt, flags=re.M | re.I):
            problems.append('robots.txt blokkerer tilgang til noindex-meta')
        sitemap_lines = re.findall(r'^\s*Sitemap:\s*(\S+)', robots_txt, flags=re.M | re.I)
        if sitemap_lines != ([expected_base + '/sitemap.xml'] if launch else []):
            problems.append('robots.txt: feil sitemap-policy')

    print(f'SEO-kontroll: {len(files)} HTML-sider, {sum(ni for ni, _ in seen.values())} med noindex. Indeksering: {"produksjon" if launch else "avslått"}.')
    if problems:
        print('\n'.join(problems))
        return 1
    print('OK: titler, metadata, canonical, JSON-LD, sitemap, internlenker, navigerbarhet og robots-policy.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
