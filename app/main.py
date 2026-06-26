from fastapi import FastAPI,HTTPException,status,Depends
from app.models.contact import Contact
import smtplib
from app.models.email_model import EmailRequest
from dotenv import load_dotenv
import os
from app.config.database import contact,ourteam,testimonials,users_collection
from app.models.ourteam import Ourteam
from app.models.testimonials import Testimonials
from app.models.register import Register
from app.models.login import Login
from app.auth import  hash_password,verify_password, create_access_token, decode_token
# from fastapi.security import  HTTPAuthorizationCredentials


load_dotenv()

mail= os.getenv("MAIL")
passcode=os.getenv("PASSCODE")

app=FastAPI()
@app.get("/")
def root():
    return "Welcome to fastapi"

async def send_mail(request: EmailRequest, data: Contact):
    message = f"""Subject: {request.subject}

Name: {data.name}
Email: {data.email}
Phone: {data.phone}
Subject: {data.subject}
Message: {data.message}
"""

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as connection:
            connection.starttls()
            connection.login(user=mail, password=passcode)
            connection.sendmail(
                from_addr=mail,
                to_addrs=request.recipient,
                msg=message
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"fail to send mail: {str(e)}")
    

@app.post("/contactform")
async def contactform(data: Contact):

    contact.insert_one(data.model_dump())

    request = EmailRequest(
        subject="New Contact Form Submission",
        recipient="rajatkumar965435@gmail.com"
    )

    await send_mail(request, data)

    return {
        "status": 200,
        "msg": "mail sent successfully",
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
        raise HTTPException(status_code=status.HTTP_302_FOUND, message="team already exist")
    
    newteam= ourteam.insert_one(data.model_dump())
    print(newteam)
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
    newtestimonials=testimonials.insert_one(data.model_dump())
    if not newtestimonials:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,message="testimonals  not added")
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



@app.post("/register", tags=["connection"])
def register(user: Register):
    # Check if email already exists in the database
    existing_user = users_collection.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="User exists")

    # Insert the new user
    users_collection.insert_one({
        "firstname": user.firstname,
        "email": user.email,
        "password": hash_password(user.password),
    })

    return {"message": "User registered"}

@app.post("/login",tags=["conection"])
def login(user: Login):
    existing_user1 = users_collection.find_one({"email": user.email})
    if not existing_user1 or not verify_password(user.password, existing_user1["password"]):
        raise HTTPException(status_code=401, detail="Invalid details")

    token = create_access_token({"sub": user.email})
    return {"access_token": token} 