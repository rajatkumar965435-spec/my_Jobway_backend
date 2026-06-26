from pydantic import BaseModel,EmailStr

class Contact(BaseModel):
    name: str
    phone: str
    email: EmailStr
    subject: str
    message: str



