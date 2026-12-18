from pydantic import BaseModel, EmailStr, Field, field_validator

class Register(BaseModel):
    firstname: str
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, password: str) -> str:
        if not any(char.islower() for char in password):
            raise ValueError("Password must contain a lowercase letter")
        if not any(char.isupper() for char in password):
            raise ValueError("Password must contain an uppercase letter")
        if not any(char.isdigit() for char in password):
            raise ValueError("Password must contain a number")
        return password
