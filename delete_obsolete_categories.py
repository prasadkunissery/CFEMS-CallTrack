
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from backend.database import SessionLocal, engine
from backend import models

def delete_obsolete_categories():
    db: Session = SessionLocal()
    try:
        categories_to_delete = [
            "Bug (L2)",
            "Login Issue (L1)",
            "Performance Issue (L2)"
        ]

        print("Deleting obsolete DropdownOptions...")
        
        for value in categories_to_delete:
            option = db.query(models.DropdownOption).filter(
                models.DropdownOption.category == "Issue Category",
                models.DropdownOption.value == value
            ).first()
            
            if option:
                db.delete(option)
                print(f"Deleted: {value}")
            else:
                print(f"Not found (already deleted): {value}")

        db.commit()
        print("\nDeletion completed successfully.")

    except Exception as e:
        db.rollback()
        print(f"Error during deletion: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    delete_obsolete_categories()
