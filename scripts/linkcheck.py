#!/usr/bin/env python3
"""Check the external HTTP(S) links of our published, static website."""
from __future__ import annotations
import csv
import ipaddress
import os
import re
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict, deque
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

TIMEOUT = 12
MAX_PAGES = 500
MAX_LINKS = 1000
MAX_HTML = 4 * 1024 * 1024
AGENT = "IHE-Norway-Linkcheck/1.0 (+https://github.com/IHE-Norway/web)"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}

def config_url():
    config = Path("_config.yml").read_text(encoding="utf-8")
    def setting(key):
        match = re.search(r"^" + key + r":[ \t]*([^\r\n]*)", config, re.M)
        if not match:
            raise ValueError(f"Mangler {key} i _config.yml")
        return match[1].strip().strip("\"'")
    base = setting("baseurl").strip("/")
    return setting("url").rstrip("/") + ("/" + base if base else "") + "/"

def canonical(url):
    return urllib.parse.urldefrag(url)[0]

def public_http(url):
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Ikke offentlig HTTP(S)-adresse")
    if parsed.port not in (None, 80, 443):
        raise ValueError("Ikke standard HTTP(S)-port")
    addresses = socket.getaddrinfo(parsed.hostname, parsed.port or (443 if parsed.scheme == "https" else 80), type=socket.SOCK_STREAM)
    if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses):
        raise ValueError("Ikke-offentlig IP-adresse")
    return url

class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        public_http(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def request(url, body=False):
    public_http(url)
    opener = urllib.request.build_opener(SafeRedirect())
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "*/*"})
    with opener.open(req, timeout=TIMEOUT) as response:
        content = response.read(MAX_HTML + 1) if body else b""
        if len(content) > MAX_HTML:
            raise ValueError("HTML/XML over størrelsesgrensen")
        return response.status, response.geturl(), response.headers.get_content_type(), content

class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hrefs = []
    def handle_starttag(self, tag, attrs):
        if tag in ("a", "area"):
            self.hrefs.extend(v for k, v in attrs if k == "href" and v)

def classify(code, final, original):
    if 200 <= code < 300:
        return "Omdirigert" if final != original else "OK"
    if code in (404, 410):
        return "Brutt"
    if code in (401, 403, 429) or code >= 500:
        return "Må undersøkes"
    return "Må undersøkes"

def check_link(url):
    for attempt in range(2):
        try:
            code, final, _, _ = request(url)
            status = classify(code, final, url)
            return status, str(code), final, ""
        except urllib.error.HTTPError as exc:
            code = exc.code
            if attempt == 0 and (code in (408, 429) or code >= 500):
                exc.close()
                time.sleep(2)
                continue
            final = exc.geturl()
            exc.close()
            return classify(code, final, url), str(code), final, str(exc.reason)
        except (OSError, ValueError, urllib.error.URLError) as exc:
            if attempt == 0:
                time.sleep(2)
                continue
            return "Må undersøkes", "–", "", str(exc)
    raise AssertionError("unreachable")

def site_scope(root, url):
    a, b = urllib.parse.urlsplit(root), urllib.parse.urlsplit(url)
    prefix = a.path.rstrip("/")
    return a.netloc == b.netloc and b.scheme in ("http", "https") and (b.path == prefix or b.path.startswith(prefix + "/"))

def crawl(root):
    pending = deque([root])
    seen, pages, external, notes = set(), set(), defaultdict(set), []
    # Sitemap also covers pages that cannot be reached through navigation.
    try:
        _, final, _, raw = request(urllib.parse.urljoin(root, "sitemap.xml"), body=True)
        xml = ET.fromstring(raw)
        locs = [el.text.strip() for el in xml.findall("s:url/s:loc", NS) if el.text]
        if not locs:
            raise ValueError("Ingen sideadresser i sitemap")
        pending.extend(canonical(u) for u in locs if site_scope(root, u))
    except (OSError, ValueError, ET.ParseError, urllib.error.URLError) as exc:
        notes.append(f"Sitemap ikke tilgjengelig; gjennomgår navigerbare sider: {exc}")
    while pending and len(seen) < MAX_PAGES:
        url = pending.popleft()
        if url in seen:
            continue
        seen.add(url)
        try:
            _, final, kind, raw = request(url, body=True)
            if not site_scope(root, final):
                notes.append(f"Intern side omdirigerer ut av nettstedet: {url} → {final}")
                external[final].add(url)
                continue
            if kind not in ("text/html", "application/xhtml+xml"):
                continue
            pages.add(canonical(final))
            parser = Links()
            parser.feed(raw.decode("utf-8", errors="replace"))
            for href in parser.hrefs:
                try:
                    target = canonical(urllib.parse.urljoin(final, href.strip()))
                    parsed = urllib.parse.urlsplit(target)
                except ValueError:
                    notes.append(f"Ugyldig lenke på {canonical(final)}")
                    continue
                if parsed.scheme not in ("http", "https"):
                    continue
                if site_scope(root, target):
                    # Only HTML page candidates; PDF/ZIP/images on this site are not crawl targets.
                    if not re.search(r"\.(?:pdf|zip|png|jpe?g|gif|svg|webp|css|js|docx?|xlsx?|pptx?|xml)$", parsed.path, re.I):
                        if target not in seen:
                            pending.append(target)
                else:
                    external[target].add(canonical(final))
        except (OSError, ValueError, urllib.error.URLError) as exc:
            notes.append(f"Intern side kunne ikke leses: {url}: {exc}")
    if pending:
        notes.append(f"Sidegrense ({MAX_PAGES}) nådd; gjennomgangen er ufullstendig.")
    if not pages:
        notes.append("Ingen HTML-sider kunne leses.")
    return pages, external, notes

def md(value):
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("|", "&#124;").replace("\n", " ")

def main():
    root = (sys.argv[1] if len(sys.argv) > 1 else config_url()).rstrip("/") + "/"
    public_http(root)
    pages, external, notes = crawl(root)
    urls = sorted(external)
    if len(urls) > MAX_LINKS:
        notes.append(f"Lenkegrense ({MAX_LINKS}) nådd; gjennomgangen er ufullstendig.")
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(zip(urls[:MAX_LINKS], pool.map(check_link, urls[:MAX_LINKS])))
    counts = defaultdict(int)
    with open("linkcheck-report.csv", "w", encoding="utf-8-sig", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["Status", "HTTP", "Ekstern URL", "Endelig URL", "Merknad", "Kildeside"])
        for url, (status, code, final, reason) in results:
            counts[status] += 1
            for source in sorted(external[url]):
                writer.writerow([status, code, url, final, reason, source])
    summary = ["# Lenkesjekk – IHE Norge", "", f"Nettsted: {md(root)}", "",
               f"HTML-sider gjennomgått: **{len(pages)}** · Unike eksterne lenker testet: **{len(results)}**", "",
               "| OK | Omdirigert | Brutt (404/410) | Må undersøkes |", "|---:|---:|---:|---:|",
               f"| {counts['OK']} | {counts['Omdirigert']} | {counts['Brutt']} | {counts['Må undersøkes']} |", ""]
    if notes:
        summary.extend(["## Merknader om dekning", *["- " + md(n) for n in notes], ""])
    summary.extend(["## Lenker som trenger oppfølging", "", "| Status | HTTP | Lenke / endelig adresse | Finnes på |",
                    "|---|---|---|---|"])
    review = [(u, v) for u, v in results if v[0] != "OK"]
    if not review:
        summary.append("| Ingen funn | – | – | – |")
    for url, (status, code, final, reason) in review[:100]:
        dest = f"{md(url)}" + (f" → {md(final)}" if final and final != url else "") + (f" ({md(reason)})" if reason else "")
        sources = sorted(external[url])
        summary.append(f"| {md(status)} | {md(code)} | {dest} | {'<br>'.join(md(s) for s in sources[:6])}" + (f" (+{len(sources)-6} i CSV)" if len(sources) > 6 else "") + " |")
    summary.extend(["", "Komplett CSV-rapport med alle lenker og kildesider: artifact **lenkerapport**.", "",
                    "HTTP 404/410 regnes som brutt; omdirigeringer og tilgangsblokkeringer, tidsavbrudd og andre feil krever vurdering.",
                    "En 2xx-respons bekrefter at en adresse svarer, ikke at innholdet er korrekt. Fragmenter og e-postlenker er ikke testet."])
    report = "\n".join(summary) + "\n"
    print(report)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as stream:
            stream.write(report)
    return 1 if notes or counts["Brutt"] or counts["Må undersøkes"] else 0

if __name__ == "__main__":
    sys.exit(main())
