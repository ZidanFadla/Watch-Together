import os
import smtplib
from datetime import datetime
from email.message import EmailMessage

from config import OUTBOX_DIR, SMTP_FROM, SMTP_HOST, SMTP_PASSWORD, SMTP_PORT, SMTP_TLS, SMTP_USER


def send_verification_email(to_email, code):
    subject = "Kode Login Watch Together"
    body = (
        "Halo,\n\n"
        f"Kode verifikasi login kamu adalah: {code}\n\n"
        "Masukkan kode ini di halaman verifikasi untuk masuk.\n"
    )
    return _send_email(to_email, subject, body, demo_label=f"verification code: {code}")


def send_login_notification_email(to_email, ip_address="-"):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    subject = "Notifikasi Login Watch Together"
    body = (
        "Halo,\n\n"
        "Akun kamu berhasil login ke aplikasi Watch Together.\n\n"
        f"Waktu login: {timestamp}\n"
        f"IP client: {ip_address}\n\n"
        "Jika ini memang kamu, email ini hanya sebagai notifikasi.\n"
    )
    return _send_email(to_email, subject, body, demo_label="login notification")


def _send_email(to_email, subject, body, demo_label):
    if SMTP_HOST and SMTP_USER and SMTP_PASSWORD:
        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = SMTP_FROM
        message["To"] = to_email
        message.set_content(body)

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as smtp:
            if SMTP_TLS:
                smtp.starttls()
            smtp.login(SMTP_USER, SMTP_PASSWORD)
            smtp.send_message(message)
        return "smtp"

    os.makedirs(OUTBOX_DIR, exist_ok=True)
    log_path = os.path.join(OUTBOX_DIR, "emails.log")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_path, "a", encoding="utf-8") as outbox:
        outbox.write(f"[{timestamp}] To: {to_email}\nSubject: {subject}\n{body}\n---\n")
    print(f"[EMAIL DEMO] To {to_email} | {demo_label}")
    return "outbox"
