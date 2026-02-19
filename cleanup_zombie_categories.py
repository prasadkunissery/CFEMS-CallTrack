
import sys
import os
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend import models

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def standardize_categories():
    db: Session = SessionLocal()
    try:
        print("Standardizing 'Network/Connectivity (L2)' -> 'Access Issue (L1)'...")
        
        # Find records
        records = db.query(models.CallRecord).filter(
            models.CallRecord.issue_category == "Network/Connectivity (L2)"
        ).all()
        
        count = len(records)
        print(f"Found {count} records to update.")
        
        for r in records:
            r.issue_category = "Access Issue (L1)"
            
        db.commit()
        print("Update complete.")
        
    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    standardize_categories()
