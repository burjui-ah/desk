import os
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from app.db import SessionLocal
from app import models
from app.security import hash_password

load_dotenv()

def main():
    db: Session = SessionLocal()
    try:
        if not db.query(models.User).filter(models.User.login=="admin").first():
            u = models.User(
                full_name="Администратор",
                login="admin",
                password_hash=hash_password("admin123"),
                role="admin",
            )
            db.add(u)
            db.commit()
            print("Created admin user: login=admin password=admin123")
        else:
            print("Admin user already exists")
    finally:
        db.close()

if __name__ == "__main__":
    main()
