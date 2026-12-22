#!/usr/bin/env python3
"""Send review notification through the existing Gmail API credentials."""
import base64
import json
import os
from email.message import EmailMessage
from pathlib import Path
from urllib.parse import urlencode
from email_gmail import REQUIRED, RECIPIENT, TOKEN_URL, SEND_URL, post, summary_notice

def main():
    missing = [x for x in REQUIRED if not os.getenv(x,"").strip()]
    if missing:
        summary_notice("Profilvakt: e-post ikke sendt. Manglende konfigurasjon: "+", ".join(missing))
        return 1
    run = f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    pr = os.getenv("PROFILE_PR_URL","").strip()
    report = Path("profilecheck-report.txt")
    body = report.read_text(encoding="utf-8") if report.exists() else "Kontrollen kunne ikke fullføres. Se kjøringen."
    body += "\n\nGodkjenning: " + (pr or "Ingen ny pull request bekreftet. Se kjøringen.") + "\nKjøring: "+run+"\n"
    try:
        token=post(TOKEN_URL,urlencode({
            "client_id":os.environ["GMAIL_CLIENT_ID"].strip(),
            "client_secret":os.environ["GMAIL_CLIENT_SECRET"].strip(),
            "refresh_token":os.environ["GMAIL_REFRESH_TOKEN"].strip(),
            "grant_type":"refresh_token"}).encode("ascii"),
            {"Content-Type":"application/x-www-form-urlencoded"})["access_token"]
        msg=EmailMessage()
        msg["From"]=os.environ["GMAIL_FROM"].strip()
        msg["To"]=RECIPIENT
        msg["Subject"]="IHE Norge – profilvakt – oppfølging"
        msg.set_content(body)
        reply=post(SEND_URL,json.dumps({"raw":base64.urlsafe_b64encode(msg.as_bytes()).decode("ascii")}).encode("utf-8"),
                   {"Authorization":"Bearer "+token,"Content-Type":"application/json"})
        if not reply.get("id"): raise RuntimeError("Mangler melding-ID")
        summary_notice("Profilvakt: e-post akseptert av Gmail API for "+RECIPIENT)
        return 0
    except Exception as exc:
        summary_notice("Profilvakt: e-post kunne ikke bekreftes sendt ("+type(exc).__name__+").")
        return 1
if __name__=="__main__":
    raise SystemExit(main())
