
import sys
import os
import pandas as pd
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend import models

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def backup_data():
    db: Session = SessionLocal()
    try:
        print("Backing up call_records...")
        records = db.query(models.CallRecord).all()
        
        data = []
        for r in records:
            data.append({
                "date_identified": r.date_identified,
                "description": r.description,
                "priority": r.priority,
                "status": r.status,
                "issue_category": r.issue_category,
                "reported_by": r.reported_by,
                "assigned_to": r.assigned_to,
                "close_date": r.close_date,
                "impact": r.impact,
                "user_affected": r.user_affected,
                "remarks": r.remarks
            })
            
        df = pd.DataFrame(data)
        backup_file = "call_records_backup.csv"
        df.to_csv(backup_file, index=False)
        print(f"Backup created: {backup_file} ({len(records)} records)")
        
    except Exception as e:
        print(f"Error during backup: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    backup_data()
