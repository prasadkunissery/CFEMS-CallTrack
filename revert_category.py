
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from backend.database import SessionLocal, engine
from backend import models

def revert_access_issue_category():
    db: Session = SessionLocal()
    try:
        # 1. Update DropdownOptions
        print("Reverting DropdownOptions...")
        
        # Network/Connectivity (L2) -> Access Issue (L1)
        access_option = db.query(models.DropdownOption).filter(
            models.DropdownOption.category == "Issue Category",
            models.DropdownOption.value == "Network/Connectivity (L2)"
        ).first()
        
        if access_option:
            access_option.value = "Access Issue (L1)"
            access_option.label = "Access Issue (L1)"
            print("Updated Dropdown: Network/Connectivity (L2) -> Access Issue (L1)")
        else:
            print("Dropdown 'Network/Connectivity (L2)' not found.")

        # 2. Update CallRecords
        print("\nReverting CallRecords...")
        
        # Network/Connectivity (L2) -> Access Issue (L1)
        access_records = db.query(models.CallRecord).filter(
            models.CallRecord.issue_category == "Network/Connectivity (L2)"
        ).all()
        print(f"Found {len(access_records)} records with 'Network/Connectivity (L2)'")
        for record in access_records:
            record.issue_category = "Access Issue (L1)"

        db.commit()
        print("\nReversion completed successfully.")

    except Exception as e:
        db.rollback()
        print(f"Error during reversion: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    revert_access_issue_category()
