from backend.database import SessionLocal
from backend.models import CallRecord
from sqlalchemy import or_

def check_empty_reported_by():
    db = SessionLocal()
    try:
        # Check for empty strings or whitespace
        records = db.query(CallRecord).all()
        
        empty_count = 0
        whitespace_count = 0
        
        print(f"{'ID':<5} | {'Reported By Repr'}")
        print("-" * 30)
        
        for record in records:
            if record.reported_by is not None:
                if record.reported_by == "":
                    print(f"{record.id:<5} | '' (Empty String)")
                    empty_count += 1
                elif record.reported_by.strip() == "":
                    print(f"{record.id:<5} | '{record.reported_by}' (Whitespace)")
                    whitespace_count += 1
        
        print("-" * 30)
        print(f"Empty strings found: {empty_count}")
        print(f"Whitespace strings found: {whitespace_count}")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    check_empty_reported_by()
