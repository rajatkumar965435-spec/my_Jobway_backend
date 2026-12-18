import os
from pathlib import Path
from dotenv import load_dotenv
from pymongo import MongoClient


load_dotenv(dotenv_path=Path(__file__).resolve().parents[2] / ".env")

mongo_uri = os.getenv("MONGO_URI")
if not mongo_uri:
    raise RuntimeError("MONGO_URI is missing. Add it to the backend .env file.")

client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
db = client["testdb"]
contact = db["enquiry"]
ourteam = db["ourteam"]
testimonials = db["testimonials"]
users_collection = db["users"]