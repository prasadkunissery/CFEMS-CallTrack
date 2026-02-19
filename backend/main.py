import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, Depends, HTTPException, Query, File, UploadFile
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import List, Optional
from datetime import date
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
import models
import schemas
from database import SessionLocal, engine, get_db
import pandas as pd
import io
import shutil
from fastapi.staticfiles import StaticFiles

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="CFEMS Call Tracking System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure uploads directory exists
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

# Mount static files to serve uploads
# Mount static files to serve uploads
app.mount("/api/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")


# --- Call Records ---

@app.post("/api/call-records/", response_model=schemas.CallRecord)
def create_call_record(call_record: schemas.CallRecordCreate, db: Session = Depends(get_db)):
    # Trim assigned_to if present
    if call_record.assigned_to:
        call_record.assigned_to = call_record.assigned_to.strip()
        
    db_call_record = models.CallRecord(**call_record.dict())
    try:
        db.add(db_call_record)
        db.commit()
        db.refresh(db_call_record)
        return db_call_record
    except Exception as e:
        print(f"Error creating record: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/call-records/", response_model=List[schemas.CallRecord])
def read_call_records(
    skip: int = 0, 
    limit: int = 100, 
    priority: Optional[str] = None,
    status: Optional[str] = None,
    month: Optional[int] = None, 
    year: Optional[int] = None,
    assigned_to: Optional[str] = None,
    issue_category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.CallRecord)
    
    if priority:
        query = query.filter(models.CallRecord.priority == priority)
    if status:
        query = query.filter(models.CallRecord.status == status)
    
    # Month/Year filtering on date_identified
    if month:
        query = query.filter(func.strftime("%m", models.CallRecord.date_identified) == f"{month:02d}")
    if year:
        query = query.filter(func.strftime("%Y", models.CallRecord.date_identified) == str(year))

    if assigned_to:
        query = query.filter(models.CallRecord.assigned_to == assigned_to)
    
    if issue_category:
        query = query.filter(models.CallRecord.issue_category == issue_category)
       
    records = query.order_by(models.CallRecord.id.desc()).offset(skip).limit(limit).all()
    return records

@app.get("/api/call-records/{record_id}", response_model=schemas.CallRecord)
def read_call_record(record_id: int, db: Session = Depends(get_db)):
    db_call_record = db.query(models.CallRecord).filter(models.CallRecord.id == record_id).first()
    if db_call_record is None:
        raise HTTPException(status_code=404, detail="Call Record not found")
    return db_call_record

@app.put("/api/call-records/{record_id}", response_model=schemas.CallRecord)
def update_call_record(record_id: int, call_record: schemas.CallRecordUpdate, db: Session = Depends(get_db)):
    db_call_record = db.query(models.CallRecord).filter(models.CallRecord.id == record_id).first()
    if db_call_record is None:
        raise HTTPException(status_code=404, detail="Call Record not found")
    
    # Trim assigned_to if present in update data
    if call_record.assigned_to:
        call_record.assigned_to = call_record.assigned_to.strip()
    
    for key, value in call_record.dict(exclude_unset=True).items():
        setattr(db_call_record, key, value)
    
    db.commit()
    db.refresh(db_call_record)
    return db_call_record

@app.delete("/api/call-records/{record_id}")
def delete_call_record(record_id: int, db: Session = Depends(get_db)):
    db_call_record = db.query(models.CallRecord).filter(models.CallRecord.id == record_id).first()
    if db_call_record is None:
        raise HTTPException(status_code=404, detail="Call Record not found")
    
    db.delete(db_call_record)
    db.commit()
    return {"ok": True}

# --- Dropdown Options ---

@app.get("/api/dropdown-options/", response_model=List[schemas.DropdownOption])
def read_dropdown_options(category: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(models.DropdownOption).filter(models.DropdownOption.is_active == True)
    if category:
        query = query.filter(models.DropdownOption.category == category)
    return query.all()

@app.post("/api/dropdown-options/", response_model=schemas.DropdownOption)
def create_dropdown_option(option: schemas.DropdownOptionCreate, db: Session = Depends(get_db)):
    db_option = models.DropdownOption(**option.dict())
    db.add(db_option)
    db.commit()
    db.refresh(db_option)
    return db_option

@app.put("/api/dropdown-options/{option_id}", response_model=schemas.DropdownOption)
def update_dropdown_option(option_id: int, option_update: schemas.DropdownOptionUpdate, db: Session = Depends(get_db)):
    db_option = db.query(models.DropdownOption).filter(models.DropdownOption.id == option_id).first()
    if not db_option:
        raise HTTPException(status_code=404, detail="Option not found")

    old_value = db_option.value
    new_value = option_update.value
    category = db_option.category

    # Update the option
    for key, value in option_update.dict(exclude_unset=True).items():
        setattr(db_option, key, value)
    
    db.commit()
    db.refresh(db_option)

    # Cascade update if value changed
    if old_value != new_value:
        if category == "Issue Category":
            db.query(models.CallRecord).filter(models.CallRecord.issue_category == old_value).update(
                {models.CallRecord.issue_category: new_value}, synchronize_session=False
            )
        elif category == "Reported By":
            db.query(models.CallRecord).filter(models.CallRecord.reported_by == old_value).update(
                {models.CallRecord.reported_by: new_value}, synchronize_session=False
            )
        db.commit()

    return db_option

@app.delete("/api/dropdown-options/{option_id}")
def delete_dropdown_option(option_id: int, db: Session = Depends(get_db)):
    db_option = db.query(models.DropdownOption).filter(models.DropdownOption.id == option_id).first()
    if not db_option:
        raise HTTPException(status_code=404, detail="Option not found")
    
    db.delete(db_option)
    db.commit()
    return {"ok": True}

# Seed initial data endpoint (helper)
@app.post("/api/seed-data")
def seed_data(db: Session = Depends(get_db)):
    priorities = ["Low", "Medium", "High"]
    statuses = ["Open", "Pending", "In-Progress", "Closed"]
    categories = [
        "Application Bugs (L2)", "Request (L1)", "Enhancement (L2)", "Query (L1)", 
        "Access Issue (L1)", "Network/Connectivity (L2)",
        "Configuration Change (L1)", "Others (L1)", "Login Passwords (L1)"
    ]
    assignees = [
        "Winston Chu", "David Chu", "Bernard", "Clara Ng", "Kai Hong", "Seetoh", "ITSC", 
        "Chevaliar", "ATS", "Kone", "Guthrie", "Sing-Moh", "OTIS", "XJ", "Willowglen", 
        "Lye bee", "Prasad", "Nasir", "Yusnor"
    ]
    
    def add_if_not_exists(category, value):
        exists = db.query(models.DropdownOption).filter(
            models.DropdownOption.category == category,
            models.DropdownOption.value == value
        ).first()
        if not exists:
            db.add(models.DropdownOption(category=category, value=value, label=value))

    for p in priorities:
        add_if_not_exists("Priority", p)
    for s in statuses:
        add_if_not_exists("Status", s)
    for c in categories:
        add_if_not_exists("Issue Category", c)
    for a in assignees:
        add_if_not_exists("Reported By", a)
        
    db.commit()
    return {"message": "Seeded/Verified dropdown data"}

# --- Dashboard & Reports ---

@app.get("/api/dashboard/stats")
def get_dashboard_stats(
    month: Optional[int] = None,
    year: Optional[int] = None,
    db: Session = Depends(get_db)
):
    # Base filter helper
    def apply_filters(query):
        if month:
            query = query.filter(func.strftime("%m", models.CallRecord.date_identified) == f"{month:02d}")
        if year:
            query = query.filter(func.strftime("%Y", models.CallRecord.date_identified) == str(year))
        return query

    # Total Tickets
    total_query = db.query(models.CallRecord)
    total_tickets = apply_filters(total_query).count()
    
    # By Status
    status_query = db.query(models.CallRecord.status, func.count(models.CallRecord.id))
    status_counts = apply_filters(status_query).group_by(models.CallRecord.status).all()
    status_data = [{"name": s, "value": c} for s, c in status_counts]
    
    # By Priority
    priority_query = db.query(models.CallRecord.priority, func.count(models.CallRecord.id))
    priority_counts = apply_filters(priority_query).group_by(models.CallRecord.priority).all()
    priority_data = [{"name": p, "value": c} for p, c in priority_counts]
    
    # By Issue Category
    category_query = db.query(models.CallRecord.issue_category, func.count(models.CallRecord.id))
    category_counts = apply_filters(category_query).group_by(models.CallRecord.issue_category).all()
    category_data = [{"name": c, "value": count} for c, count in category_counts]
    
    # Reported By Workload
    reported_query = db.query(
        func.coalesce(models.CallRecord.reported_by, "Unknown").label("reported_by_name"),
        func.count(models.CallRecord.id)
    )
    reported_counts = apply_filters(reported_query).group_by("reported_by_name").all()
    reported_data = [{"name": r, "value": c} for r, c in reported_counts]
    
    # Assigned To Workload
    assigned_query = db.query(
        func.coalesce(models.CallRecord.assigned_to, "Unassigned").label("assigned_to_name"),
        func.count(models.CallRecord.id)
    )
    assigned_counts = apply_filters(assigned_query).group_by("assigned_to_name").all()
    assigned_data = [{"name": r, "value": c} for r, c in assigned_counts]
    
    return {
        "total_tickets": total_tickets,
        "by_status": status_data,
        "by_priority": priority_data,
        "by_category": category_data,
        "assigned_workload": reported_data,
        "real_assigned_workload": assigned_data
    }

@app.get("/api/dashboard/trends")
def get_dashboard_trends(
    month: Optional[int] = None,
    year: Optional[int] = None,
    db: Session = Depends(get_db)
):
    # Monthly trend based on date_identified
    # SQLite specific for strftime. 
    # Note: Ensure date_identified is stored correctly.
    query = db.query(
        func.strftime("%Y-%m", models.CallRecord.date_identified).label("month"),
        func.count(models.CallRecord.id).label("total"),
        func.sum(case((models.CallRecord.issue_category.like('%(L1)%'), 1), else_=0)).label("l1_count"),
        func.sum(case((models.CallRecord.issue_category.like('%(L2)%'), 1), else_=0)).label("l2_count")
    )

    if month:
        query = query.filter(func.strftime("%m", models.CallRecord.date_identified) == f"{month:02d}")
    if year:
        query = query.filter(func.strftime("%Y", models.CallRecord.date_identified) == str(year))

    results = query.group_by(func.strftime("%Y-%m", models.CallRecord.date_identified)).all()
    
    trend_data = []
    for r in results:
        if r.month:
            trend_data.append({
                "month": r.month,
                "tickets": r.total,
                "l1": r.l1_count if r.l1_count else 0,
                "l2": r.l2_count if r.l2_count else 0
            })
    return trend_data

@app.get("/api/export/excel")
def export_to_excel(
    priority: Optional[str] = None,
    status: Optional[str] = None,
    month: Optional[int] = None,
    year: Optional[int] = None,
    assigned_to: Optional[str] = None,
    issue_category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.CallRecord)
    
    if priority:
        query = query.filter(models.CallRecord.priority == priority)
    if status:
        query = query.filter(models.CallRecord.status == status)
    if month:
        query = query.filter(func.strftime("%m", models.CallRecord.date_identified) == f"{month:02d}")
    if year:
        query = query.filter(func.strftime("%Y", models.CallRecord.date_identified) == str(year))
    if assigned_to:
        query = query.filter(models.CallRecord.assigned_to == assigned_to)

    if issue_category:
        query = query.filter(models.CallRecord.issue_category == issue_category)
        
    records = query.all()
    
    # Convert to standard dict list
    data = []
    for r in records:
        data.append({
            "ID": r.id,
            "Date Identified": r.date_identified,
            "Description": r.description,
            "Priority": r.priority,
            "Status": r.status,
            "Issue Category": r.issue_category,
            "Reported By": r.reported_by,
            "Assigned To": r.assigned_to,
            "Close Date": r.close_date,
            "Impact": r.impact,
            "User Affected": r.user_affected,
            "Remarks": r.remarks
        })
    
    df = pd.DataFrame(data)
    
    output = io.BytesIO()
    # Use xlsxwriter engine for styling
    writer = pd.ExcelWriter(output, engine='xlsxwriter')
    df.to_excel(writer, index=False, sheet_name='Call Records', startrow=2) # Start data at row 2 (0-indexed, so row 3)
    
    workbook = writer.book
    worksheet = writer.sheets['Call Records']
    
    # Define formats
    title_format = workbook.add_format({
        'bold': True,
        'font_size': 16,
        'font_color': '#003366', # Dark blue
        'align': 'left',
        'valign': 'vcenter'
    })
    
    header_format = workbook.add_format({
        'bold': True,
        'text_wrap': True,
        'valign': 'top',
        'fg_color': '#003366', # Dark blue background
        'font_color': '#FFFFFF', # White text
        'border': 1
    })
    
    cell_format = workbook.add_format({
        'border': 1,
        'valign': 'top',
        'text_wrap': True
    })

    date_format = workbook.add_format({
        'border': 1,
        'valign': 'top',
        'text_wrap': True,
        'num_format': 'dd/mm/yyyy'
    })

    # Write Title
    worksheet.merge_range('A1:L1', 'Call Records Report', title_format)
    
    # Write Headers with style
    for col_num, header in enumerate(df.columns):
        worksheet.write(2, col_num, header, header_format)
        
    # Write Data with style
    for row_num, row_data in enumerate(data):
        for col_num, (key, value) in enumerate(row_data.items()):
            # Handle None
            if value is None:
                value = ""
            # Basic date formatting could be added here if needed, keeping simple
            fmt = cell_format
            if key == "Date Identified":
                fmt = date_format
            worksheet.write(row_num + 3, col_num, value, fmt)
            
    # Adjust column widths
    worksheet.set_column('A:A', 8)  # ID
    worksheet.set_column('B:B', 15) # Date
    worksheet.set_column('C:C', 40) # Description
    worksheet.set_column('D:D', 10) # Priority
    worksheet.set_column('E:E', 12) # Status
    worksheet.set_column('F:F', 20) # Category
    worksheet.set_column('G:G', 15) # Reported By
    worksheet.set_column('H:H', 15) # Assigned To
    worksheet.set_column('I:L', 20) # Others
    
    writer.close()
    output.seek(0)
    
    headers = {
        'Content-Disposition': 'attachment; filename="call_records.xlsx"'
    }
    return StreamingResponse(output, headers=headers)

@app.post("/api/import/csv")
def import_csv(file: bytes = File(...), db: Session = Depends(get_db)):
    # Try different encodings
    try:
        df = pd.read_csv(io.BytesIO(file), encoding='utf-8')
    except UnicodeDecodeError:
        try:
            df = pd.read_csv(io.BytesIO(file), encoding='cp1252')
        except Exception:
            df = pd.read_csv(io.BytesIO(file), encoding='latin1')

    try:
        # Normalize headers: strip space, lower case, replace space with underscore
        df.columns = [c.strip().lower().replace(' ', '_').replace('/', '_') for c in df.columns]
        
        # Expected keys based on user request:
        # date_identified, description, priority, status, issue_category, reported_by, assigned_to, close_date, impact, user_affected, remarks
        
        count = 0
        for _, row in df.iterrows():
            # Helper to safely get value and strip whitespace
            def get_val(col_name):
                if col_name in df.columns:
                    val = row[col_name]
                    if pd.notna(val):
                        return str(val).strip() if isinstance(val, str) else val
                    return None
                return None

            # Handle dates
            date_id = get_val('date_identified')
            close_d = get_val('close_date')
            
            # Date conversion
            # Date conversion
            if date_id:
                try:
                    # Support DD/MM/YYYY format
                    date_id = pd.to_datetime(date_id, dayfirst=True).date()
                except:
                    date_id = None
                
            if close_d:
                try:
                    close_d = pd.to_datetime(close_d, dayfirst=True).date()
                except:
                    close_d = None
            
            record_data = {
                "date_identified": date_id,
                "description": get_val('description'),
                "priority": get_val('priority'),
                "status": get_val('status'),
                "issue_category": get_val('issue_category'),
                "reported_by": get_val('reported_by'),
                "assigned_to": str(get_val('assigned_to')) if get_val('assigned_to') else None,
                "close_date": close_d,
                "impact": get_val('impact'),
                "user_affected": get_val('user_affected'),
                "remarks": get_val('remarks')
            }
            
            # Remove keys with None values if you want cleaner dicts, 
            # but SQLAlchemy handles None fine for nullable fields.
            # We explicitly check for 'description' or primary fields if we want to skip empty rows
            if not record_data['description'] and not record_data['date_identified']:
                continue

            db_record = models.CallRecord(**record_data)
            db.add(db_record)
            count += 1
            
        db.commit()
        return {"message": f"Successfully imported {count} records"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Import failed: {str(e)}")


@app.post("/api/upload-file/")
async def upload_file(file: UploadFile = File(...)):
    try:
        file_location = f"{UPLOAD_DIR}/{file.filename}"
        
        # Handle duplicate filenames by appending timestamp or uuid if needed
        # For simplicity, we just overwrite or use unique names from frontend if possible
        # But let's actually make it unique here to be safe
        import uuid
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_location = f"{UPLOAD_DIR}/{unique_filename}"
        
        with open(file_location, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        return {"filename": unique_filename, "path": file_location}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

# Serve Frontend (Production) - MUST BE LAST
FRONTEND_DIST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "dist")

if os.path.exists(FRONTEND_DIST):
    # Mount assets first
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIST, "assets")), name="assets")
    
    # Catch-all route for SPA
    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        # Allow API calls to pass through if they weren't matched above
        if full_path.startswith("api"):
            raise HTTPException(status_code=404, detail="Not Found")
            
        possible_file = os.path.join(FRONTEND_DIST, full_path)
        if os.path.exists(possible_file) and os.path.isfile(possible_file):
             return FileResponse(possible_file)
             
        return FileResponse(os.path.join(FRONTEND_DIST, "index.html"))

