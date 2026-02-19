from sqlalchemy.orm import Session
from backend.database import SessionLocal, engine
from backend import models

def update_assigned_to():
    db = SessionLocal()
    try:
        # Update records where assigned_to is NULL
        updated_count = db.query(models.CallRecord).filter(models.CallRecord.assigned_to == None).update({models.CallRecord.assigned_to: "Prasad"}, synchronize_session=False)
        db.commit()
        print(f"Successfully updated {updated_count} records.")
    except Exception as e:
        print(f"Error updating records: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    update_assigned_to()
