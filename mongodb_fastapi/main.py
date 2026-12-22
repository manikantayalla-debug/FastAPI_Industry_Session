import os
from dotenv import load_dotenv
from fastapi import FastAPI
from pymongo import MongoClient
from pydantic import BaseModel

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

class Student(BaseModel):
    name : str
    email : str
    course : str

class UpdateStudent(BaseModel):
    name : str | None = None
    email : str | None = None
    course : str | None = None


def format_student(student):

    return {
        "id" : str(student["_id"]),
        "name" : student["name"],
        "email" : student["email"],
        "course" : student["course"]
    }


@app.post("/students")
def create_student(student: Student):

    student_data = student.model_dump()

    result = students_collection.insert_one(student_data)

    return {
        "message" : "Student created sucessfully",
        "student_id" : str(result.inserted_id)
    }

@app.get("/students")
def get_students():

    result = students_collection.find()

    students = []

    for x in result:
        students.append(format_student(x))

    return students