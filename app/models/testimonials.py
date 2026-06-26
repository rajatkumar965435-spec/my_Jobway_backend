from pydantic import BaseModel

class Testimonials(BaseModel):
    name : str
    designation : str
    description : str
    image : str


