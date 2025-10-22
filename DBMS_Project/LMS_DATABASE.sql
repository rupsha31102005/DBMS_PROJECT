from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import mysql.connector

app = FastAPI()

# Mount static folder (for CSS, JS)
app.mount("/static", StaticFiles(directory="frontend"), name="static")

# Jinja2 templates
templates = Jinja2Templates(directory="frontend")

# Database connection
def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",       # change if needed
        password="",       # change if your MySQL has password
        database="lms_db"  # change to your DB name
    )
    return conn

# Home / Dashboard
@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch counts for dashboard cards
    cursor.execute("SELECT COUNT(*) AS count FROM users")
    user_count = cursor.fetchone()["count"]

    cursor.execute("SELECT COUNT(*) AS count FROM books")
    book_count = cursor.fetchone()["count"]

    cursor.execute("SELECT COUNT(*) AS count FROM category")
    category_count = cursor.fetchone()["count"]

    cursor.execute("SELECT COUNT(*) AS count FROM authors")
    author_count = cursor.fetchone()["count"]

    cursor.execute("SELECT COUNT(*) AS count FROM issued_books")
    issued_count = cursor.fetchone()["count"]

    cursor.close()
    conn.close()

    return templates.TemplateResponse("admin_dashboard.html", {
        "request": request,
        "user_count": user_count,
        "book_count": book_count,
        "category_count": category_count,
        "author_count": author_count,
        "issued_count": issued_count
    })


# View all registered users
@app.get("/registered_users", response_class=HTMLResponse)
async def registered_users(request: Request):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT name, mobile, email, address FROM users")
    users = cursor.fetchall()
    cursor.close()
    conn.close()

    return templates.TemplateResponse("registered_user.html", {
        "request": request,
        "users": users
    })


# Update admin details
@app.post("/update_admin", response_class=HTMLResponse)
async def update_admin(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    mobile: str = Form(...)
):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE admins SET name=%s, email=%s, mobile=%s WHERE id=1",
        (name, email, mobile)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return templates.TemplateResponse("update.html", {"request": request, "message": "Admin updated successfully!"})


# Change admin password
@app.post("/change_password", response_class=HTMLResponse)
async def change_password(
    request: Request,
    old_password: str = Form(...),
    new_password: str = Form(...)
):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT password FROM admins WHERE id=1")
    current_password = cursor.fetchone()["password"]

    if old_password == current_password:
        cursor.execute(
            "UPDATE admins SET password=%s WHERE id=1",
            (new_password,)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return templates.TemplateResponse("update_password.html", {
            "request": request,
            "message": "Password updated successfully!"
        })
    else:
        cursor.close()
        conn.close()
        return templates.TemplateResponse("update_password.html", {
            "request": request,
            "error": "Old password is incorrect!"
        })


# Serve static HTML pages (if no dynamic content)
@app.get("/page/{html_file}", response_class=HTMLResponse)
async def static_page(request: Request, html_file: str):
    return templates.TemplateResponse(f"{html_file}.html", {"request": request})
