#!/usr/bin/env python3
"""Send the result to the IHE Norge shared mailbox via Gmail API."""
import csv
import os
import base64
import json
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from collections import Counter
from email.message import EmailMessage
from pathlib import Path

RECIPIENT = "post@ihe-norge.no"
CSV = Path("linkcheck-report.csv")
REQUIRED = ("GMAIL_CLIENT_ID", "GMAIL_CLIENT_SECRET", "GMAIL_REFRESH_TOKEN", "GMAIL_FROM")

def summary_notice(message):
    print(message)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as output:
            output.write("\n## E-postrapport\n\n" + message + "\n")

def compose(sender):
    outcome = os.getenv("LINKCHECK_OUTCOME", "unknown")
    run_url = f"{os.getenv('GITHUB_SERVER_URL', 'https://github.com')}/{os.getenv('GITHUB_REPOSITORY', 'IHE-Norway/web')}/actions/runs/{os.getenv('GITHUB_RUN_ID', '')}"
    lines = ["Automatisk lenkesjekk – IHE Norge", "",
             f"Kjøringens status: {'Fullført uten rapporterte feil' if outcome == 'success' else 'Krever oppfølging (sjekk kjøringen)'}",
             f"Detaljer: {run_url}", ""]
    counts = Counter()
    if CSV.is_file():
        with CSV.open(encoding="utf-8-sig", newline="") as stream:
            unique = {}
            for row in csv.DictReader(stream):
                unique[row["Ekstern URL"]] = row["Status"]
            counts.update(unique.values())
        lines.extend([f"Unike eksterne lenker: {sum(counts.values())}",
                      f"OK: {counts['OK']}", f"Omdirigert: {counts['Omdirigert']}",
                      f"Brutt: {counts['Brutt']}", f"Må undersøkes: {counts['Må undersøkes']}",
                      "", "Vedlagt er fullstendig CSV med adresser, status og kildesider. Se GitHub Actions for eventuelle dekningsmerknader."])
    else:
        lines.append("Ingen CSV-rapport ble opprettet. Se GitHub Actions for feildetaljer.")
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = RECIPIENT
    msg["Subject"] = "IHE Norge – lenkerapport" + (" – oppfølging nødvendig" if outcome != "success" else "")
    msg.set_content("\n".join(lines))
    if CSV.is_file():
        msg.add_attachment(CSV.read_bytes(), maintype="text", subtype="csv", filename="lenkerapport.csv")
    return msg

TOKEN_URL = "https://oauth2.googleapis.com/token"
SEND_URL = "https://gmail.googleapis.com/gmail/v1/users/me/messages/send"

def post(url, data, headers):
    request = Request(url, data=data, headers=headers, method="POST")
    with urlopen(request, timeout=30) as response:
        return json.load(response)

def main():
    missing = [key for key in REQUIRED if not os.getenv(key, "").strip()]
    if missing:
        summary_notice("E-postrapport ikke sendt: Gmail API er ikke ferdig konfigurert (mangler " + ", ".join(missing) + ").")
        return 0
    stage = "OAuth-token"
    try:
        token = post(TOKEN_URL, urlencode({
            "client_id": os.environ["GMAIL_CLIENT_ID"].strip(),
            "client_secret": os.environ["GMAIL_CLIENT_SECRET"].strip(),
            "refresh_token": os.environ["GMAIL_REFRESH_TOKEN"].strip(),
            "grant_type": "refresh_token",
        }).encode("ascii"), {"Content-Type": "application/x-www-form-urlencoded"})["access_token"]
        print("Gmail API: OAuth-token OK")
        stage = "klargjøring av rapport"
        message = compose(os.environ["GMAIL_FROM"].strip())
        payload = json.dumps({"raw": base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")}).encode("utf-8")
        stage = "utsending"
        result = post(SEND_URL, payload, {
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json",
        })
        if not result.get("id"):
            raise RuntimeError("Missing message id")
        summary_notice("E-postrapport akseptert av Gmail API for levering til " + RECIPIENT + ".")
        return 0
    except HTTPError as exc:
        # Never log server response bodies or credentials.
        detail = "HTTP " + str(exc.code)
        if stage == "OAuth-token":
            try:
                reason = json.load(exc).get("error")
                if reason in ("invalid_grant", "invalid_client", "unauthorized_client", "invalid_scope"):
                    detail += " / " + reason
            except Exception:
                pass
        summary_notice("E-postrapport kunne ikke bekreftes sendt. Trinn: " + stage + " (" + detail + ").")
        return 1
    except Exception as exc:
        summary_notice("E-postrapport kunne ikke bekreftes sendt. Trinn: " + stage + " (" + type(exc).__name__ + ").")
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
