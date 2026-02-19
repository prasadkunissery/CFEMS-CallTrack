
import sys
import os
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend import models

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def trim_categories():
    db: Session = SessionLocal()
    try:
        print("Trimming trailing spaces from Issue Categories...")
        
        # Find records ending with space
        records = db.query(models.CallRecord).filter(
            models.CallRecord.issue_category.like('% ')
        ).all()
        
        count = len(records)
        print(f"Found {count} records with trailing spaces.")
        
        for r in records:
            old_cat = r.issue_category
            new_cat = old_cat.strip()
            print(f"Updating '{old_cat}' -> '{new_cat}'")
            r.issue_category = new_cat
            
        db.commit()
        print("Update complete.")
        
    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    trim_categories()
