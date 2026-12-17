#!/usr/bin/env python3
"""Send the result to the IHE Norge shared mailbox via authenticated SMTP."""
import csv
import os
import smtplib
import ssl
import socket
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
    stage = "konfigurasjon"
    client = None
    accepted = False
    try:
        port = int(os.getenv("SMTP_PORT") or "587")
        if port not in (465, 587):
            raise ValueError("SMTP_PORT must be 465 or 587")
        host = os.environ["SMTP_HOST"].strip()
        username = os.environ["SMTP_USERNAME"].strip()
        sender = os.environ["SMTP_FROM"].strip()
        password = os.environ["SMTP_PASSWORD"]
        is_gmail = host.lower() == "smtp.gmail.com"
        print("SMTP: port", port, "– Gmail-server:", "ja" if is_gmail else "nei")
        if is_gmail:
            print("SMTP: brukernavn og avsender samsvarer:", "ja" if username.lower() == sender.lower() else "nei")
            print("SMTP: app-passord har forventet format:", "ja" if len(password) == 16 and not any(c.isspace() for c in password) else "nei")
        stage = "DNS-oppslag"
        socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        print("SMTP: DNS-oppslag OK")
        context = ssl.create_default_context()
        # Keep all identifiers, network addresses and server-response text out of public logs.
        class DiagnosticSSL(smtplib.SMTP_SSL):
            def _get_socket(self, host, port, timeout):
                nonlocal stage
                stage = "TCP-forbindelse og TLS"
                sock = super()._get_socket(host, port, timeout)
                print("SMTP: TCP og TLS OK")
                stage = "SMTP-hilsen"
                return sock
        class DiagnosticSMTP(smtplib.SMTP):
            def _get_socket(self, host, port, timeout):
                nonlocal stage
                stage = "TCP-forbindelse"
                sock = super()._get_socket(host, port, timeout)
                print("SMTP: TCP OK")
                stage = "SMTP-hilsen"
                return sock
        if port == 465:
            client = DiagnosticSSL(host, port, timeout=25, context=context)
        else:
            client = DiagnosticSMTP(host, port, timeout=25)
        print("SMTP: serverhilsen OK")
        stage = "EHLO"
        code, _ = client.ehlo()
        if code != 250:
            raise smtplib.SMTPHeloError(code, b"EHLO failed")
        if port == 587:
            stage = "STARTTLS"
            client.starttls(context=context)
            print("SMTP: TLS OK")
            stage = "EHLO etter TLS"
            code, _ = client.ehlo()
            if code != 250:
                raise smtplib.SMTPHeloError(code, b"EHLO failed")
        print("SMTP: EHLO OK")
        stage = "autentisering"
        client.login(username, password)
        print("SMTP: autentisering OK")
        stage = "utsending"
        refused = client.send_message(compose(sender))
        if refused:
            raise RuntimeError("Recipient rejected")
        accepted = True
        summary_notice("E-postrapport akseptert av SMTP-server for levering til " + RECIPIENT + ".")
        return 0
    except Exception as exc:
        code = getattr(exc, "smtp_code", None)
        detail = "SMTP-kode " + str(code) if isinstance(code, int) else type(exc).__name__
        summary_notice("E-postrapport kunne ikke sendes. Trinn: " + stage + " (" + detail + ").")
        return 1
    finally:
        if client is not None:
            try:
                client.quit()
            except (OSError, smtplib.SMTPException):
                client.close()
                if accepted:
                    print("SMTP: avslutning av forbindelsen feilet etter at rapporten var akseptert.")

if __name__ == "__main__":
    raise SystemExit(main())
