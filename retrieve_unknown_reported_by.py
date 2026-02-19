from backend.database import SessionLocal
from backend.models import CallRecord

def retrieve_unknown_reported_by():
    db = SessionLocal()
    try:
        # Retrieve records where reported_by is 'Unknown' (previously None)
        records = db.query(CallRecord).filter(CallRecord.reported_by == "Unknown").all()
        
        print(f"{'ID':<5} | {'Date identified':<15} | {'Description':<30} | {'Reported By'}")
        print("-" * 70)
        for record in records:
            desc = (record.description[:27] + '...') if len(record.description) > 27 else record.description
            print(f"{record.id:<5} | {str(record.date_identified):<15} | {desc:<30} | {record.reported_by}")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    retrieve_unknown_reported_by()
