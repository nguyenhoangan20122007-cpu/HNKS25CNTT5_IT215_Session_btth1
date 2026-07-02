from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]


class Course(BaseModel):
    code: str
    name: str
    duration: int
    fee: float


def find_course(course_id: int):
    for course in courses:
        if course["id"] == course_id:
            return course
    return None


@app.post("/courses", status_code=201)
def create_course(course: Course):
    if course.code.strip() == "":
        raise HTTPException(status_code=400, detail="Course code cannot be empty")
    if course.name.strip() == "":
        raise HTTPException(status_code=400, detail="Course name cannot be empty")
    if course.duration <= 0:
        raise HTTPException(status_code=400, detail="Duration must be greater than 0")
    if course.fee <= 0:
        raise HTTPException(status_code=400, detail="Fee must be greater than 0")
    for item in courses:
        if item["code"].lower() == course.code.lower():
            raise HTTPException(status_code=400, detail="Course code already exists")
    new_id = max(item["id"] for item in courses) + 1
    new_course = {
        "id": new_id,
        "code": course.code,
        "name": course.name,
        "duration": course.duration,
        "fee": course.fee
    }
    courses.append(new_course)
    return {
        "message": "Create course successfully",
        "data": new_course
    }


@app.get("/courses")
def get_courses(
    keyword: str = "",
    min_fee: float = 0,
    max_fee: float = 0
):
    result = courses

    if keyword:
        result = [
            course for course in result
            if keyword.lower() in course["name"].lower()
            or keyword.lower() in course["code"].lower()
        ]

    if min_fee:
        result = [
            course for course in result
            if course["fee"] >= min_fee
        ]

    if max_fee:
        result = [
            course for course in result
            if course["fee"] <= max_fee
        ]

    return result


@app.get("/courses/{course_id}")
def get_course_detail(course_id: int):
    course = find_course(course_id)

    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    return course


@app.put("/courses/{course_id}")
def update_course(course_id: int, course: Course):
    old_course = find_course(course_id)

    if not old_course:
        raise HTTPException(status_code=404, detail="Course not found")
    if course.code.strip() == "":
        raise HTTPException(status_code=400, detail="Course code cannot be empty")
    if course.name.strip() == "":
        raise HTTPException(status_code=400, detail="Course name cannot be empty")
    if course.duration <= 0:
        raise HTTPException(status_code=400, detail="Duration must be greater than 0")
    if course.fee <= 0:
        raise HTTPException(status_code=400, detail="Fee must be greater than 0")
    for item in courses:
        if item["id"] != course_id and item["code"].lower() == course.code.lower():
            raise HTTPException(status_code=400, detail="Course code already exists")

    old_course["code"] = course.code
    old_course["name"] = course.name
    old_course["duration"] = course.duration
    old_course["fee"] = course.fee

    return {
        "message": "Update course successfully",
        "data": old_course
    }


@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    course = find_course(course_id)

    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    courses.remove(course)

    return {
        "message": "Delete course successfully",
        "data": course
    }