from pydantic import BaseModel,EmailStr

class Resetpassword(BaseModel):
    email : EmailStr