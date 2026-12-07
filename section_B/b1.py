import sqlite3

db = "college.db"

def getconnection():
    con = sqlite3.connect(db)
    return con 

def avg_bycity():
    con = getconnection()
    try:
        return con.execute("""
            SELECT city, COUNT(*), AVG(marks) AS avg_marks FROM students GROUP BY city ORDER BY avg_marks DESC
        """).fetchall()
    finally:
        con.close()


for city, count, average in avg_bycity():
    print(f"{city}: students={count}, average marks={average}")




