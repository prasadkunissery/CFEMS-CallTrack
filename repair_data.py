
import pandas as pd
import sys
import os
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend import models

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def repair_data():
    db: Session = SessionLocal()
    try:
        print("Starting Data Repair...")

        # 1. Restore 'Network/Connectivity (L2)' in DropdownOptions
        cat_name = "Network/Connectivity (L2)"
        exists = db.query(models.DropdownOption).filter(
            models.DropdownOption.category == "Issue Category",
            models.DropdownOption.value == cat_name
        ).first()
        
        if not exists:
            print(f"Restoring '{cat_name}' to DropdownOptions...")
            db.add(models.DropdownOption(category="Issue Category", value=cat_name, label=cat_name))
        else:
            print(f"'{cat_name}' already exists in DropdownOptions.")

        # 2. Truncate CallRecord
        print("Truncating CallRecord table...")
        db.query(models.CallRecord).delete()
        
        # 3. Import from CSV with Cleaning
        csv_path = "Call Track Entry-Backup data-CSV.csv"
        print(f"Results reading from {csv_path}...")
        
        try:
            df = pd.read_csv(csv_path, encoding='cp1252')
        except:
            df = pd.read_csv(csv_path, encoding='utf-8')

        # Normalize headers
        df.columns = [c.strip().lower().replace(' ', '_').replace('/', '_') for c in df.columns]

        records = []
        for _, row in df.iterrows():
            def get_clean(col):
                if col in df.columns:
                    val = row[col]
                    if pd.notna(val):
                        return str(val).strip() if isinstance(val, str) else val
                return None

            # Date parsing
            date_id = get_clean('date_identified')
            close_d = get_clean('close_date')
            
            try:
                if date_id: date_id = pd.to_datetime(date_id, dayfirst=True).date()
            except: date_id = None
            
            try:
                if close_d: close_d = pd.to_datetime(close_d, dayfirst=True).date()
            except: close_d = None

            record = models.CallRecord(
                date_identified=date_id,
                description=get_clean('description'),
                priority=get_clean('priority'),
                status=get_clean('status'),
                issue_category=get_clean('issue_category'),
                reported_by=get_clean('reported_by'),
                assigned_to=str(get_clean('assigned_to')) if get_clean('assigned_to') else None,
                close_date=close_d,
                impact=get_clean('impact'),
                user_affected=get_clean('user_affected'),
                remarks=get_clean('remarks')
            )
            records.append(record)

        db.bulk_save_objects(records)
        db.commit()
        print(f"Successfully imported {len(records)} records.")

    except Exception as e:
        db.rollback()
        print(f"Error during repair: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    repair_data()
