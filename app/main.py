from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI,HTTPException,status,Depends
from fastapi.middleware.cors import CORSMiddleware
from app.models.contact import Contact
from email.message import EmailMessage
import smtplib
import logging
import ssl
import json
from urllib import request as urllib_request
from urllib.error import HTTPError, URLError
from app.models.email_model import EmailRequest
import os
from app.config.database import contact,ourteam,testimonials,users_collection
from app.models.ourteam import Ourteam
from app.models.testimonials import Testimonials
from app.models.register import Register
from app.models.login import Login
from app.auth import  hash_password,verify_password, create_access_token, decode_token



mail = (os.getenv("MAIL") or "").strip()
passcode = "".join((os.getenv("PASSCODE") or "").split())
logger = logging.getLogger(__name__)

app=FastAPI()
allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "FRONTEND_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return "Welcome to fastapi"

async def send_mail(request: EmailRequest, data: Contact):
    resend_api_key = (os.getenv("RESEND_API_KEY") or "").strip()
    if resend_api_key:
        payload = json.dumps({
            "from": (os.getenv("RESEND_FROM_EMAIL") or "onboarding@resend.dev").strip(),
            "to": [request.recipient],
            "subject": request.subject,
            "text": (
                f"Name: {data.name}\n"
                f"Email: {data.email}\n"
                f"Phone: {data.phone}\n"
                f"Subject: {data.subject}\n"
                f"Message: {data.message}\n"
            ),
        }).encode("utf-8")
        headers = {
            "Authorization": f"Bearer {resend_api_key}",
            "Content-Type": "application/json",
        }

        def send_with_resend():
            api_request = urllib_request.Request(
                "https://api.resend.com/emails",
                data=payload,
                headers=headers,
                method="POST",
            )
            with urllib_request.urlopen(api_request, timeout=20) as response:
                if response.status not in (200, 201):
                    raise HTTPException(
                        status_code=status.HTTP_502_BAD_GATEWAY,
                        detail="Resend rejected the email.",
                    )

        try:
            await __import__("asyncio").to_thread(send_with_resend)
            return
        except HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            logger.exception("Resend API rejected the email")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Resend rejected the email: {body}",
            ) from e
        except URLError as e:
            logger.exception("Resend API connection failed")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Could not connect to the Resend email API.",
            ) from e

    if not mail or not passcode:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Email is not configured. Set MAIL and PASSCODE in the backend .env file.",
        )

    message = EmailMessage()
    message["Subject"] = request.subject
    message["From"] = mail
    message["To"] = request.recipient
    message.set_content(
        f"""Name: {data.name}
Email: {data.email}
Phone: {data.phone}
Subject: {data.subject}
Message: {data.message}
"""
    )

    try:
        try:
            with smtplib.SMTP("smtp.gmail.com", 587, timeout=50) as connection:
                connection.starttls()
                connection.login(user=mail, password=passcode)
                connection.send_message(message)
        except (smtplib.SMTPConnectError, smtplib.SMTPServerDisconnected, TimeoutError, OSError):
            logger.warning("Gmail SMTP on port 587 failed; retrying with SSL on port 465", exc_info=True)
            with smtplib.SMTP_SSL(
                "smtp.gmail.com",
                465,
                timeout=20,
                context=ssl.create_default_context(),
            ) as connection:
                connection.login(user=mail, password=passcode)
                connection.send_message(message)
    except smtplib.SMTPAuthenticationError as e:
        logger.exception("Gmail SMTP authentication failed")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gmail rejected the credentials. Use the Gmail account address and its current 16-character App Password.",
        ) from e
    except (smtplib.SMTPConnectError, smtplib.SMTPServerDisconnected, TimeoutError, OSError) as e:
        logger.exception("Gmail SMTP failed on ports 587 and 465")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Could not connect to Gmail SMTP on ports 587 or 465. Check network access to smtp.gmail.com.",
        ) from e
    except smtplib.SMTPException as e:
        logger.exception("Gmail SMTP rejected the email")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gmail SMTP rejected the email. Check the recipient and SMTP configuration.",
        ) from e
    

@app.post("/contactform")
async def contactform(data: Contact):

    inserted_contact = contact.insert_one(data.model_dump())
    if not inserted_contact.acknowledged:
        raise HTTPException(status_code=500, detail="Contact could not be saved")

    request = EmailRequest(
        subject="New Contact Form Submission",
        recipient="rajatkumar965435@gmail.com"
    )

    email_sent = True
    notification_error = None
    try:
        await send_mail(request, data)
    except HTTPException as error:
        email_sent = False
        notification_error = str(error.detail)
        logger.warning(
            "Contact record %s was saved, but email notification failed: %s",
            inserted_contact.inserted_id,
            notification_error,
        )

    return {
        "status": 200,
        "msg": "Contact saved successfully",
        "email_sent": email_sent,
        "notification_error": notification_error,
    }

@app.post("/send-mail")
async def send_mail_api(request: EmailRequest, data: Contact):
    await send_mail(request, data)
    return {"msg": "Mail sent successfully"}

@app.post("/ourteam",tags=["ourteam"])
async def add_our_team(data: Ourteam):
    isteamexist=ourteam.find_one({"email":data.email})
    print(isteamexist)

    if isteamexist:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Team member already exists")
    
    newteam = ourteam.insert_one(data.model_dump())
    if not newteam.acknowledged:
        raise HTTPException(status_code=500, detail="Team member could not be saved")

    return({
        "message":"team added sucesfully"
    })

@app.get("/ourteam",tags=["ourteam"])
async def get_all_team():
    getallteam=ourteam.find()
    print(getallteam)
    allteamdata = list(getallteam)
    print(allteamdata)

    for doc in allteamdata:
        doc["_id"] = str(doc["_id"])
    
    return({
        "message":"get all team fetched ",
        "data": allteamdata
    })

@app.post("/testimonials",tags=["testimonials"])
async def add_testimonials(data : Testimonials):
    newtestimonials=testimonials.insert_one(data.model_dump(mode="json"))
    if not newtestimonials.acknowledged:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Testimonial could not be saved")
    return({
        "status": status.HTTP_200_OK,
        "msg": "testimonals added sucessfully"
        
    })

@app.get("/testimonials",tags=["testimonials"])
async def all_testimonials():
    alltestimonals=testimonials.find()

    if not alltestimonals:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,message="testimonals  not found")
  
    testimonalslist = list(alltestimonals)
    for doc in testimonalslist:
        doc["_id"] = str(doc["_id"])

    return({
        "status":status.HTTP_200_OK,
        "msg":  "testimonals found sucessfully",
        "data": testimonalslist
    })

@app.post("/register", tags=["connection"], status_code=status.HTTP_201_CREATED)
def register(user: Register):

    existing_user = users_collection.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="User exists")

    inserted_user = users_collection.insert_one({
        "firstname": user.firstname,
        "email": user.email,
        "password": hash_password(user.password),
    })

    if not inserted_user.acknowledged:
        raise HTTPException(status_code=500, detail="User could not be saved")

    return {
        "status": status.HTTP_201_CREATED,
        "message": "User registered",
        "id": str(inserted_user.inserted_id),
    }

@app.post("/login",tags=["connection"])
def login(user: Login):
    existing_user1 = users_collection.find_one({"email": user.email})
    if not existing_user1 or not verify_password(user.password, existing_user1["password"]):
        raise HTTPException(status_code=401, detail="Invalid details")

    token = create_access_token({"sub": user.email})
    return {"access_token": token} 