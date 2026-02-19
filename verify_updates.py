from backend.database import SessionLocal
from backend.models import CallRecord

def verify_updates():
    db = SessionLocal()
    try:
        ids_to_check = [234, 241, 333]
        records = db.query(CallRecord).filter(CallRecord.id.in_(ids_to_check)).all()
        
        print(f"{'ID':<5} | {'Reported By'}")
        print("-" * 20)
        for record in records:
            print(f"{record.id:<5} | {record.reported_by}")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    verify_updates()
