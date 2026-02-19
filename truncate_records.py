
import sys
import os
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.database import SessionLocal
from backend import models

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def truncate_data():
    db: Session = SessionLocal()
    try:
        print("Truncating call_records table...")
        # delete() is safer than truncate for SQLite/ORM usually, effectively removes all rows
        db.query(models.CallRecord).delete()
        db.commit()
        print("Table truncated successfully.")
        
    except Exception as e:
        db.rollback()
        print(f"Error during truncation: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    truncate_data()
