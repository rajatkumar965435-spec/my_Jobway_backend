import smtplib
import ssl
import os
from dotenv import load_dotenv

load_dotenv()

MAIL = os.getenv("MAIL", "").strip()
PASSCODE = "".join(os.getenv("PASSCODE", "").split())

if not MAIL or not PASSCODE:
    raise RuntimeError("Set MAIL and PASSCODE in the backend .env file")

try:
    print("Trying Gmail SMTP on port 587...")
    with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as server:
        server.starttls(context=ssl.create_default_context())
        server.login(MAIL, PASSCODE)
        print("SUCCESS: Login on port 587 worked.")
except Exception as port587_error:
    print(f"Port 587 failed: {type(port587_error).__name__}: {port587_error}")

    try:
        print("Trying Gmail SMTP SSL on port 465...")
        with smtplib.SMTP_SSL(
            "smtp.gmail.com",
            465,
            timeout=20,
            context=ssl.create_default_context(),
        ) as server:
            server.login(MAIL, PASSCODE)
            print("SUCCESS: Login on port 465 worked.")
    except Exception as port465_error:
        print(f"Port 465 failed: {type(port465_error).__name__}: {port465_error}")