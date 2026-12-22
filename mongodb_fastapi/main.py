import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pymongo import MongoClient
from pydantic import BaseModel
from bson import ObjectId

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

@app.get("/student/{student_id}")
def get_student(student_id: str):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=404,
            detail="Student not found!"
        )

    student = students_collection.find_one({
        "_id" : ObjectId(student_id)
    })

    return format_student(student)

@app.put("/students/{student_id}")
def update_student(student_id: str, student: Student):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=404,
            detail="Student not found!"
        )

    student = student.model_dump()

    result = students_collection.update_one(
        {"_id" : ObjectId(student_id)},
        {"$set": student}
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Studennt not found!"
        )
    return {
        "Message" : "Student updated sucessfully!"
    }

@app.patch("/students/{student_id}")
def updateStudent(student_id: str, student: UpdateStudent):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=404,
            detail="Student not found!"
        )

    existing_student = students_collection.find_one({
        "_id" : ObjectId(student_id)
    })

    if existing_student is None:
        raise HTTPException(
                    status_code=404,
                    detail="Student not found!"
                )

    if student.name is not None:
        students_collection.update_one(
            {"_id" : ObjectId(student_id)},
            {"$set" :{"name": student.name}}
        )

    if student.email is not None:
            students_collection.update_one(
                {"_id" : ObjectId(student_id)},
                {"$set" :{"email" : student.email}}
            )

    if student.course is not None:
            students_collection.update_one(
                {"_id" : ObjectId(student_id)},
                {"$set" :{"email" : student.course}}
            )

    return {
            "Message" : "Student updated sucessfully!"
        }

@app.delete("/students/{student_id}")
def delete_student(student_id: str):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=404,
            detail="Invalid id!"
        )

    result = students_collection.find_one({
        "_id" : ObjectId(student_id)
    })

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found!"
        )

    students_collection.delete_one({
        "_id" : ObjectId(student_id)
    })

    return {
        "message" : "Student deleted sucessfully!"
    }
