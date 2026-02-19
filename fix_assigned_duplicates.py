from backend.database import SessionLocal
from backend.models import CallRecord

def fix_duplicates():
    db = SessionLocal()
    try:
        records = db.query(CallRecord).filter(CallRecord.assigned_to.isnot(None)).all()
        count = 0
        for record in records:
            original = record.assigned_to
            stripped = original.strip()
            if original != stripped:
                record.assigned_to = stripped
                count += 1
                print(f"Fixed ID {record.id}: '{original}' -> '{stripped}'")
        
        if count > 0:
            db.commit()
            print(f"Successfully updated {count} records.")
        else:
            print("No records needed updating.")
            
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    fix_duplicates()
