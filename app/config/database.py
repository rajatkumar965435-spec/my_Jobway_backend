from  pymongo import MongoClient
import os
from dotenv import  load_dotenv

client = MongoClient(os.getenv("MONGO_URI"))
db = client["testdb"]
contact = db["enquiry"]
ourteam =db["ourteam"]
testimonials = db["testimonials"]
users_collection= db["users"]