import os
from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()

app = FastAPI()

@app.get("/health_check")
def check_health():
    return {
        "message": "Server is running"
    }