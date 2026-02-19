from database import SessionLocal
import models
from sqlalchemy import func

def remove_duplicates():
    db = SessionLocal()
    try:
        # Find duplicates grouping by category and value
        duplicates = db.query(
            models.DropdownOption.category,
            models.DropdownOption.value,
            func.count(models.DropdownOption.id)
        ).group_by(
            models.DropdownOption.category,
            models.DropdownOption.value
        ).having(
            func.count(models.DropdownOption.id) > 1
        ).all()

        print(f"Found {len(duplicates)} sets of duplicates.")

        for cat, val, count in duplicates:
            print(f"Fixing duplicate: {cat} - {val} (Count: {count})")
            # Get all IDs for this combination
            options = db.query(models.DropdownOption).filter(
                models.DropdownOption.category == cat,
                models.DropdownOption.value == val
            ).order_by(models.DropdownOption.id).all()
            
            # Keep the first one, delete the rest
            for option in options[1:]:
                db.delete(option)
        
        db.commit()
        print("Duplicates removed successfully.")
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    remove_duplicates()
