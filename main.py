from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from fastapi import FastAPI , Body
from pydantic import BaseModel ,Field
import sqlite3
import hashlib
import secrets
app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")



from fastapi import HTTPException
def get_db():
    return   sqlite3.connect(
            "database.db",
            check_same_thread=False,
            timeout=10
        )
def create_tables():
    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute('''
           CREATE TABLE IF NOT EXISTS users (
           id INTEGER PRIMARY KEY AUTOINCREMENT,
           username TEXT UNIQUE NOT NULL,
           password TEXT NOT NULL,
           salt TEXT NOT NULL

           )
        ''')
        cursor.execute('''
           CREATE TABLE IF NOT EXISTS patients (
           id INTEGER PRIMARY KEY AUTOINCREMENT,
           name TEXT NOT NULL,
           phone TEXT UNIQUE NOT NULL,
           notes TEXT )
           ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vital_signs ( 
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            blood_pressure TEXT,
            temperature REAL,
            recorded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE )
            ''')
        conn.commit()
        conn.close()
    except sqlite3.Error as e:
        print(e)
        return {"error": "Failed to create tables"}

create_tables()

#model
class Patient (BaseModel):
    name:str
    phone:str =Field(max_length=11,min_length=3)
    notes:str|None=None

class VitalSigns(BaseModel):
    patient_id:int
    blood_pressure:str
    temperature:float

class authentication_data(BaseModel):
    username :str
    password:str

class Patient_information(BaseModel):
    patient :Patient
    records: VitalSigns
#APIs


@app.post("/new_patient")
async def add_new_patient(patient:Patient):
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
          INSERT INTO patients (name,phone,notes) VALUES (?,?,?)'''
                       , (patient.name, patient.phone, patient.notes))
        conn.commit()
        id=cursor.lastrowid
        conn.close()

        return {"message": f"Patient added successfully with ID <{id}>"}
    except sqlite3.Error as e:
        print(e)
        return {"error": "Failed to add Patient"}



@app.get("/list_patients")
async def get_patient_list():
    try:
        conn = get_db()
        conn.row_factory = sqlite3.Row

        cursor = conn.cursor()
        patients_list=cursor.execute('''
        SELECT * FROM patients 
        ''').fetchall()
        conn.close()

        return [dict(patient) for patient in patients_list]

    except sqlite3.Error as e:
        print(e)
        return {"error": "Failed "}



@app.post("/add_vital_signs")
async def  add_vital_signs(vs:VitalSigns):
    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT 1 FROM patients WHERE id = ?",
            (vs.patient_id,)
        )
        patient = cursor.fetchone()

        if not patient:
            conn.close()
            return {"error": "Patient not found"}

        cursor.execute(
            '''
            INSERT INTO vital_signs (patient_id,blood_pressure,temperature) VALUES (?,?,?)
            ''',(vs.patient_id,vs.blood_pressure,vs.temperature)
        )

        conn.commit()
        id=cursor.lastrowid
        conn.close()

        return {"message": f"vital signs of patient_id {vs.patient_id} added successfully with ID {id}"}
    except sqlite3.Error as e:
        print(e)
        return {"error": "Failed to add vital signs"}


@app.get("/display_vital_signs")
async def display_vital_signs(patient_id:int):
    try:
        conn = get_db()
        conn.row_factory = sqlite3.Row

        cursor = conn.cursor()
        cursor.execute(
            "SELECT 1 FROM patients WHERE id = ?",
            (patient_id,)
        )
        patient = cursor.fetchone()

        if not patient:
            conn.close()
            return {"error": "Patient not found"}

        cursor.execute('''
        SELECT * FROM vital_signs WHERE  patient_id=?
        ''',(patient_id,))
        vital_signs_list =cursor.fetchall()
        conn.close()

        return [dict(record) for record in vital_signs_list]

    except sqlite3.Error as e:
        print(e)
        return {"error": "Failed "}


def generate_salt() -> str:
    return secrets.token_hex(16)

def hash_password(password: str, salt: str) -> str:
    return hashlib.sha256((password + salt).encode()).hexdigest()


@app.post("/signup")
async def signup(data: authentication_data):
    if not data.username.strip() or not data.password.strip():
        return {"error": "Username and password are required"}
    try:
        conn = get_db()
        cursor = conn.cursor()
        salt = generate_salt()
        hashed_password = hash_password(data.password, salt)
        cursor.execute(
            '''INSERT INTO users (username, password,salt) VALUES (?, ?,?)'''
            , (data.username, hashed_password, salt))
        conn.commit()
        conn.close()
        return {"message": "User created successfully"}

    except sqlite3.IntegrityError:
     return {"error": "UserName already exists"}
    except Exception as e:
        print(f"Signup error: {e}")
        return {"error": "Signup failed"}


@app.post("/login")
async def login(data: authentication_data):
    # check for empty input
    if not data.username.strip() or not data.password.strip():
        return {"error": "Username and password are required"}

    try:
        conn = get_db()
        cursor = conn.cursor()
        user_info = cursor.execute(
            "SELECT * FROM users WHERE username = ?", (data.username,)
        ).fetchone()
        conn.close()

        if not user_info:
            return {"error": "Invalid username or password"}

        stored_hash = user_info[2]
        salt = user_info[3]

        if hash_password(data.password, salt) == stored_hash:
            return {
                "message": "Login successful",
                "user_id": user_info[0],
                "username": user_info[1]
            }
        else:
            return {"error": "Invalid password"}

    except sqlite3.Error as e:
        print(f"login error: {e}")
        return {"error": "Login failed"}


@app.get("/")
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/dashboard")
def dashboard_page(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/add-patient")
def add_patient_page(request: Request):
    return templates.TemplateResponse("add_patient.html", {"request": request})

@app.get("/add-vitals")
def add_vitals_page(request: Request):
    return templates.TemplateResponse("add_vitals.html", {"request": request})

@app.get("/patients-list")
def patients_list_page(request: Request):
    return templates.TemplateResponse("patients_list.html", {"request": request})

@app.get("/vitals-list")
def vitals_list_page(request: Request):
    return templates.TemplateResponse("vitals_list.html", {"request": request})
