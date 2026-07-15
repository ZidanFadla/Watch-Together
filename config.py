import os


BASE_DIR = os.path.abspath(os.path.dirname(__file__))


def _load_dotenv(path):
    if not os.path.exists(path):
        return

    with open(path, "r", encoding="utf-8") as env_file:
        for line in env_file:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            os.environ.setdefault(key, value)


_load_dotenv(os.path.join(BASE_DIR, ".env"))

UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
OUTBOX_DIR = os.path.join(BASE_DIR, "outbox")
LOG_DIR = os.path.join(BASE_DIR, "logs")
DB_PATH = os.path.join(BASE_DIR, "watch_together.db")

SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-this")

TCP_HOST = os.environ.get("TCP_HOST", "127.0.0.1")
TCP_PORT = int(os.environ.get("TCP_PORT", "9001"))

UDP_HOST = os.environ.get("UDP_HOST", "127.0.0.1")
UDP_CHUNK_SIZE = int(os.environ.get("UDP_CHUNK_SIZE", "8192"))
UDP_PACKET_DELAY = float(os.environ.get("UDP_PACKET_DELAY", "0.001"))

SMTP_HOST = os.environ.get("SMTP_HOST", "")
SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
SMTP_FROM = os.environ.get("SMTP_FROM", SMTP_USER or "watch-together@example.local")
SMTP_TLS = os.environ.get("SMTP_TLS", "1") == "1"
