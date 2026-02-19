
import sys
import os
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend import models

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def verify_count():
    db: Session = SessionLocal()
    try:
        count = db.query(models.CallRecord).count()
        print(f"Total Call Records: {count}")
    finally:
        db.close()

if __name__ == "__main__":
    verify_count()
