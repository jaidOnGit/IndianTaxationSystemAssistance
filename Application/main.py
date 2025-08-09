from fastapi import FastAPI, Depends, Header, HTTPException, UploadFile, File, Form
from enum import Enum
from pydantic import BaseModel
from sqlalchemy.orm import Session
import yaml
from pathlib import Path
import os
from jose import jwt, JWTError

from database.session import DatabaseManager
from models.tax_record import TaxRecord


app = FastAPI()
db_manager = DatabaseManager()
rotation_dir = os.path.join(os.path.dirname(__file__), "secure_data", "delete_record_rotation")

def load_config(path="Application/config.yaml"):
    with open(path, "r") as f:
        return yaml.safe_load(f)

config = load_config()
FERNET_KEY = config["fernet_key"]
JWT_SECRET = config["jwt_secret"]
ADMIN_TOKEN = config["admin_token"]

# Use config values for JWT
SECRET_KEY = JWT_SECRET
ALGORITHM = "HS256"

def cleanup(rotation_dir=rotation_dir):
    """
    Cleanup function to remove old files and directories.
    """
    print(f"[INFO] Running cleanup function...{rotation_dir}")
    # Auto-clear rotation dir if config.yaml value is set
    clear_rotation = config.get("auto_clear_rotation", False)
    clear_hours = config.get("rotation_clear_hours", 24)
    if clear_rotation:
        import time
        now = time.time()
        for f in os.listdir(path=rotation_dir):
            file_path = os.path.join(rotation_dir, f)
            try:
                mtime = os.path.getmtime(file_path)
                age_hours = (now - mtime) / 3600
                if age_hours >= clear_hours:
                    print(f"[INFO] Removing old file: {file_path}")
                    os.remove(file_path)
            except Exception as e:
                print(f"[WARN] Could not clear {f}: {e}")

cleanup()

class IncomeType(str, Enum):
    salary = "Salary"
    business = "Business"
    other = "Other Resources"

@app.post("/submit-tax-info/")
async def submit_tax_info(
    pan: str = Form(...),
    full_name: str = Form(...),
    mobile_number: str = Form(...),
    financial_year: str = Form(...),
    income_type: IncomeType = Form(...),
    itr_declared: bool = Form(False),
    foreign_assets: bool = Form(False),
    form16a: UploadFile = File(...),
    form16b: UploadFile = File(...)
):
    db = db_manager.SessionLocal()
    existing = db.query(TaxRecord).filter(TaxRecord.pan == pan).first()
    if existing:
        raise HTTPException(status_code=400, detail="PAN already exists")

    # Save uploaded files to secure_data directory
    secure_dir = os.path.join(os.path.dirname(__file__), "secure_data")
    os.makedirs(secure_dir, exist_ok=True)
    form16a_path = os.path.join(secure_dir, f"{pan}_form16a_{financial_year}.pdf")
    form16b_path = os.path.join(secure_dir, f"{pan}_form16b_{financial_year}.pdf")
    with open(form16a_path, "wb") as f:
        f.write(await form16a.read())
    with open(form16b_path, "wb") as f:
        f.write(await form16b.read())

    # Store PAN as plaintext for lookup
    record = TaxRecord(
        pan=pan,
        full_name=full_name,
        financial_year=financial_year,
        previous_itr_filed=itr_declared,
        income_type=income_type,
        itr_declared=itr_declared,
        foreign_assets=foreign_assets
    )
    db.add(record)
    db.commit()
    db.close()
    return {"message": "Tax info and files submitted securely"}

def verify_admin(x_token: str = Header(...)):
    """
    def view_tax_info(pan: str, _: str = Depends(verify_admin)):
    """
    if x_token != ADMIN_TOKEN:
        raise HTTPException(status_code=403, detail="Unauthorized access")

def verify_token(x_token: str = Header(...)):
    try:
        payload = jwt.decode(x_token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("role") != "admin":
            raise HTTPException(status_code=403, detail="Not authorized")
        return x_token
    except JWTError:
        raise HTTPException(status_code=403, detail="Invalid token")

@app.get("/view-tax-info/{pan}")
def view_tax_info(pan: str, _: str = Depends(verify_token)):
    db = db_manager.SessionLocal()
    record = db.query(TaxRecord).filter(TaxRecord.pan == pan).first()
    print(record)
    db.close()

    if not record:
        raise HTTPException(status_code=404, detail="Record not found")

    return {
        "PAN": pan,
        "Full Name": record.full_name,
        "Financial Year": record.financial_year,
        "Previous ITR Filed": record.previous_itr_filed,
        "Income Type": record.income_type,
        "ITR Declared": record.itr_declared,
        "Foreign Assets": record.foreign_assets
    }

@app.get("/list-tax-info/")
def list_tax_info(_: str = Depends(verify_token)):
    db = db_manager.SessionLocal()
    records = db.query(TaxRecord).all()
    db.close()
    result = []
    for record in records:
        result.append({
            "PAN": record.pan,
            "Full Name": record.full_name,
            "Financial Year": record.financial_year,
            "Previous ITR Filed": record.previous_itr_filed,
            "Income Type": record.income_type,
            "ITR Declared": record.itr_declared,
            "Foreign Assets": record.foreign_assets
        })
    return result

@app.delete("/delete-tax-info/{pan}")
def delete_tax_info(pan: str, _: str = Depends(verify_token)):
    db = db_manager.SessionLocal()
    record = db.query(TaxRecord).filter(TaxRecord.pan == pan).first()
    if not record:
        db.close()
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(record)
    db.commit()
    db.close()

    # File rotation logic
    secure_dir = os.path.join(os.path.dirname(__file__), "secure_data")
    rotation_dir = os.path.join(secure_dir, "delete_record_rotation")
    os.makedirs(rotation_dir, exist_ok=True)
    config = load_config()
    financial_years = [r["Financial Year"] for r in config.get("rotation_years", [])] if config.get("rotation_years") else []
    # Find files for this PAN
    for filename in os.listdir(secure_dir):
        if filename.startswith(f"{pan}_form16a_") or filename.startswith(f"{pan}_form16b_"):
            src = os.path.join(secure_dir, filename)
            dst = os.path.join(rotation_dir, filename)
            try:
                os.replace(src, dst)
            except Exception as e:
                print(f"[WARN] Could not move {src}: {e}")

    return {"message": f"Record for PAN {pan} deleted successfully. Files moved to rotation directory."}

@app.get("/test-token")
def test_token(x_token: str = Header(...)):
    try:
        payload = jwt.decode(x_token, SECRET_KEY, algorithms=[ALGORITHM])
        return {"payload": payload}
    except JWTError as e:
        return {"error": str(e)}