import sqlite3
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()

folder = Path(__file__).parent
db = folder / "college.db"
app.mount("/static", StaticFiles(directory=folder / "static"))

@app.get("/")
def index():
    return FileResponse(folder / "templates" / "index.html")

def getconnection():
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    return con 

@app.get("/students")
def get_students(city: str | None = None, min_marks: int | None = None):
    con = getconnection()
    try:
        query = "SELECT * FROM students WHERE 1=1"
        params = []
        if city is not None:
            query += " AND city = ?"
            params.append(city)
        if min_marks is not None:
            query += " AND marks >= ?"
            params.append(min_marks)
        return [dict(row) for row in con.execute(query, params)]
    finally:
        con.close()

# /students?city=Pali&min_marks=90 returns Sneha (92).
