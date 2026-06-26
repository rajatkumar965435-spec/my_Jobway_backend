# from pydantic import BaseModel,EmailStr

# class Register(BaseModel):
#     firstname: str
#     # lastname : str
#     # phone : str
#     # educationqualification : str
#     email : EmailStr
#     password : str


from pydantic import BaseModel, EmailStr
# from fastapi import HTTPException

class Register(BaseModel):
    firstname: str
    email: EmailStr
    password: str
