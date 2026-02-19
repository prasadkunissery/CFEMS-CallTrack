from backend.database import SessionLocal
from backend.models import CallRecord

def fix_reported_by_none():
    db = SessionLocal()
    try:
        # Update null reported_by to 'Unknown'
        records = db.query(CallRecord).filter(CallRecord.reported_by.is_(None)).all()
        count = 0
        for record in records:
            record.reported_by = "Unknown"
            count += 1
        
        if count > 0:
            db.commit()
            print(f"Fixed {count} records with None reported_by.")
        else:
            print("No records with None reported_by found.")
            
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    fix_reported_by_none()
