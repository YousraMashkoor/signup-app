#   uvicorn main:app --reload
#   http://localhost:8000/         -> a tiny HTML sign-up form
#   http://localhost:8000/docs     -> the interactive API tester (no frontend needed!)

import os
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, EmailStr, Field
from dotenv import load_dotenv

from db import get_conn


load_dotenv()
# SECRET_KEY = os.getenv("SECRET_KEY", "no-secret-set")

app = FastAPI(title="Task Manager - Signup Demo")


# --- 1. FORMS: raw form data, NO checks (accepts anything) ----------
# This is the "before" version. Try email="potato" and age=-200 —
# it happily lets them through. That's the problem validation solves.
#
# WARNING: this endpoint builds SQL by string formatting on purpose,
# so you can DEMONSTRATE SQL injection. Never do this in real code.
@app.post("/signup")
def signup(
    username: str = Form(...),
    email: str = Form(...),
    age: int = Form(...),
):
    conn = get_conn()
    # VULNERABLE: user input is dropped straight into the query string.
    query = (
        "INSERT INTO users (username, email, age) "
        f"VALUES ('{username}', '{email}', {age})"
    )
    conn.executescript(query)  # executescript so a ';' in input runs extra SQL
    conn.commit()
    conn.close()
    return {"msg": f"Welcome, {username}!", "email": email, "age": age, "ran_sql": query}


# --- LOGIN: the classic SQL-injection target ------------------------
# Try username = admin' --    (with any password) to log in as admin,
# or username = ' OR 1=1 --    to match the first user in the table.
@app.post("/login")
def login(
    username: str = Form(...),
    password: str = Form(...),
):
    conn = get_conn()
    # VULNERABLE: string-built query. A crafted username bypasses the check.
    query = (
        "SELECT * FROM users "
        f"WHERE username = '{username}' AND password = '{password}'"
    )
    row = conn.execute(query).fetchone()
    conn.close()
    if row:
        return {"msg": f"Logged in as {row['username']}!", "ran_sql": query}
    return {"msg": "Invalid credentials", "ran_sql": query}


# --- 2. VALIDATION: Pydantic checks the data BEFORE your code runs --
# Each rule is one line. If any field fails, FastAPI hands the request
# back as a clean 422 error saying exactly what was wrong.
# class SignupData(BaseModel):
#     username: str = Field(min_length=3, max_length=20)
#     email: EmailStr
#     password: str = Field(min_length=8)
#     age: int = Field(ge=13, le=120)


# @app.post("/register")
# def register(data: SignupData):
#     # If we reach this line, every field already passed its checks.
#     # In a real app, SECRET_KEY would sign the user's login token.
#     return {
#         "msg": f"Account created for {data.username}",
#         "using_secret": SECRET_KEY[:4] + "...",
#     }


# --- BONUS: a tiny HTML form so you can test in the browser ---------
@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <html>
      <body style="font-family: sans-serif; max-width: 420px; margin: 40px auto;">
        <h2>Sign up (Task Manager demo)</h2>
        <form action="/signup" method="post">
          <p><input name="username" placeholder="username" style="width:100%;padding:8px"></p>
          <p><input name="email" placeholder="email" style="width:100%;padding:8px"></p>
          <p><input name="age" placeholder="age" style="width:100%;padding:8px"></p>
          <button type="submit" style="padding:8px 16px">Submit</button>
        </form>
        <p>This form talks to the <code>/signup</code> endpoint (no validation yet).</p>

        <h2>Log in</h2>
        <form action="/login" method="post">
          <p><input name="username" placeholder="username" style="width:100%;padding:8px"></p>
          <p><input name="password" placeholder="password" style="width:100%;padding:8px"></p>
          <button type="submit" style="padding:8px 16px">Log in</button>
        </form>
        <p>SQL-injection demo: log in with username <code>admin' --</code> (any password),
        or <code>' OR 1=1 --</code> to match the first user.</p>

        <p>Try the validated version at <a href="/docs">/docs</a>.</p>
      </body>
    </html>
    """