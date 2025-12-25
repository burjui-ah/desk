from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List

# ---- Auth ----
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class LoginRequest(BaseModel):
    login: str
    password: str

class UserOut(BaseModel):
    id: int
    full_name: str
    login: str
    role: str

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    full_name: str = Field(min_length=3, max_length=200)
    login: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=4, max_length=100)
    role: str = Field(pattern="^(admin|manager|quality_manager|operator|master|customer)$")

class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=3, max_length=200)
    login: Optional[str] = Field(default=None, min_length=3, max_length=100)
    password: Optional[str] = Field(default=None, min_length=4, max_length=100)
    role: Optional[str] = Field(default=None, pattern="^(admin|manager|quality_manager|operator|master|customer)$")

# ---- Requests ----
class RequestBase(BaseModel):
    # request_number можно не передавать: будет сгенерирован на бэкенде
    request_number: Optional[str] = Field(default=None, min_length=1, max_length=50)
    equipment_type: str = Field(min_length=1, max_length=120)
    device_model: str = Field(min_length=1, max_length=120)
    problem_description: str = Field(min_length=1)
    customer_full_name: str = Field(min_length=3, max_length=200)
    customer_phone: str = Field(min_length=3, max_length=50)
    status: str = Field(default="open", pattern="^(open|in_repair|waiting_parts|done)$")
    responsible_user_id: Optional[int] = None
    customer_user_id: Optional[int] = None
    due_at: Optional[datetime] = None
    extended_due_at: Optional[datetime] = None
    start_repair_at: Optional[datetime] = None
    end_repair_at: Optional[datetime] = None

class RequestCreate(RequestBase):
    pass

class RequestUpdate(BaseModel):
    request_number: Optional[str] = Field(default=None, min_length=1, max_length=50)
    equipment_type: Optional[str] = None
    device_model: Optional[str] = None
    problem_description: Optional[str] = None
    customer_full_name: Optional[str] = None
    customer_phone: Optional[str] = None
    status: Optional[str] = Field(default=None, pattern="^(open|in_repair|waiting_parts|done)$")
    responsible_user_id: Optional[int] = None
    customer_user_id: Optional[int] = None
    due_at: Optional[datetime] = None
    extended_due_at: Optional[datetime] = None
    start_repair_at: Optional[datetime] = None
    end_repair_at: Optional[datetime] = None

class RequestOut(BaseModel):
    id: int
    request_number: str
    created_at: datetime
    equipment_type: str
    device_model: str
    problem_description: str
    customer_full_name: str
    customer_phone: str
    status: str
    responsible_user_id: Optional[int]
    customer_user_id: Optional[int]
    due_at: Optional[datetime]
    extended_due_at: Optional[datetime]
    start_repair_at: Optional[datetime]
    end_repair_at: Optional[datetime]

    class Config:
        from_attributes = True

# ---- Comments ----
class CommentCreate(BaseModel):
    comment_text: str = Field(min_length=1)

class CommentOut(BaseModel):
    id: int
    request_id: int
    author_user_id: int
    created_at: datetime
    comment_text: str
    class Config:
        from_attributes = True

# ---- Spare parts ----
class SparePartCreate(BaseModel):
    part_name: str = Field(min_length=1, max_length=200)
    quantity: int = Field(ge=1)
    ordered_at: Optional[datetime] = None
    received_at: Optional[datetime] = None
    note: Optional[str] = None

class SparePartUpdate(BaseModel):
    part_name: Optional[str] = None
    quantity: Optional[int] = Field(default=None, ge=1)
    ordered_at: Optional[datetime] = None
    received_at: Optional[datetime] = None
    note: Optional[str] = None

class SparePartOut(BaseModel):
    id: int
    request_id: int
    part_name: str
    quantity: int
    ordered_at: datetime
    received_at: Optional[datetime]
    note: Optional[str]
    class Config:
        from_attributes = True

# ---- Stats ----
class FaultBucket(BaseModel):
    name: str
    count: int

class StatsSummary(BaseModel):
    total_count: int
    completed_count: int
    avg_repair_time_minutes: int
    faults_breakdown: List[FaultBucket]
    equipment_type_breakdown: List[FaultBucket]
