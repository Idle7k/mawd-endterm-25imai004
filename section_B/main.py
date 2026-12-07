from fastapi import FastAPI
import sqlite3

app = FastAPI()

db = "college.db"

def getconnection():
    con = sqlite3.connect(db)
    return con 

def create_table():
    cur = getconnection().cursor()
    cur.execute('''
    CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    course TEXT,
    city TEXT,
    marks INTEGER CHECK(marks >= 0 AND marks <= 100)
    )
    ''')

create_table()
students = [('Aman' , 'BSc','Jaipur',78),
            ('Priya' , 'BCA','Pali',88),
            ('Rahul' , 'BSc','Jodhpur',45),
            ('Sneha' , 'BSc','Pali',92),
            ('Karan' , 'BCA','Jaipur',30),
            ('Meera' , 'BCA','Udaipur',67),
            ]

def populate_table():
    con = getconnection()
    cur = con.cursor()
    cur.executemany("INSERT INTO students (name, course, city, marks) VALUES (?,?,?,?)",students)
    con.commit()
    con.close()

def checkq2():
    con = getconnection()
    cur = con.cursor()
    print(cur.execute("SELECT COUNT(*) FROM students").fetchone()[0])
    
    con.close()

checkq2()




