#!/usr/bin/env python3
"""Send the result to the IHE Norge shared mailbox via authenticated SMTP."""
import csv
import os
import smtplib
import ssl
from collections import Counter
from email.message import EmailMessage
from pathlib import Path

RECIPIENT = "post@ihe-norge.no"
CSV = Path("linkcheck-report.csv")
REQUIRED = ("SMTP_HOST", "SMTP_USERNAME", "SMTP_PASSWORD", "SMTP_FROM")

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

def main():
    missing = [key for key in REQUIRED if not os.getenv(key)]
    if missing:
        summary_notice("E-postrapport ikke sendt: SMTP er ikke ferdig konfigurert (mangler " + ", ".join(missing) + ").")
        # Keep the link-check usable until the administrator configures email.
        return 0
    try:
        port = int(os.getenv("SMTP_PORT") or "587")
        if port not in (465, 587):
            raise ValueError("SMTP_PORT must be 465 or 587")
        context = ssl.create_default_context()
        host = os.environ["SMTP_HOST"]
        if port == 465:
            client = smtplib.SMTP_SSL(host, port, timeout=25, context=context)
        else:
            client = smtplib.SMTP(host, port, timeout=25)
        with client as smtp:
            if port == 587:
                smtp.ehlo()
                smtp.starttls(context=context)
                smtp.ehlo()
            smtp.login(os.environ["SMTP_USERNAME"], os.environ["SMTP_PASSWORD"])
            refused = smtp.send_message(compose(os.environ["SMTP_FROM"]))
            if refused:
                raise RuntimeError("Recipient rejected")
        summary_notice("E-postrapport akseptert av SMTP-server for levering til " + RECIPIENT + ".")
        return 0
    except Exception as exc:
        # Avoid printing SMTP server responses or secrets in public logs.
        summary_notice("E-postrapport kunne ikke sendes (" + type(exc).__name__ + "). Kontroller SMTP-innstillingene og leverandørens logger.")
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
