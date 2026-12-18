from pydantic import BaseModel, HttpUrl

class Testimonials(BaseModel):
    name : str
    designation : str
    description : str
    image: HttpUrl


