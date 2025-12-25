from sqlalchemy.orm import Session
from sqlalchemy import or_
from datetime import datetime
from . import models
from .security import hash_password

# ---- Users ----
def create_user(db: Session, full_name: str, login: str, password: str, role: str):
    user = models.User(full_name=full_name, login=login, password_hash=hash_password(password), role=role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

# ---- Requests ----
def list_requests(
    db: Session,
    request_number: str | None = None,
    status: str | None = None,
    equipment_type: str | None = None,
    responsible_user_id: int | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
):
    q = db.query(models.Request)
    if request_number:
        q = q.filter(models.Request.request_number.contains(request_number))
    if status:
        q = q.filter(models.Request.status == status)
    if equipment_type:
        q = q.filter(models.Request.equipment_type.contains(equipment_type))
    if responsible_user_id is not None:
        q = q.filter(models.Request.responsible_user_id == responsible_user_id)
    if date_from:
        q = q.filter(models.Request.created_at >= date_from)
    if date_to:
        q = q.filter(models.Request.created_at <= date_to)
    return q.order_by(models.Request.created_at.desc()).all()
