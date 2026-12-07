import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
import hashlib
import secrets

app = FastAPI()

db = Path(__file__).with_name("shop.db")

def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    hashed = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, 100000
    )
    return salt.hex() + ":" + hashed.hex()

def verify_password(password: str, saved: str) -> bool:
    try:
        salt_hex, saved_hash = saved.split(":", 1)
        salt = bytes.fromhex(salt_hex)
    except (AttributeError, ValueError):
        return False

    calculated_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, 100000
    ).hex()
    return secrets.compare_digest(calculated_hash, saved_hash)

#(A)
def getconnection():
    con = sqlite3.connect(db)
    return con 

class User(BaseModel):
    username: str = Field(min_length=6)
    password: str = Field(min_length=6)
    role: str = Field(min_length=1)

class Book(BaseModel):
    title: str
    author: str
    price: float

    model_config = ConfigDict(
        str_min_length=1,
        str_strip_whitespace=True,
        validate_assignment=True,
    )
def create_user_table():
    con = getconnection()
    cur = con.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    ''')
    con.commit()
    con.close()

def create_books_table():
    con = getconnection()
    cur = con.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            price REAL NOT NULL
        )
    ''')
    con.commit()
    con.close()

def create_admin_user():
    con = getconnection()
    try:
        con.execute(
            "INSERT OR IGNORE INTO users (username, password, role) VALUES (?, ?, ?)",
            ("admin1", hash_password("admin123"), "admin"),
        )
        con.commit()
    finally:
        con.close()

create_books_table()
create_user_table()
#(b)

#now the passwords are only stored as salted pbkdf2 hashes
create_admin_user()

#registered user role should always be a student and code 400 if duplicate student entry

#(c)

@app.post("/register")
def register(user: User):
    if user.role != "student":
        raise HTTPException(status_code=400, detail="Registered user role must be student")
    con = getconnection()
    try:
        con.execute('''INSERT INTO users (username, password, role)
            VALUES (?, ?, ?)
        ''', (user.username, hash_password(user.password), user.role))
        con.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Duplicate student entry")
    finally:
        con.close()
    return {"message": "Student registered successfully"}



# (d)
@app.post("/login")
def login(user: User):
    con = getconnection()
    try:
        result = con.execute(
            "SELECT password FROM users WHERE username = ?",
            (user.username,),
        ).fetchone()
    finally:
        con.close()

    if result is None or not verify_password(user.password, result[0]):
        raise HTTPException(status_code=400, detail="Invalid username or password")
    return {"message": "Login successful"}

#(e)
@app.get("/books")
def get_books():
    con = getconnection()
    try:
        result = con.execute("SELECT * FROM books").fetchall()
        return {"books": result}
    finally:
        con.close()

#(f)

@app.post("/books")
def add_book(book: Book):
    con = getconnection()
    try:
        con.execute('''INSERT INTO books (title, author, price)
            VALUES (?, ?, ?)
        ''', (book.title, book.author, book.price))
        con.commit()
    finally:
        con.close()
    return {"message": "Book  successfully"}

@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    con = getconnection()
    try:
        con.execute("DELETE FROM books WHERE id = ?", (book_id,))
        con.commit()
    finally:
        con.close()
    return {"message": "Book deleted successfully"}

@app.put("/books/{book_id}")
def update_book(book_id: int, book: Book):
    con = getconnection()
    try:
        con.execute('''UPDATE books SET title = ?, author = ?, price = ? WHERE id = ?''',
                    (book.title, book.author, book.price, book_id))
        con.commit()
    finally:
        con.close()
    return {"message": "Book updated successfully"}

##here post put and delete are admin only and 403 for students and 404 for a missing book
