from fastapi import FastAPI, Form
from fastapi.middleware.cors import CORSMiddleware
import mysql.connector
from typing import Dict

app = FastAPI()

# Enable CORS for HTML frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- Helper ----------------
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",        # Replace with your MySQL username
        password="",        # Replace with your MySQL password
        database="LMS_DATABASE"
    )

# ---------------- User Registration ----------------
@app.post("/register")
def register(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    mobile: int = Form(...),
    address: str = Form(...)
):
    conn = get_db_connection()
    cursor = conn.cursor()
    # Check if email exists
    cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
    if cursor.fetchone():
        conn.close()
        return {"status": "error", "message": "Email already registered"}
    
    cursor.execute(
        "INSERT INTO users (name, email, password, mobile, address) VALUES (%s,%s,%s,%s,%s)",
        (name, email, password, mobile, address)
    )
    conn.commit()
    conn.close()
    return {"status": "success", "message": "User registered successfully"}

# ---------------- User Login ----------------
@app.post("/login")
def login(email: str = Form(...), password: str = Form(...)):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
    user = cursor.fetchone()
    conn.close()
    if not user:
        return {"status": "error", "message": "Email not registered"}
    if user["password"] != password:
        return {"status": "error", "message": "Incorrect password"}
    return {"status": "success", "message": "Login successful", "user": user}

# ---------------- Admin Login ----------------
@app.post("/admin_login")
def admin_login(email: str = Form(...), password: str = Form(...)):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM admins WHERE email=%s", (email,))
    admin = cursor.fetchone()
    conn.close()
    if not admin:
        return {"status": "error", "message": "Admin email not found"}
    if admin["password"] != password:
        return {"status": "error", "message": "Incorrect password"}
    return {"status": "success", "message": "Login successful", "admin": admin}

# ---------------- Dashboard Counts ----------------
@app.get("/dashboard_counts")
def dashboard_counts() -> Dict:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM users")
    users = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM books")
    books = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM category")
    categories = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM authors")
    authors = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM issued_books")
    issued = cursor.fetchone()[0]
    
    conn.close()
    
    return {
        "users": users,
        "books": books,
        "categories": categories,
        "authors": authors,
        "issued": issued
    }

# ---------------- Issue Book ----------------
@app.post("/issue_book")
def issue_book(
    book_name: str = Form(...),
    book_author: str = Form(...),
    book_no: int = Form(...),
    student_id: int = Form(...),
    issue_date: str = Form(...)
):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO issued_books (book_name, book_author, book_no, student_id, status, issue_date) "
        "VALUES (%s,%s,%s,%s,1,%s)",
        (book_name, book_author, book_no, student_id, issue_date)
    )
    conn.commit()
    conn.close()
    return {"status": "success", "message": "Book issued successfully"}

# ---------------- Fetch Registered Users ----------------
@app.get("/registered_users")
def registered_users():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users ORDER BY id DESC")
    users = cursor.fetchall()
    conn.close()
    return {"users": users}

# ---------------- Fetch Books ----------------
@app.get("/books")
def books():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM books ORDER BY book_id DESC")
    books = cursor.fetchall()
    conn.close()
    return {"books": books}

# ---------------- Fetch Categories ----------------
@app.get("/categories")
def categories():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM category ORDER BY cat_id DESC")
    cats = cursor.fetchall()
    conn.close()
    return {"categories": cats}

# ---------------- Fetch Authors ----------------
@app.get("/authors")
def authors():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM authors ORDER BY author_id DESC")
    authors = cursor.fetchall()
    conn.close()
    return {"authors": authors}

# ---------------- Fetch Issued Books ----------------
@app.get("/issued_books")
def issued_books():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM issued_books ORDER BY s_no DESC")
    issued = cursor.fetchall()
    conn.close()
    return {"issued_books": issued}