#!/usr/bin/env python3
"""Compare authoritative publication metadata; write only reviewable JSON proposals."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen
from functools import lru_cache
from lxml import html

ROOT = Path(__file__).resolve().parents[1]
EU = "https://euridice.org/specifications/"
IHE = "https://profiles.ihe.net/"
HOSTS = {"profiles.ihe.net", "ihe.net", "www.ihe.net", "euridice.org", "www.euridice.org", "hl7.eu", "www.hl7.eu"}
EU_PATHS = {
    "patient-summary": ("specifications-eu-patient-summary", "eps"),
    "medication": ("specifications-eu-medication-prescription-and-dispense", "mpd"),
    "laboratory": ("specifications-eu-laboratory-report-specification", "laboratory"),
    "imaging-report": ("specifications-imaging-report-fhir-ig", "imaging"),
    "imaging-manifest": ("mado", "imaging-manifest"),
    "hospital-discharge": ("specifications-eu-hospital-discharge-report", "hdr"),
    "health-data-api": ("eu-health-data-api", "health-data-api"),
}
STATUS = {"trial-use": "Trial Implementation", "normative": "Final Text",
          "ballot": "Public Comment", "public-comment": "Public Comment",
          "draft": "Draft", "retired": "Retired", "deprecated": "Retired"}

def clean(value):
    return " ".join(value.split())

def approved_url(url):
    p = urlparse(url)
    return p.scheme == "https" and p.hostname in HOSTS and not p.username and not p.password

@lru_cache(maxsize=64)
def get(url):
    if not approved_url(url):
        raise ValueError("Ukjent kildevert")
    req = Request(url, headers={"User-Agent": "IHE-Norge-profile-monitor/1.0"})
    with urlopen(req, timeout=25) as resp:
        if not approved_url(resp.geturl()):
            raise ValueError("Uventet omdirigering")
        data = resp.read(4_000_001)
        if len(data) > 4_000_000:
            raise ValueError("Kilden er for stor")
        return data

def tree(source):
    return html.fromstring(get(source))

def text(node):
    return clean(node.text_content())

def exact_code(value, code):
    # A profile with a suffix such as "(XCPD) Health Data Locator" is not the original.
    pat = r"\(" + re.escape(code) + r"\)(?:\s*(?:Release\s+[\w.-]+(?:\s+Support for FHIR R\d+)?|Rev\.?\s+[\w.-]+|Profile|[-–]\s*(?:Added|Deprecated|Retired|Revised|Published|see Volume).*)?)$"
    return bool(re.search(pat, clean(value), re.I))

def state(section):
    name = text(section).lower()
    if name.startswith("technical framework") and "to be developed" not in name:
        return "Final Text"
    if name.startswith("supplements for trial implementation"):
        return "Trial Implementation"
    if name.startswith("public comment"):
        return "Public Comment"
    return None

def domain_status(doc, short, source_url, domain):
    candidates = []
    for heading in doc.xpath("//h2"):
        status = state(heading)
        if not status:
            continue
        scope = heading.getparent()
        if "callout" not in scope.get("class", "").split():
            continue
        for item in scope.xpath(".//li"):
            anchors = item.xpath("./a")
            label = text(anchors[0]) if anchors else text(item)
            if not exact_code(label, short):
                continue
            # Skip nested alternate FHIR releases; the main canonical publication is observed.
            href = anchors[0].get("href", "") if anchors else ""
            if href and not approved_url(urljoin(IHE+domain+"/",href)):
                continue
            match = re.search(r"\b(?:Release|Rev\.?)\s+([0-9][\w.-]*)", label)
            date = re.search(r"\b(?:Published|Revised)\s+(\d{4}-\d{2}-\d{2})", text(item))
            retired = bool(re.search(r"\b(?:Deprecated|Retired)\b", label, re.I))
            candidates.append({"status": "Retired" if retired else status,
                               "version": match.group(1) if match else None,
                               "date": date.group(1) if date else None,
                               "publication": urljoin(IHE+domain+"/",href) if href else IHE+domain+"/",
                               "source": IHE+domain+"/"})
    if domain == "ITI":
        toc_url = IHE + "ITI/TF/Volume1/index.html"
        toc = tree(toc_url)
        for a in toc.xpath("//a[@href]"):
            if re.fullmatch(r"ch-\d+\.html", a.get("href", "")) and exact_code(text(a), short):
                retired = bool(re.search(r"\b(?:Deprecated|Retired)\b", text(a), re.I))
                candidates.append({"status": "Retired" if retired else "Final Text",
                                   "version": None, "date": None, "publication": urljoin(toc_url,a.get("href")), "source": toc_url})
    # Conflicts are not resolved by ranking statuses.
    if not candidates:
        raise ValueError("Ingen entydig profiloppføring i domenets publikasjonsoversikt")
    if len({x["status"] for x in candidates}) != 1:
        raise ValueError("Motstridende status i publikasjonsoversikten")
    if len({(x["publication"], x["version"]) for x in candidates}) != 1:
        # Prefer the explicitly unversioned canonical HTML guide when parallel
        # releases have the same maturity; the package history verifies current.
        root = package_root(source_url)
        primary = [x for x in candidates if root and x["publication"] in (root, root+"index.html")]
        if len(primary) == 1:
            return primary[0]
        raise ValueError("Flere aktuelle publikasjonsoppføringer")
    return candidates[0]

def package_root(url):
    p = urlparse(url)
    parts = p.path.strip("/").split("/")
    if p.hostname == "profiles.ihe.net" and len(parts) >= 2 and parts[1] != "TF":
        return IHE + "/".join(parts[:2]) + "/"
    return None

def package_info(root, prefix):
    source = root + "package-list.json"
    obj = json.loads(get(source))
    if not str(obj.get("package-id", "")).lower().startswith(prefix):
        raise ValueError("Uventet pakke-ID")
    canonical = obj.get("canonical", "").replace("http:", "https:", 1).rstrip("/")
    # Some publishers use www/no-www interchangeably.
    if canonical.replace("https://www.", "https://") != root.rstrip("/").replace("https://www.", "https://"):
        raise ValueError("Pakkens kanoniske adresse stemmer ikke")
    entries = [x for x in obj["list"] if x.get("current") is True and x.get("status") != "ci-build" and x.get("version") != "current"]
    if len(entries) != 1:
        raise ValueError("Ingen entydig merket gjeldende publisert pakke")
    row = entries[0]
    publication = str(row.get("path", "")).replace("http:", "https:", 1)
    if not approved_url(publication) or not publication.rstrip("/").startswith(canonical + "/") and publication.rstrip("/") != canonical:
        raise ValueError("Uventet versjonsadresse")
    version, date, status = str(row.get("version", "")), str(row.get("date", "")), str(row.get("status", ""))
    if not re.fullmatch(r"[0-9][0-9A-Za-z.+-]{0,59}", version) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date) or not re.fullmatch(r"[a-z-]{1,30}", status):
        raise ValueError("Ugyldige pakkemetadata")
    return {"version": version, "date": date, "package_status": status, "version_url": publication, "version_source": source}

def eu_status(doc, slug):
    matches = set()
    for card in doc.xpath("//div[contains(concat(' ',normalize-space(@class),' '),' spec-button ')]"):
        links = card.xpath(".//a[@href]")
        if not any(urlparse(a.get("href")).path.rstrip("/") == "/" + slug and urlparse(a.get("href")).hostname in {"euridice.org","www.euridice.org"} for a in links):
            continue
        for p in card.xpath(".//p"):
            label = text(p).lstrip("🟢🟡⚪🔴🟠🔵 ").strip()
            if label.lower() in {"ballot","draft","published","ihe-mado additions ballot","retired","withdrawn"}:
                matches.add(label)
    if len(matches) != 1:
        raise ValueError("Ingen entydig status i EURIDICEs spesifikasjonskort")
    return {"status": matches.pop(), "source": EU, "publication": "https://euridice.org/"+slug+"/"}

def front(path):
    out = {}
    content = path.read_text(encoding="utf-8").split("---",2)[1]
    for field in ("short","domain","source_url"):
        m = re.search(r"^" + field + r":\s*(.*?)\s*$",content,re.M)
        if not m: raise ValueError("Mangler "+field)
        out[field] = m.group(1).strip('"\'')
    return out

def collect(root, previous):
    result = json.loads(json.dumps(previous))
    warnings = []
    profiles = sorted((root/"_profiles").glob("*.md"))
    guides = json.loads((root/"_data/eu_guides.json").read_text(encoding="utf-8"))["guides"]
    for path in profiles:
        key = path.stem
        try:
            meta = front(path)
            domain = {"Pharmacy":"PHARM"}.get(meta["domain"],meta["domain"])
            if domain not in {"ITI","RAD","PCC","PHARM","PaLM"}: raise ValueError("Ikke konfigurert domene")
            row = domain_status(tree(IHE+domain+"/"),meta["short"],meta["source_url"],domain)
            # Only attempt package history where a known FHIR guide has this resource.
            package = package_root(row["publication"])
            if package and key in {"balp","mado","mcsd","mhd","mpd","pdqm","pixm","qedm"}:
                info = package_info(package,"ihe.")
                if STATUS.get(info["package_status"]) != row["status"]:
                    raise ValueError("IHE-domenets status og FHIR-pakkens status er forskjellige")
                if row["version"] and row["version"] != info["version"]:
                    raise ValueError("IHE-domenets og FHIR-pakkens versjonsnumre er forskjellige")
                row.update(info)
            result["ihe"][key] = {k:v for k,v in row.items() if v is not None}
        except Exception as exc:
            warnings.append(f"IHE {key}: {type(exc).__name__}: {str(exc)[:160]}. Tidligere verdier beholdes.")
    for guide in guides:
        key = guide["id"]
        try:
            slug, package = EU_PATHS[key]
            row = eu_status(tree(EU),slug)
            # EU roadmap status and HL7 package maturity are separate, even if they differ.
            try:
                row.update(package_info("https://hl7.eu/fhir/"+package+"/","hl7.fhir.eu."))
            except Exception as exc:
                warnings.append(f"EU {key}: versjonskilde {type(exc).__name__}: {str(exc)[:160]}. Tidligere versjonsverdier beholdes.")
                for attr in ("version","date","package_status","version_url","version_source"):
                    if attr in previous["eu"].get(key,{}):
                        row[attr] = previous["eu"][key][attr]
            result["eu"][key] = row
        except Exception as exc:
            warnings.append(f"EU {key}: {type(exc).__name__}: {str(exc)[:160]}. Tidligere verdier beholdes.")
    return result,warnings,len(profiles),len(guides)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,default=ROOT)
    args=parser.parse_args()
    root=args.root
    data=root/"_data/profile_status.json"
    previous=json.loads(data.read_text(encoding="utf-8"))
    result,warnings,n_ihe,n_eu=collect(root,previous)
    changes=[]
    for kind in ("ihe","eu"):
        for key,row in sorted(result[kind].items()):
            old=previous[kind].get(key,{})
            if old!=row:
                delta=[f"{attr}: {old.get(attr,'—')} → {row.get(attr,'—')}" for attr in sorted(old.keys()|row.keys()) if old.get(attr)!=row.get(attr)]
                changes.append(f"{kind.upper()} {key}: "+"; ".join(delta))
    report=["Profilvakt – IHE Norge",f"Kontrollert: {n_ihe} IHE-profiler og {n_eu} EU-guider.",f"Forslag: {len(changes)}. Varsler: {len(warnings)}.","","Foreslåtte endringer:",*(changes or ["Ingen."]),"","Kilder som krever manuell kontroll:",*(warnings or ["Ingen."]),"","Ingen data publiseres før pull request er gjennomgått og slått sammen. Kontroller også eventuelle statuspåstander i fagtekstene."]
    (root/"profilecheck-report.txt").write_text("\n".join(report)+"\n",encoding="utf-8")
    data.write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    fingerprint=hashlib.sha256(data.read_bytes()).hexdigest()[:16]
    (root/"profilecheck-result.json").write_text(json.dumps({"changes":len(changes),"warnings":len(warnings),"fingerprint":fingerprint}),encoding="utf-8")
    print("\n".join(report))
if __name__=="__main__":
    main()
