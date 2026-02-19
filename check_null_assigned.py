from sqlalchemy import or_
from backend.database import SessionLocal
from backend import models

def check_assigned_to():
    db = SessionLocal()
    try:
        # Query for NULL or empty string
        records = db.query(models.CallRecord).filter(
            or_(
                models.CallRecord.assigned_to == None,
                models.CallRecord.assigned_to == ""
            )
        ).all()
        
        print(f"Found {len(records)} records with NULL or empty 'assigned_to'.")
        for record in records:
            print(f"ID: {record.id}, Description: {record.description}, Assigned To: '{record.assigned_to}'")
            
    except Exception as e:
        print(f"Error querying records: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    check_assigned_to()
