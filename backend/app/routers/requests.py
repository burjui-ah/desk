from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from ..db import get_db
from .. import models
from ..schemas import RequestCreate, RequestUpdate, RequestOut, CommentCreate, CommentOut, SparePartCreate, SparePartOut, SparePartUpdate
from ..deps import require_roles, get_current_user

ALLOWED_STATUSES = ("open","in_repair","waiting_parts","done")

def _ensure_request_access(user: models.User, r: models.Request):
    """Базовая проверка видимости заявки по роли."""
    if user.role in ("admin","manager","operator","quality_manager"):
        return
    if user.role == "customer":
        if r.customer_user_id != user.id:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return
    if user.role == "master":
        if r.responsible_user_id != user.id:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return
    raise HTTPException(status_code=403, detail="Insufficient permissions")

router = APIRouter(prefix="/requests", tags=["requests"])

@router.get("", response_model=list[RequestOut])
def list_requests(
    request_number: str | None = None,
    status: str | None = None,
    equipment_type: str | None = None,
    responsible_user_id: int | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    q = db.query(models.Request)

    # Ограничение видимости по ролям
    if user.role == "customer":
        q = q.filter(models.Request.customer_user_id == user.id)
    elif user.role == "master":
        q = q.filter(models.Request.responsible_user_id == user.id)
    elif user.role in ("admin","manager","operator","quality_manager"):
        pass
    else:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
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

@router.post("", response_model=RequestOut)
def create_request(payload: RequestCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    # Заказчик / оператор / менеджер / админ могут создавать
    if user.role not in ("admin","manager","operator","customer"):
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    data = payload.model_dump()

    # если request_number не передали — генерируем
    if not data.get("request_number"):
        today = datetime.utcnow().strftime("%Y%m%d")
        # простой счётчик на дату
        prefix = f"REQ-{today}-"
        last = (
            db.query(models.Request)
            .filter(models.Request.request_number.like(prefix + "%"))
            .order_by(models.Request.request_number.desc())
            .first()
        )
        n = 1
        if last:
            try:
                n = int(last.request_number.split("-")[-1]) + 1
            except Exception:
                n = 1
        data["request_number"] = f"{prefix}{n:04d}"

    if db.query(models.Request).filter(models.Request.request_number == data["request_number"]).first():
        raise HTTPException(status_code=400, detail="Request number already exists")

    # привязка заявки к заказчику, если создаёт customer
    if user.role == "customer":
        data["customer_user_id"] = user.id

    r = models.Request(**data)
    db.add(r)
    db.commit()
    db.refresh(r)
    return r

@router.get("/{request_id}", response_model=RequestOut)
def get_request(request_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    r = db.get(models.Request, request_id)
    if not r:
        raise HTTPException(status_code=404, detail="Request not found")
    _ensure_request_access(user, r)
    return r

@router.put("/{request_id}", response_model=RequestOut)
def update_request(request_id: int, payload: RequestUpdate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    r = db.get(models.Request, request_id)
    if not r:
        raise HTTPException(status_code=404, detail="Request not found")

    # кто может редактировать:
    # admin/manager/operator/quality_manager — любые поля
    # customer — только свои, и только данные клиента/описание/оборудование (без статуса/назначения)
    # master — только назначенную, и только тех. поля (описание/оборудование) + дедлайн/продление запрещаем
    _ensure_request_access(user, r)

    data = payload.model_dump(exclude_unset=True)

    if user.role == "customer":
        # запрещаем критические поля
        for forbidden in ("status","responsible_user_id","customer_user_id","due_at","extended_due_at","start_repair_at","end_repair_at"):
            data.pop(forbidden, None)

    if user.role == "master":
        for forbidden in ("request_number","customer_full_name","customer_phone","customer_user_id","responsible_user_id","due_at","extended_due_at"):
            data.pop(forbidden, None)

    if user.role == "operator":
        # оператор регистрирует и правит карточку, но не управляет ремонтом
        for forbidden in ("status","responsible_user_id","start_repair_at","end_repair_at"):
            data.pop(forbidden, None)

    for k,v in data.items():
        setattr(r, k, v)
    db.commit()
    db.refresh(r)
    return r

@router.patch("/{request_id}/status", response_model=RequestOut)
def set_status(request_id: int, status: str, db: Session = Depends(get_db), user=Depends(get_current_user)):
    if status not in ALLOWED_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid status")
    r = db.get(models.Request, request_id)
    if not r:
        raise HTTPException(status_code=404, detail="Request not found")

    # статусы меняют: admin/manager/quality_manager; мастер — только на своей заявке
    if user.role in ("admin","manager","quality_manager"):
        pass
    elif user.role == "master":
        _ensure_request_access(user, r)
    else:
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    r.status = status
    # auto timestamps
    if status == "in_repair" and r.start_repair_at is None:
        r.start_repair_at = datetime.utcnow()
    if status == "done" and r.end_repair_at is None:
        r.end_repair_at = datetime.utcnow()
    db.commit()
    db.refresh(r)
    return r

@router.patch("/{request_id}/assign", response_model=RequestOut)
def assign(request_id: int, responsible_user_id: int | None, db: Session = Depends(get_db), user=Depends(get_current_user)):
    # назначать мастеров могут admin/manager/quality_manager
    if user.role not in ("admin","manager","quality_manager"):
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    r = db.get(models.Request, request_id)
    if not r:
        raise HTTPException(status_code=404, detail="Request not found")
    if responsible_user_id is not None and not db.get(models.User, responsible_user_id):
        raise HTTPException(status_code=400, detail="User not found")
    # можно назначать только пользователя с ролью master
    if responsible_user_id is not None:
        u = db.get(models.User, responsible_user_id)
        if u and u.role != "master":
            raise HTTPException(status_code=400, detail="Responsible must have role 'master'")
    r.responsible_user_id = responsible_user_id
    db.commit()
    db.refresh(r)
    return r

@router.patch("/{request_id}/extend-deadline", response_model=RequestOut)
def extend_deadline(request_id: int, extended_due_at: datetime, db: Session = Depends(get_db), user=Depends(get_current_user)):
    # продлевать сроки могут admin/manager/quality_manager
    if user.role not in ("admin","manager","quality_manager"):
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    r = db.get(models.Request, request_id)
    if not r:
        raise HTTPException(status_code=404, detail="Request not found")
    r.extended_due_at = extended_due_at
    db.commit()
    db.refresh(r)
    return r

@router.delete("/{request_id}")
def delete_request(request_id: int, db: Session = Depends(get_db), _=Depends(require_roles("admin","manager"))):
    r = db.get(models.Request, request_id)
    if not r:
        raise HTTPException(status_code=404, detail="Request not found")
    db.delete(r)
    db.commit()
    return {"status":"ok"}

# ---- Comments ----
@router.get("/{request_id}/comments", response_model=list[CommentOut])
def list_comments(request_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    r = db.get(models.Request, request_id)
    if not r:
        raise HTTPException(status_code=404, detail="Request not found")
    _ensure_request_access(user, r)
    return (
        db.query(models.RequestComment)
        .filter(models.RequestComment.request_id==request_id)
        .order_by(models.RequestComment.created_at.asc())
        .all()
    )

@router.post("/{request_id}/comments", response_model=CommentOut)
def add_comment(request_id: int, payload: CommentCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    r = db.get(models.Request, request_id)
    if not r:
        raise HTTPException(status_code=404, detail="Request not found")
    _ensure_request_access(user, r)
    c = models.RequestComment(request_id=request_id, author_user_id=user.id, comment_text=payload.comment_text)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

# ---- Spare parts ----
@router.get("/{request_id}/spare-parts", response_model=list[SparePartOut])
def list_parts(request_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    r = db.get(models.Request, request_id)
    if not r:
        raise HTTPException(status_code=404, detail="Request not found")
    _ensure_request_access(user, r)
    return (
        db.query(models.SparePart)
        .filter(models.SparePart.request_id==request_id)
        .order_by(models.SparePart.ordered_at.asc())
        .all()
    )

@router.post("/{request_id}/spare-parts", response_model=SparePartOut)
def add_part(request_id: int, payload: SparePartCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    r = db.get(models.Request, request_id)
    if not r:
        raise HTTPException(status_code=404, detail="Request not found")
    # комплектующие ведут мастер (на своей заявке) и админ/менеджеры
    if user.role in ("admin","manager","quality_manager"):
        pass
    elif user.role == "master":
        _ensure_request_access(user, r)
    else:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    data = payload.model_dump()
    if data.get("ordered_at") is None:
        data["ordered_at"] = datetime.utcnow()
    p = models.SparePart(request_id=request_id, **data)
    db.add(p)
    db.commit()
    db.refresh(p)
    return p

@router.put("/spare-parts/{part_id}", response_model=SparePartOut)
def update_part(part_id: int, payload: SparePartUpdate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    p = db.get(models.SparePart, part_id)
    if not p:
        raise HTTPException(status_code=404, detail="Part not found")
    r = db.get(models.Request, p.request_id)
    if not r:
        raise HTTPException(status_code=404, detail="Request not found")
    if user.role in ("admin","manager","quality_manager"):
        pass
    elif user.role == "master":
        _ensure_request_access(user, r)
    else:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    data = payload.model_dump(exclude_unset=True)
    for k,v in data.items():
        setattr(p,k,v)
    db.commit()
    db.refresh(p)
    return p

@router.delete("/spare-parts/{part_id}")
def delete_part(part_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    p = db.get(models.SparePart, part_id)
    if not p:
        raise HTTPException(status_code=404, detail="Part not found")
    r = db.get(models.Request, p.request_id)
    if not r:
        raise HTTPException(status_code=404, detail="Request not found")
    if user.role in ("admin","manager","quality_manager"):
        pass
    elif user.role == "master":
        _ensure_request_access(user, r)
    else:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    db.delete(p)
    db.commit()
    return {"status":"ok"}
