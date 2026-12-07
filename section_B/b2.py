import sqlite3

# (i)
db = "college.db"

def getconnection():
    con = sqlite3.connect(db)
    return con 

def search_students(text: str):
    con = getconnection()
    try:
        # Escape LIKE wildcards so they also work as literal search text.
        text = text.replace("!", "!!").replace("%", "!%").replace("_", "!_")
        return con.execute(
            "SELECT name, city FROM students WHERE name LIKE ? ESCAPE '!'",
            (f"%{text}%",),
        ).fetchall()
    finally:
        con.close()

if __name__ == "__main__":
    print(search_students("ra"))

# (ii) Concatenation lets a quote end the name literal. The rest can change
# the WHERE condition or cause a syntax error. A bound value stays data.