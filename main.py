#   uvicorn main:app --reload
#   http://localhost:8000/         -> a tiny HTML sign-up form
#   http://localhost:8000/docs     -> the interactive API tester (no frontend needed!)

import os
from typing import Annotated
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, EmailStr, Field
from dotenv import load_dotenv


load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")

app = FastAPI(title="Task Manager - Signup Demo")


# --- 1. NO VALIDATION --

# @app.post("/signup")
# def signup(
#     username: str = Form(...),
#     email: str = Form(...),
#     age: str = Form(...),
# ):
#     return {"msg": f"Welcome, {username}!", "email": email, "age": age}


# --- 2. VALIDATION: Pydantic checks the data BEFORE your code runs --
class SignupData(BaseModel):
    username: str = Field(min_length=3, max_length=20)
    email: EmailStr
    age: int = Field(ge=13, le=120)


@app.post("/signup")
def register(data: SignupData = Form()):

    return {
        "msg": f"Account created for {data.username}",
        "using_secret": SECRET_KEY[:4] + "...",
    }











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
        <p>Try the validated version at <a href="/docs">/docs</a>.</p>
      </body>
    </html>
    """