from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..db import get_db
from .. import models
from ..schemas import UserOut, UserCreate, UserUpdate
from ..security import hash_password
from ..deps import require_roles

router = APIRouter(prefix="/users", tags=["users"])

@router.get("", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), _=Depends(require_roles("admin","manager","quality_manager"))):
    return db.query(models.User).order_by(models.User.full_name.asc()).all()

@router.post("", response_model=UserOut)
def create_user(payload: UserCreate, db: Session = Depends(get_db), _=Depends(require_roles("admin","manager"))):
    exists = db.query(models.User).filter(models.User.login == payload.login).first()
    if exists:
        raise HTTPException(status_code=400, detail="Login already exists")
    user = models.User(
        full_name=payload.full_name,
        login=payload.login,
        password_hash=hash_password(payload.password),
        role=payload.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.put("/{user_id}", response_model=UserOut)
def update_user(user_id: int, payload: UserUpdate, db: Session = Depends(get_db), _=Depends(require_roles("admin","manager","quality_manager"))):
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if payload.full_name is not None:
        user.full_name = payload.full_name
    if payload.login is not None:
        if db.query(models.User).filter(models.User.login == payload.login, models.User.id != user_id).first():
            raise HTTPException(status_code=400, detail="Login already exists")
        user.login = payload.login
    if payload.password is not None:
        user.password_hash = hash_password(payload.password)
    if payload.role is not None:
        user.role = payload.role
    db.commit()
    db.refresh(user)
    return user

@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), _=Depends(require_roles("admin","manager"))):
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
    return {"status": "ok"}
