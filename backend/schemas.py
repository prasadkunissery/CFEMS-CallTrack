from pydantic import BaseModel
from typing import Optional
from datetime import date

class CallRecordBase(BaseModel):
    date_identified: Optional[date] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    issue_category: Optional[str] = None
    reported_by: Optional[str] = None
    assigned_to: Optional[str] = None
    close_date: Optional[date] = None
    impact: Optional[str] = None
    user_affected: Optional[str] = None
    remarks: Optional[str] = None
    attachment_path: Optional[str] = None

class CallRecordCreate(CallRecordBase):
    pass

class CallRecordUpdate(CallRecordBase):
    pass

class CallRecord(CallRecordBase):
    id: int

    class Config:
        orm_mode = True

class DropdownOptionBase(BaseModel):
    category: str
    value: str
    label: str
    is_active: bool = True

class DropdownOptionCreate(DropdownOptionBase):
    pass

class DropdownOptionUpdate(DropdownOptionBase):
    pass

class DropdownOption(DropdownOptionBase):
    id: int

    class Config:
        orm_mode = True
