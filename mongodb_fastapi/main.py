import os
from dotenv import load_dotenv
from fastapi import FastAPI
from pymongo import MongoClient

load_dotenv()

app = FastAPI()

#MongoDB Connection
client = MongoClient(os.getenv("db_string"))

#Select Database
db = client[os.getenv("db_name")]

# Select Collection
students_collection = db[os.getenv("collection_name")]


@app.get("/health_check")
def check_health():
    try:
        client.admin.command("ping")

        return {
            "message": "MongoDB connected sucessfully"
        }
    except Exception as e:
        return {
            "message" : "MongoDB connection failed",
            "Error" : str(e)
        }
   