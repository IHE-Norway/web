"""Notify the shared mailbox on incomplete import or failed deployment."""
import os
import json
import base64
from email.message import EmailMessage
from pathlib import Path
from urllib.parse import urlencode
from email_gmail import REQUIRED, RECIPIENT, TOKEN_URL, SEND_URL, post, summary_notice

def main():
    if any(not os.getenv(k,"").strip() for k in REQUIRED):
        summary_notice("Arrangementsvakt: Gmail-konfigurasjon mangler.")
        return 1
    report=Path("eventwatch-report.txt")
    run=f"https://github.com/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    try:
        token=post(TOKEN_URL,urlencode({
            "client_id":os.environ["GMAIL_CLIENT_ID"].strip(),
            "client_secret":os.environ["GMAIL_CLIENT_SECRET"].strip(),
            "refresh_token":os.environ["GMAIL_REFRESH_TOKEN"].strip(),
            "grant_type":"refresh_token"}).encode("ascii"),{"Content-Type":"application/x-www-form-urlencoded"})["access_token"]
        msg=EmailMessage()
        msg["From"]=os.environ["GMAIL_FROM"].strip()
        msg["To"]=RECIPIENT
        msg["Subject"]="IHE Norge – arrangementsvakt – oppfølging"
        msg.set_content((report.read_text() if report.exists() else "Kjøringen kunne ikke fullføres.")+"\n\nKontroller kilde og publisering: "+run)
        result=post(SEND_URL,json.dumps({"raw":base64.urlsafe_b64encode(msg.as_bytes()).decode("ascii")}).encode("utf-8"),{"Authorization":"Bearer "+token,"Content-Type":"application/json"})
        if not result.get("id"): raise RuntimeError("Mangler melding-ID")
        summary_notice("Arrangementsvakt: e-post akseptert av Gmail API.")
        return 0
    except Exception as exc:
        summary_notice("Arrangementsvakt: e-post ikke bekreftet ("+type(exc).__name__+").")
        return 1
if __name__=="__main__": raise SystemExit(main())
