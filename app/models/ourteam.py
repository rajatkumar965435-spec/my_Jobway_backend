from pydantic import BaseModel,EmailStr

class Ourteam(BaseModel):
    name : str
    designation : str
    email : EmailStr