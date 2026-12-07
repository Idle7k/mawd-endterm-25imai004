import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

db = Path(__file__).with_name("college.db")

def getconnection():
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    return con 

class Student(BaseModel):
    name: str
    course: str
    city: str
    marks: int = Field(ge=0, le=100)
    

@app.put("/students/{student_id}")
def put_student(student_id: int, student: Student):
    con = getconnection()

    try: 
        data = student.model_dump()
        cursor = con.execute("""
            UPDATE students SET name = ?,
            course = ?,
            city =?,
            marks = ? WHERE id = ?
            """,(
                data["name"],
                data["course"],
                data["city"],
                data["marks"],
                student_id 
                ))
        
        con.commit()
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404,detail="no student found")
        
        row = con.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
        return dict(row)
        
    finally:
        con.close()


#THE STATUS CODE 422 IS RETURNED when "marks: 150"