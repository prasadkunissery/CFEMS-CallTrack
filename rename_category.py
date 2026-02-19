
import sys
import os
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend import models

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def rename_category(old_name, new_name):
    db: Session = SessionLocal()
    try:
        print(f"Renaming '{old_name}' -> '{new_name}'...")

        # 1. Update DropdownOption (Filters)
        option = db.query(models.DropdownOption).filter(
            models.DropdownOption.category == "Issue Category",
            models.DropdownOption.value == old_name
        ).first()

        if option:
            print(f"Found DropdownOption. Updating to '{new_name}'...")
            option.value = new_name
            option.label = new_name
        else:
            print(f"Warning: DropdownOption '{old_name}' not found. Creating '{new_name}'...")
            # Check if new name already exists
            new_option = db.query(models.DropdownOption).filter(
                 models.DropdownOption.category == "Issue Category",
                 models.DropdownOption.value == new_name
            ).first()
            if not new_option:
                db.add(models.DropdownOption(category="Issue Category", value=new_name, label=new_name))

        # 2. Update CallRecords (Data/Reports)
        records = db.query(models.CallRecord).filter(
            models.CallRecord.issue_category == old_name
        ).all()
        
        print(f"Found {len(records)} CallRecords to update.")
        for r in records:
            r.issue_category = new_name
            
        db.commit()
        print("Update complete.")
        
    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    rename_category("Login Issue (L1)", "Login Passwords (L1)")
