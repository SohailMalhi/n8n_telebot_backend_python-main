import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

CLICKUP_DEFAULT_SPACE_ID =  os.getenv("DEFAULT_CLICKUP_SPACE_ID", "90181411248")

@dataclass
class QdrantConfig:
    url: str = os.getenv("QDRANT_URL", "localhost")
    port: int = int(os.getenv("QDRANT_PORT", 6333))
    api_key: str = os.getenv("QDRANT_API_TOKEN")
    collection_name = "my_books"

@dataclass
class EmailConfig:
    host: str = os.getenv("EMAIL_HOST", "imap.gmail.com")
    smtp_host: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    port: int = int(os.getenv("EMAIL_PORT", 993))  # IMAP over SSL
    username: str = os.getenv("EMAIL_USERNAME", "")
    password: str = os.getenv("EMAIL_PASSWORD", "")
    """
    Password for IMAP/SMTP
    """
    mailbox: str = os.getenv("EMAIL_MAILBOX", "INBOX")
    use_ssl: bool = os.getenv("EMAIL_USE_SSL", "true").lower() in ("1", "true", "yes")

@dataclass
class GoogleCalendarConfig:
    endpoint: str = os.getenv(
        "GOOGLE_CALENDAR_PROXY_ENDPOINT",
        "https://agohp.app.n8n.cloud/webhook/calendar/v3"
    )
    default_calendar_id = os.getenv("DEFAULT_GOOGLE_CALENDAR_ID", "primary")

@dataclass
class TelegramBotConfig:
    # api_base_url = os.getenv("API_BASE_URL", "http://localhost:8000")
    api_base_url = "http://127.0.0.1:8000"

@dataclass
class BaserowConfig:
    api_key = os.getenv("BASEROW_API_TOKEN")
