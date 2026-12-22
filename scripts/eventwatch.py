#!/usr/bin/env python3
"""Import authoritative public event metadata; never execute remote content."""
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo
from lxml import html

FEED = "https://euridice.org/?post_type=tribe_events&ical=1&eventDisplay=list"
WEBINARS = "https://www.ihe-europe.net/IHE_Europe_Webinars"
DATA = Path("_data/external_events.json")
REPORT = Path("eventwatch-report.txt")
OSLO = ZoneInfo("Europe/Oslo")
MONTHS = "January February March April May June July August September October November December".split()
MONTH = "|".join(MONTHS + [m[:3] for m in MONTHS])
DATE_RE = re.compile(r"\b(?:(\d{1,2})(?:st|nd|rd|th)?\s+("+MONTH+r")\.?|("+MONTH+r")\.?\s+(\d{1,2})(?:st|nd|rd|th)?),?\s+(20\d{2})\b", re.I)
TIME_RE = re.compile(r"\b([01]?\d|2[0-3]):([0-5]\d)\s*[-–—]\s*([01]?\d|2[0-3]):([0-5]\d)\b")

def clean(s, limit=300):
    return " ".join(s.split())[:limit]

def fetch(url):
    with urlopen(Request(url, headers={"User-Agent":"IHE-Norge-Eventwatch/1.0 (+https://github.com/IHE-Norway/web)","Accept":"text/calendar,text/html;q=0.9,*/*;q=0.1"}), timeout=40) as res:
        body = res.read(2_000_001)
        if len(body) > 2_000_000:
            raise ValueError("Kilde for stor")
        return body.decode("utf-8-sig")

def unescape(s):
    return re.sub(r"\\([nN,;\\])", lambda m: " " if m[1].lower()=="n" else m[1], s)

def date_value(value, params):
    if re.fullmatch(r"\d{8}", value):
        return datetime.strptime(value,"%Y%m%d").date(), None
    dt = datetime.strptime(value.rstrip("Z"), "%Y%m%dT%H%M%S")
    tzid = params.get("TZID", "").strip('"')
    if value.endswith("Z"):
        dt = dt.replace(tzinfo=timezone.utc)
    elif tzid:
        dt = dt.replace(tzinfo=ZoneInfo(tzid))
    else:
        # A floating time has no verified timezone.
        return dt.date(), None
    dt = dt.astimezone(OSLO)
    return dt.date(), dt.strftime("%H:%M")

def parse_ical(body):
    body = re.sub(r"\r?\n[ \t]", "", body)
    lines = body.splitlines()
    if not lines or lines[0].strip()!="BEGIN:VCALENDAR" or lines[-1].strip()!="END:VCALENDAR":
        raise ValueError("Ikke gyldig iCalendar-respons")
    events, fields, depth = [], None, 0
    for line in lines:
        if line == "BEGIN:VEVENT":
            if fields is not None: raise ValueError("Ugyldig VEVENT")
            fields, depth = {}, 0
        elif fields is not None and line == "END:VEVENT":
            if depth: raise ValueError("Ufullstendig VEVENT")
            if fields.get("STATUS", ("",{}))[0].upper() == "CANCELLED":
                fields = None
                continue
            if any(k in fields for k in ("RRULE","RECURRENCE-ID","RDATE","EXDATE")):
                raise ValueError("Gjentakende arrangement krever manuell vurdering")
            start, time = date_value(*fields["DTSTART"])
            end, endtime = date_value(*fields["DTEND"]) if "DTEND" in fields else (start,None)
            if "DTEND" in fields and re.fullmatch(r"\d{8}",fields["DTEND"][0]):
                end -= timedelta(days=1)  # all-day DTEND is exclusive
            if end < start: raise ValueError("Sluttdato før startdato")
            title = clean(unescape(fields["SUMMARY"][0]))
            uid = fields["UID"][0]
            if not title or not uid: raise ValueError("Mangler tittel eller UID")
            url = fields.get("URL", ("",{}))[0].strip()
            parsed = urlsplit(url)
            if parsed.scheme != "https" or parsed.hostname not in ("euridice.org","www.euridice.org") or not parsed.path.startswith("/event/"):
                url = "https://euridice.org/events/"
            events.append(dict(id="euridice:"+uid, title=title,event_date=start.isoformat(),event_end=end.isoformat(),event_time=time or "",event_end_time=endtime or "",venue=clean(unescape(fields.get("LOCATION",("",{}))[0])),source="EURIDICE",external_url=url))
            fields = None
        elif fields is not None:
            if line.startswith("BEGIN:"): depth += 1
            elif line.startswith("END:"): depth -= 1
            elif depth == 0 and ":" in line:
                key, value = line.split(":",1)
                name,*parts = key.split(";")
                params = dict(p.split("=",1) for p in parts if "=" in p)
                fields[name.upper()] = (value,params)
    if fields is not None: raise ValueError("Ufullstendig kalender")
    return events

def parse_webinars(body):
    doc = html.fromstring(body)
    if not any("ihe-europe webinars" in clean(h.text_content()).lower() for h in doc.xpath("//h1")):
        raise ValueError("Webinarsiden kunne ikke identifiseres")
    # The site publishes announcements in blockquotes before its webinar archive.
    blocks = doc.xpath("//blockquote[not(ancestor::blockquote)]")
    events = []
    recognized = False
    for block in blocks:
        current = None
        for node in block.xpath(".//h2|.//h3|.//h4|.//p[not(ancestor::li)]|.//li[not(descendant::li)]"):
            line = clean(node.text_content(), 2000)
            dates = list(DATE_RE.finditer(line))
            if node.tag in ("h2","h3","h4") and not dates and line.lower() not in ("coming soon","register now","upcoming webinars",""):
                current = clean(line)
            if not dates:
                continue
            if not current:
                raise ValueError("Fant dato uten webinartittel")
            if len(dates)>1:
                raise ValueError("Flere datoer i samme webinarlinje – må kontrolleres")
            m = dates[0]
            month = next(i for i,n in enumerate(MONTHS,1) if n.lower().startswith((m[2] or m[3]).lower()))
            start = date(int(m[5]),month,int(m[1] or m[4]))
            recognized = True
            ts = TIME_RE.search(line)
            # Keep site time unspecified unless source explicitly gives CET/CEST.
            time, endtime = "", ""
            if ts and re.search(r"\b(?:CET|CEST)\b",line):
                time = f"{int(ts[1]):02}:{ts[2]}"
                endtime = f"{int(ts[3]):02}:{ts[4]}"
            title = current
            part = re.search(r"\bPart\s+[IVX]+\b",line,re.I)
            if part and part[0].lower() not in title.lower(): title += " – "+part[0]
            key = normalize(title)
            events.append(dict(id="ihe:"+key+":"+start.isoformat(),title=title,event_date=start.isoformat(),event_end=start.isoformat(),event_time=time,event_end_time=endtime,venue="Nettbasert",source="IHE Europe",external_url=WEBINARS))
    if not recognized:
        # Empty announcement only when the familiar page also explicitly says no upcoming events.
        if not re.search(r"\b(no upcoming (?:events|webinars)|no webinars scheduled|coming soon)\b", " ".join(clean(b.text_content()) for b in blocks),re.I):
            raise ValueError("Ingen lesbare webinardatoer i kunngjøringsfeltet")
    return events

def normalize(title):
    return " ".join(re.findall(r"\w+",title.lower()))

def equivalent(a,b):
    if a["event_date"] != b["event_date"]: return False
    def words(s):
        return set(normalize(s).split())-{"webinar","part","i","ii","iii","the","a","and","europe","euridice","week"}
    x,y = words(a["title"]),words(b["title"])
    return bool(x and y and (x == y or len(x&y)>=4 and len(x&y)/len(x|y)>=0.7))

def merge(old, current, today):
    records = {e["id"]:e for e in old if e["event_end"] < today}
    records.update({e["id"]:e for e in current})
    # Drop superseded date-based IDs for the same webinar, while keeping distinct historical sessions.
    return sorted(records.values(),key=lambda e:(e["event_date"],e["title"],e["id"]))

def combine(by_source):
    items=[]
    for source in ("EURIDICE","IHE Europe"):
        for row in by_source[source]:
            if any(equivalent(row,e) for e in items): continue
            e=dict(row)
            if "connectathon" in e["title"].lower() and "2027" in e["title"] and e["event_date"].startswith("2027"):
                e["editorial_url"]="/nyheter/arrangementer/connectathon-2027/"
            items.append(e)
    return sorted(items,key=lambda e:(e["event_date"],e["title"],e["id"]))

def main():
    today = datetime.now(OSLO).date().isoformat()
    existing = json.loads(DATA.read_text()) if DATA.exists() else {"sources":{"EURIDICE":[],"IHE Europe":[]},"items":[]}
    sources = existing["sources"]
    warnings, report = [], ["Arrangementsvakt – "+today]
    for name, url, parse in (("EURIDICE",FEED,parse_ical),("IHE Europe",WEBINARS,parse_webinars)):
        try:
            rows = parse(fetch(url))
            if len({e["id"] for e in rows}) != len(rows):
                raise ValueError("Dupliserte ID-er i kilden")
            # An unexpectedly empty feed must not erase still-current events.
            if name=="EURIDICE" and not rows and any(e["event_end"]>=today for e in sources[name]):
                raise ValueError("Tom kalender med tidligere kommende arrangementer")
            if name == "IHE Europe":
                # The announcement page often retains obsolete dates even after rescheduling.
                # Do not build a historical archive from that page.
                sources[name] = [e for e in rows if e["event_end"] >= today]
            else:
                sources[name] = merge(sources[name],rows,today)
            report.append(f"{name}: {len(rows)} kildeoppføringer")
        except Exception as exc:
            warnings.append(f"{name}: {type(exc).__name__} – sist kjente data beholdes")
    # Keep source-specific snapshots so one source failure does not suppress the other.
    sources["IHE Europe"] = [e for e in sources["IHE Europe"] if e["event_end"] >= today]
    items = combine(sources)
    result = {"sources":sources,"items":items}
    DATA.parent.mkdir(parents=True,exist_ok=True)
    DATA.write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    report += [f"Kommende/pågående: {sum(e['event_end']>=today for e in items)}",*warnings]
    REPORT.write_text("\n".join(report)+"\n",encoding="utf-8")
    print(REPORT.read_text(),end="")
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"],"a",encoding="utf-8") as f: f.write("## Arrangementsvakt\n\n"+"\n\n".join(report)+"\n")
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"],"a") as f: f.write(f"warnings={len(warnings)}\n")
    return 0

if __name__=="__main__":
    sys.exit(main())
