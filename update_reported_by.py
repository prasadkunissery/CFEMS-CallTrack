from backend.database import SessionLocal
from backend.models import CallRecord

def update_specific_records():
    db = SessionLocal()
    try:
        ids_to_update = [234, 241, 333]
        records = db.query(CallRecord).filter(CallRecord.id.in_(ids_to_update)).all()
        
        count = 0
        for record in records:
            print(f"Updating ID {record.id}: '{record.reported_by}' -> 'Prasad'")
            record.reported_by = "Prasad"
            count += 1
        
        if count > 0:
            db.commit()
            print(f"Successfully updated {count} records.")
        else:
            print("No records found to update.")
            
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    update_specific_records()
