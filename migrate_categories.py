
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from backend.database import SessionLocal, engine
from backend import models

def migrate_categories():
    db: Session = SessionLocal()
    try:
        # 1. Update DropdownOptions
        print("Migrating DropdownOptions...")
        
        # Bug (L2) -> Application Bugs (L2)
        bug_option = db.query(models.DropdownOption).filter(
            models.DropdownOption.category == "Issue Category",
            models.DropdownOption.value == "Bug (L2)"
        ).first()
        
        if bug_option:
            bug_option.value = "Application Bugs (L2)"
            bug_option.label = "Application Bugs (L2)"
            print("Updated Dropdown: Bug (L2) -> Application Bugs (L2)")
        else:
            # Check if target already exists, if so, we might need to delete old and keep new? 
            # Or just create if missing? For now assuming simple rename.
            print("Dropdown 'Bug (L2)' not found (might already be migrated).")

        # Access Issue (L1) -> Network/Connectivity (L2)
        access_option = db.query(models.DropdownOption).filter(
            models.DropdownOption.category == "Issue Category",
            models.DropdownOption.value == "Access Issue (L1)"
        ).first()
        
        if access_option:
            access_option.value = "Network/Connectivity (L2)"
            access_option.label = "Network/Connectivity (L2)"
            print("Updated Dropdown: Access Issue (L1) -> Network/Connectivity (L2)")
        else:
            print("Dropdown 'Access Issue (L1)' not found.")

        # 2. Update CallRecords
        print("\nMigrating CallRecords...")
        
        # Bug (L2) -> Application Bugs (L2)
        bug_records = db.query(models.CallRecord).filter(
            models.CallRecord.issue_category == "Bug (L2)"
        ).all()
        print(f"Found {len(bug_records)} records with 'Bug (L2)'")
        for record in bug_records:
            record.issue_category = "Application Bugs (L2)"
            
        # Access Issue (L1) -> Network/Connectivity (L2)
        access_records = db.query(models.CallRecord).filter(
            models.CallRecord.issue_category == "Access Issue (L1)"
        ).all()
        print(f"Found {len(access_records)} records with 'Access Issue (L1)'")
        for record in access_records:
            record.issue_category = "Network/Connectivity (L2)"

        db.commit()
        print("\nMigration completed successfully.")

    except Exception as e:
        db.rollback()
        print(f"Error during migration: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    migrate_categories()
