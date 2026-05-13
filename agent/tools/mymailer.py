from datetime import date
from imap_tools import MailBox, AND
from typing import List, TypedDict
from langchain_core.tools import tool# or from langgraph.tools import tool
from helpers.config import EmailConfig
from email.message import EmailMessage
import smtplib
from pydantic import BaseModel, Field


class EmailInfoCompact(TypedDict):
    date: str
    subject: str
    text: str
    uid: str
    from_: str


class GetEmailsArgSchema(BaseModel):
    folder: str | None = Field(description="Optional. Name of the folder to look in. Defaults to INBOX", default=None)
    seen: bool | None = Field(description="Optional. 'Seen' filter value. Don't use it too much - you want to mostly have access to all emails, whether seen or unseen", default=None)
    date_gte: str | None = Field(description="Optional. Corresponding IMAP filter value. Use ISO date format: YYYY-MM-DD", default=None)
    date_lt: str | None = Field(description="Optional. Corresponding IMAP filter value. Use ISO date format: YYYY-MM-DD", default=None)
    limit: int = Field(description="Max number of emails to fetch. Make sure to make it sensible according to the date range and other filter values, be careful to not overload your own context window. For every email you will get a few metadata fields and a 200-500 char snippet of email body. You can get the full email body with 'get one' type of tool.", default=25)




@tool(
    description="This tool implements 'get many' semantics with many filters. It fetches metadata and text snippets of the last X emails that fit your filters. Returns subject, sender, date, UID, and short text snippet. Reverse ordering will be applied",
    args_schema=GetEmailsArgSchema
)
def get_emails(
    folder: str | None = 'INBOX',
    seen: bool | None = None,
    date_gte: str | None = None,
    date_lt: str | None = None,
    limit: int | None = 25
    
) -> List[EmailInfoCompact]:
    config = EmailConfig()

    search_criteria = {}

    if seen is True:
        search_criteria["seen"] = True
    elif seen is False:
        search_criteria["seen"] = False
    if date_gte:
        search_criteria["date_gte"] = date.fromisoformat(date_gte)  # means SINCE date
    if date_lt:
        search_criteria["date_lt"] = date.fromisoformat(date_lt)  # strictly before this date

    kw = {}

    if search_criteria:
        kw["criteria"] = AND(**search_criteria)

    with MailBox(host=config.host, port=config.port).login(config.username, config.password) as mailbox:
        mailbox.folder.set(folder)
        messages = mailbox.fetch(limit=limit, reverse=True, **kw)
        total_unread = len(list(mailbox.fetch(reverse=True, **kw)))
        results: List[EmailInfoCompact] = []

        for msg in messages:
            add: EmailInfoCompact = {
                "date": msg.date.isoformat() if msg.date else "",
                "subject": msg.subject,
                "text": msg.text[:200] if msg.text else "",
                "from_": msg.from_,
                "uid": msg.uid,
                "html": msg.html[:500]
            }
            results.append(add)

        return {
            "emails": results,
            "total_count": total_unread
        }

@tool(description="Lists all folders (mailboxes) available in the configured email account.")
def list_email_folders() -> List[str]:
    config = EmailConfig()

    with MailBox(host=config.host, port=config.port).login(config.username, config.password) as mailbox:
        folders_formatted = [
            f"{folder.name} (flags {folder.flags}, delim {folder.delim})" for folder in mailbox.folder.list()
        ]

        return "\n".join(folders_formatted)

@tool()
def archive_email(uids: List[str]):
    """
    Move emails by UID to an archive folder. Takes an array of UIDs. If there's no archive folder, will create one.
    """
    config = EmailConfig()

    with MailBox(host=config.host, port=config.port).login(config.username, config.password) as mailbox:
        archive_folder_name: str | None = None
        print("Archive email invoked")
        
        for folder in mailbox.folder.list():
            if '\\Archive' in folder.flags or folder.name == "Archive":
                archive_folder_name = folder.name
                break
        
        if archive_folder_name == None:
            archive_folder_name = "Archive"
            mailbox.folder.create(archive_folder_name)
            print("Archive folder not found, so just created one.")

        mailbox.folder.set('INBOX')
        try:
            result = mailbox.move(uids, archive_folder_name)
            return result
        except Exception as e:
            print("error", e)
            return e



class SendEmailArgs(BaseModel):
    to: str = Field(..., description="Recipient email address (e.g., someone@example.com)")
    subject: str = Field(..., description="Subject line of the email")
    body: str = Field(..., description="Plain text content of the email")


@tool(description="Sends an email via SMTP. Requires recipient, subject, and message.", args_schema=SendEmailArgs)
def send_email_smtp(to: str, subject: str, body: str) -> str:
    """
    Send an email via Gmail SMTP using configured credentials.
    """
    config = EmailConfig()  # expects config.username (email) and config.password (app password)

    try:
        msg = EmailMessage()
        msg["From"] = config.username
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(body)

        with smtplib.SMTP(config.smtp_host, 587) as smtp:
            smtp.starttls()
            smtp.login(config.username, config.password)
            smtp.send_message(msg)

        return f"✅ Email sent to {to}"

    except Exception as e:
        return f"❌ Failed to send email: {str(e)}"
