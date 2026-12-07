import sqlite3
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI()
app.mount("/static", StaticFiles(directory=Path(__file__).with_name("static")))

templates = Jinja2Templates(directory=Path(__file__).with_name("templates"))
db = Path(__file__).with_name("college.db")

def getconnection():
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    return con 

@app.get("/students/{student_id}", response_class=HTMLResponse)
def get_student(student_id: int, request: Request):
    con = getconnection()
    try:
        student = con.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()
        if student is None:
            return templates.TemplateResponse(request, "not_found.html", status_code=404)
        return templates.TemplateResponse(request, "detail.html", {"student": student})
    finally:
        con.close()


