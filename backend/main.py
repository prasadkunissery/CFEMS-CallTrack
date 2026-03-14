import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import io
import shutil
import json
import uuid
import pandas as pd
from typing import List, Optional

from fastapi import FastAPI, HTTPException, File, UploadFile, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles

import schemas
from postgrest import SyncPostgrestClient

# InsForge Configurations
INSFORGE_URL = "https://bydmh96w.ap-southeast.insforge.app"
API_KEY = "ik_f66478182c585fd33ec30b3b0f512b2d"

# The records endpoint is standard for PostgREST on InsForge BaaS
db = SyncPostgrestClient(
    f"{INSFORGE_URL}/api/database/records",
    headers={"Authorization": f"Bearer {API_KEY}"}
)

app = FastAPI(title="CFEMS Call Tracking System - InsForge Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

app.mount("/api/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# --- Helper logic using raw SQL via the advance query endpoint for Complex Aggregations ---
import requests
def exec_raw_sql(query: str):
    res = requests.post(
        f"{INSFORGE_URL}/api/database/advance/query",
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        json={"query": query}
    )
    if res.ok:
        return res.json().get("rows", [])
    raise Exception(f"InsForge DB Error: {res.text}")

# --- Call Records ---

@app.post("/api/call-records/", response_model=schemas.CallRecord)
def create_call_record(call_record: schemas.CallRecordCreate):
    data = json.loads(call_record.json(exclude_none=True))
    if data.get('assigned_to'):
        data['assigned_to'] = data['assigned_to'].strip()
    
    resp = db.table('call_records').insert(data).execute()
    if resp.data:
        return resp.data[0]
    raise HTTPException(status_code=500, detail="Failed to create Call Record")

@app.get("/api/call-records/", response_model=List[schemas.CallRecord])
def read_call_records(
    skip: int = 0, 
    limit: int = 100, 
    priority: Optional[str] = None,
    status: Optional[str] = None,
    month: Optional[int] = None, 
    year: Optional[int] = None,
    assigned_to: Optional[str] = None,
    issue_category: Optional[str] = None
):
    query = db.table('call_records').select('*')
    if priority:
        query = query.eq('priority', priority)
    if status:
        query = query.eq('status', status)
    if assigned_to:
        query = query.eq('assigned_to', assigned_to)
    if issue_category:
        query = query.eq('issue_category', issue_category)

    # Note: Complex filters like month/year are handled manually or via regex/like in Postgrest
    if year and month:
        prefix = f"{year}-{month:02d}-"
        query = query.like('date_identified', f"{prefix}%")
    elif year:
        query = query.like('date_identified', f"{year}-%")
    elif month:
        query = query.like('date_identified', f"%-{month:02d}-%")

    # Apply pagination and sorting
    query = query.order('id', desc=True).limit(limit).offset(skip)
    resp = query.execute()
    return resp.data

@app.get("/api/call-records/{record_id}", response_model=schemas.CallRecord)
def read_call_record(record_id: int):
    resp = db.table('call_records').select('*').eq('id', record_id).execute()
    if not resp.data:
        raise HTTPException(status_code=404, detail="Call Record not found")
    return resp.data[0]

@app.put("/api/call-records/{record_id}", response_model=schemas.CallRecord)
def update_call_record(record_id: int, call_record: schemas.CallRecordUpdate):
    data = json.loads(call_record.json(exclude_unset=True))
    if data.get('assigned_to'):
        data['assigned_to'] = data['assigned_to'].strip()
    
    resp = db.table('call_records').update(data).eq('id', record_id).execute()
    if not resp.data:
        raise HTTPException(status_code=404, detail="Call Record not found")
    return resp.data[0]

@app.delete("/api/call-records/{record_id}")
def delete_call_record(record_id: int):
    db.table('call_records').delete().eq('id', record_id).execute()
    return {"ok": True}

# --- Dropdown Options ---

@app.get("/api/dropdown-options/", response_model=List[schemas.DropdownOption])
def read_dropdown_options(category: Optional[str] = None):
    query = db.table('dropdown_options').select('*').eq('is_active', True)
    if category:
        query = query.eq('category', category)
    return query.execute().data

@app.post("/api/dropdown-options/", response_model=schemas.DropdownOption)
def create_dropdown_option(option: schemas.DropdownOptionCreate):
    resp = db.table('dropdown_options').insert(json.loads(option.json(exclude_none=True))).execute()
    return resp.data[0]

@app.put("/api/dropdown-options/{option_id}", response_model=schemas.DropdownOption)
def update_dropdown_option(option_id: int, option_update: schemas.DropdownOptionUpdate):
    resp = db.table('dropdown_options').select('*').eq('id', option_id).execute()
    if not resp.data:
        raise HTTPException(status_code=404, detail="Option not found")
    old_record = resp.data[0]

    data = json.loads(option_update.json(exclude_unset=True))
    update_resp = db.table('dropdown_options').update(data).eq('id', option_id).execute()
    new_record = update_resp.data[0]

    # Cascade
    old_value = old_record['value']
    new_value = data.get('value', old_value)
    category = old_record['category']
    if old_value != new_value:
        if category == "Issue Category":
            db.table('call_records').update({"issue_category": new_value}).eq('issue_category', old_value).execute()
        elif category == "Reported By":
            db.table('call_records').update({"reported_by": new_value}).eq('reported_by', old_value).execute()

    return new_record

@app.delete("/api/dropdown-options/{option_id}")
def delete_dropdown_option(option_id: int):
    db.table('dropdown_options').delete().eq('id', option_id).execute()
    return {"ok": True}

@app.post("/api/seed-data")
def seed_data():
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

    def add_if_not_exists(cat, val):
        exists = db.table('dropdown_options').select('*').eq('category', cat).eq('value', val).execute().data
        if not exists:
            db.table('dropdown_options').insert({"category": cat, "value": val, "label": val, "is_active": True}).execute()

    for p in priorities: add_if_not_exists("Priority", p)
    for s in statuses: add_if_not_exists("Status", s)
    for c in categories: add_if_not_exists("Issue Category", c)
    for a in assignees: add_if_not_exists("Reported By", a)
        
    return {"message": "Seeded/Verified dropdown data in InsForge"}

# --- Dashboard & Reports ---

@app.get("/api/dashboard/stats")
def get_dashboard_stats(month: Optional[int] = None, year: Optional[int] = None):
    # Fetch all records
    records = db.table('call_records').select('*').execute().data
    if not records:
        return {
            "total_tickets": 0, "by_status": [], "by_priority": [],
            "by_category": [], "assigned_workload": [], "real_assigned_workload": []
        }
    
    df = pd.DataFrame(records)
    
    # Filter by month/year
    if month or year:
        # Convert date_identified to datetime
        df['date_identified'] = pd.to_datetime(df['date_identified'], errors='coerce')
        if year:
            df = df[df['date_identified'].dt.year == year]
        if month:
            df = df[df['date_identified'].dt.month == month]

    total_tickets = len(df)
    
    # If filtered df is empty
    if df.empty:
        return {
            "total_tickets": 0, "by_status": [], "by_priority": [],
            "by_category": [], "assigned_workload": [], "real_assigned_workload": []
        }

    status_data = df.groupby('status').size().reset_index(name='value')
    status_data.rename(columns={'status': 'name'}, inplace=True)
    
    priority_data = df.groupby('priority').size().reset_index(name='value')
    priority_data.rename(columns={'priority': 'name'}, inplace=True)
    
    category_data = df.groupby('issue_category').size().reset_index(name='value')
    category_data.rename(columns={'issue_category': 'name'}, inplace=True)
    
    df['reported_by'] = df['reported_by'].fillna('Unknown')
    reported_data = df.groupby('reported_by').size().reset_index(name='value')
    reported_data.rename(columns={'reported_by': 'name'}, inplace=True)
    
    df['assigned_to'] = df['assigned_to'].fillna('Unassigned')
    assigned_data = df.groupby('assigned_to').size().reset_index(name='value')
    assigned_data.rename(columns={'assigned_to': 'name'}, inplace=True)
    
    return {
        "total_tickets": total_tickets,
        "by_status": status_data.to_dict(orient='records'),
        "by_priority": priority_data.to_dict(orient='records'),
        "by_category": category_data.to_dict(orient='records'),
        "assigned_workload": reported_data.to_dict(orient='records'),
        "real_assigned_workload": assigned_data.to_dict(orient='records')
    }

@app.get("/api/dashboard/trends")
def get_dashboard_trends(month: Optional[int] = None, year: Optional[int] = None):
    records = db.table('call_records').select('*').execute().data
    if not records:
        return []

    df = pd.DataFrame(records)
    df['date_identified'] = pd.to_datetime(df['date_identified'], errors='coerce')
    df = df.dropna(subset=['date_identified'])
    
    if year:
        df = df[df['date_identified'].dt.year == year]
    if month:
        df = df[df['date_identified'].dt.month == month]
        
    if df.empty:
        return []
        
    df['month'] = df['date_identified'].dt.strftime('%Y-%m')
    
    df['is_l1'] = df['issue_category'].apply(lambda x: 1 if isinstance(x, str) and '(L1)' in x else 0)
    df['is_l2'] = df['issue_category'].apply(lambda x: 1 if isinstance(x, str) and '(L2)' in x else 0)
    
    grouped = df.groupby('month').agg(
        tickets=('id', 'count'),
        l1=('is_l1', 'sum'),
        l2=('is_l2', 'sum')
    ).reset_index()
    
    grouped = grouped.sort_values(by='month')
    return grouped.to_dict(orient='records')

@app.get("/api/export/excel")
def export_to_excel(
    priority: Optional[str] = None,
    status: Optional[str] = None,
    month: Optional[int] = None,
    year: Optional[int] = None,
    assigned_to: Optional[str] = None,
    issue_category: Optional[str] = None
):
    query = db.table('call_records').select('*')
    if priority: query = query.eq('priority', priority)
    if status: query = query.eq('status', status)
    if assigned_to: query = query.eq('assigned_to', assigned_to)
    if issue_category: query = query.eq('issue_category', issue_category)

    if year and month:
        prefix = f"{year}-{month:02d}-"
        query = query.like('date_identified', f"{prefix}%")
    elif year:
        query = query.like('date_identified', f"{year}-%")
    elif month:
        query = query.like('date_identified', f"%-{month:02d}-%")

    records = query.execute().data
    
    data = []
    for r in records:
        data.append({
            "ID": r.get('id'),
            "Date Identified": r.get('date_identified'),
            "Description": r.get('description'),
            "Priority": r.get('priority'),
            "Status": r.get('status'),
            "Issue Category": r.get('issue_category'),
            "Reported By": r.get('reported_by'),
            "Assigned To": r.get('assigned_to'),
            "Close Date": r.get('close_date'),
            "Impact": r.get('impact'),
            "User Affected": r.get('user_affected'),
            "Remarks": r.get('remarks')
        })
    df = pd.DataFrame(data)
    
    output = io.BytesIO()
    writer = pd.ExcelWriter(output, engine='xlsxwriter')
    df.to_excel(writer, index=False, sheet_name='Call Records', startrow=2)
    workbook = writer.book
    worksheet = writer.sheets['Call Records']
    
    title_format = workbook.add_format({'bold': True, 'font_size': 16, 'font_color': '#003366', 'align': 'left', 'valign': 'vcenter'})
    header_format = workbook.add_format({'bold': True, 'text_wrap': True, 'valign': 'top', 'fg_color': '#003366', 'font_color': '#FFFFFF', 'border': 1})
    cell_format = workbook.add_format({'border': 1, 'valign': 'top', 'text_wrap': True})
    date_format = workbook.add_format({'border': 1, 'valign': 'top', 'text_wrap': True, 'num_format': 'dd/mm/yyyy'})

    worksheet.merge_range('A1:L1', 'Call Records Report', title_format)
    for col_num, header in enumerate(df.columns):
        worksheet.write(2, col_num, header, header_format)
        
    for row_num, row_data in enumerate(data):
        for col_num, (key, value) in enumerate(row_data.items()):
            if value is None: value = ""
            fmt = date_format if key == "Date Identified" else cell_format
            worksheet.write(row_num + 3, col_num, value, fmt)
            
    worksheet.set_column('A:A', 8); worksheet.set_column('B:B', 15); worksheet.set_column('C:C', 40); worksheet.set_column('D:D', 10)
    worksheet.set_column('E:E', 12); worksheet.set_column('F:F', 20); worksheet.set_column('G:G', 15); worksheet.set_column('H:H', 15)
    worksheet.set_column('I:L', 20)
    
    writer.close()
    output.seek(0)
    headers = {'Content-Disposition': 'attachment; filename="call_records.xlsx"'}
    return StreamingResponse(output, headers=headers)

@app.post("/api/import/csv")
def import_csv(file: bytes = File(...)):
    try:
        df = pd.read_csv(io.BytesIO(file), encoding='utf-8')
    except UnicodeDecodeError:
        try: df = pd.read_csv(io.BytesIO(file), encoding='cp1252')
        except Exception: df = pd.read_csv(io.BytesIO(file), encoding='latin1')

    try:
        df.columns = [c.strip().lower().replace(' ', '_').replace('/', '_') for c in df.columns]
        count = 0
        insert_buffer = []
        for _, row in df.iterrows():
            def get_val(col_name):
                if col_name in df.columns and pd.notna(row[col_name]):
                    return str(row[col_name]).strip() if isinstance(row[col_name], str) else row[col_name]
                return None

            date_id = get_val('date_identified')
            close_d = get_val('close_date')
            
            if date_id:
                try: date_id = str(pd.to_datetime(date_id, dayfirst=True).date())
                except: date_id = None
                
            if close_d:
                try: close_d = str(pd.to_datetime(close_d, dayfirst=True).date())
                except: close_d = None
            
            record_data = {
                "date_identified": date_id, "description": get_val('description'),
                "priority": get_val('priority'), "status": get_val('status'),
                "issue_category": get_val('issue_category'), "reported_by": get_val('reported_by'),
                "assigned_to": str(get_val('assigned_to')) if get_val('assigned_to') else None,
                "close_date": close_d, "impact": get_val('impact'),
                "user_affected": get_val('user_affected'), "remarks": get_val('remarks')
            }
            if not record_data['description'] and not record_data['date_identified']:
                continue

            insert_buffer.append(record_data)
            count += 1
            
        if insert_buffer:
            db.table('call_records').insert(insert_buffer).execute()
            
        return {"message": f"Successfully imported {count} records"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Import failed: {str(e)}")


@app.post("/api/upload-file/")
async def upload_file(file: UploadFile = File(...)):
    try:
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_location = f"{UPLOAD_DIR}/{unique_filename}"
        with open(file_location, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        return {"filename": unique_filename, "path": file_location}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

# Serve Frontend (Production)
FRONTEND_DIST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "dist")

if os.path.exists(FRONTEND_DIST):
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIST, "assets")), name="assets")
    
    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        if full_path.startswith("api"):
            raise HTTPException(status_code=404, detail="Not Found")
        possible_file = os.path.join(FRONTEND_DIST, full_path)
        if os.path.exists(possible_file) and os.path.isfile(possible_file):
             return FileResponse(possible_file)
        return FileResponse(os.path.join(FRONTEND_DIST, "index.html"))
