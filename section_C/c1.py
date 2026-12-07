import sqlite3

db = 'library.db'

#(a)

def get_connection():
    con = sqlite3.connect(db)
    return con

def create_book_table():
    con = get_connection()
    cur = con.cursor()
    cur.execute('''
    CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT,
    copies INTEGER)
    ''')
    con.commit()
    con.close()

def create_table_issues():
    con = get_connection()
    cur = con.cursor()
    cur.execute('''
    CREATE TABLE IF NOT EXISTS issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER NOT NULL,
    student_name TEXT NOT NULL,
    issue_date TEXT NOT NULL,
    returned INTEGER CHECK(returned IN (0, 1)),
    FOREIGN KEY(book_id) REFERENCES books(id))
    ''')
    con.commit()
    con.close()

create_book_table()
create_table_issues()

#(b)

def add_book(title, author, copies):
    con = get_connection()
    cur = con.cursor()
    cur.execute("INSERT INTO books (title, author, copies) VALUES (?, ?, ?)", (title, author, copies))
    con.commit()
    con.close()

#(c)

def issue_book(book_id,student_name):
    #if a book has 0 copies, we print NOT AVAILABLE: <book title>
    con = get_connection()
    cur = con.cursor()
    cur.execute("SELECT copies FROM books WHERE id = ?", (book_id,))
    row = cur.fetchone()
    if row is None or row[0] == 0:
        print("NOT AVAILABLE")
        con.close()
        return
    cur.execute("INSERT INTO issues (book_id, student_name, issue_date, returned) VALUES (?, ?, date('now'), 0)", (book_id, student_name))
    cur.execute("UPDATE books SET copies = copies - 1 WHERE id = ?", (book_id,))
    con.commit()
    con.close()

#(d)

def return_book(issue_id):
    con = get_connection()
    cur = con.cursor()
    cur.execute("SELECT book_id FROM issues WHERE id = ? AND returned = 0", (issue_id,))
    row = cur.fetchone()
    if row is None:
        print("Either no book issued or book already returned")
        con.close()
        return
    book_id = row[0]
    cur.execute("UPDATE issues SET returned = 1 WHERE id = ?", (issue_id,))
    cur.execute("UPDATE books SET copies = copies + 1 WHERE id = ?", (book_id,))
    con.commit()
    con.close()

#(e)

def report(): 
    con = get_connection()
    cur = con.cursor()
    cur.execute("SELECT title, copies FROM books")
    books = cur.fetchall()
    for book in books:
        print(f"{book[0]} - {book[1]} copies are available")
    cur.execute('''
    SELECT student_name || '-' || title FROM issues JOIN books ON issues.book_id = books.id WHERE returned = 0
    ''')
    issues = cur.fetchall()
    for issue in issues:
        print(issue[0])
    con.close()

#(f)

add_book("Python Basics", "Rao", 2)
add_book("SQL Guide", "Mehta" , 1)
add_book("Web Dev", "Khan", 3)

issue_book(1, "Aman")
issue_book(2, "Priya")  
issue_book(2, "Rahul")
issue_book(1, "Sneha")

return_book(1)
return_book(1)
report()
