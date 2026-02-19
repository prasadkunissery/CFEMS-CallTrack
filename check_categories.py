
import sys
import os
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend import models

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def get_categories():
    db: Session = SessionLocal()
    try:
        categories = db.query(models.CallRecord.issue_category).distinct().all()
        print("Distinct Categories in DB:")
        for c in categories:
            print(f"- {c[0]}")
    finally:
        db.close()

if __name__ == "__main__":
    get_categories()
