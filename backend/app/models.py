from sqlalchemy import String, Text, Integer, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from .db import Base

# Роли в системе (храним строкой):
# - customer (Заказчик)
# - operator (Оператор)
# - master (Мастер)
# - quality_manager (Менеджер по качеству)
# - manager (Менеджер — управление пользователями)
# - admin (полный доступ)

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(200))
    login: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(30))

    # заявки, где пользователь назначен мастером (responsible)
    requests: Mapped[list["Request"]] = relationship(
        back_populates="responsible",
        cascade="save-update",
        foreign_keys="Request.responsible_user_id",
    )

    # заявки, созданные заказчиком (customer)
    customer_requests: Mapped[list["Request"]] = relationship(
        back_populates="customer_user",
        cascade="save-update",
        foreign_keys="Request.customer_user_id",
    )

class Request(Base):
    __tablename__ = "requests"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    request_number: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    equipment_type: Mapped[str] = mapped_column(String(120))
    device_model: Mapped[str] = mapped_column(String(120))
    problem_description: Mapped[str] = mapped_column(Text)

    customer_full_name: Mapped[str] = mapped_column(String(200))
    customer_phone: Mapped[str] = mapped_column(String(50))

    # если заявку создавал авторизованный заказчик
    customer_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    customer_user: Mapped["User | None"] = relationship(
        back_populates="customer_requests",
        foreign_keys=[customer_user_id],
    )

    status: Mapped[str] = mapped_column(String(30), default="open")  # open/in_repair/waiting_parts/done

    responsible_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    responsible: Mapped["User | None"] = relationship(
        back_populates="requests",
        foreign_keys=[responsible_user_id],
    )

    # дедлайн выполнения (можно продлевать)
    due_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    extended_due_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    start_repair_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    end_repair_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    comments: Mapped[list["RequestComment"]] = relationship(back_populates="request", cascade="all, delete-orphan")
    spare_parts: Mapped[list["SparePart"]] = relationship(back_populates="request", cascade="all, delete-orphan")

class RequestComment(Base):
    __tablename__ = "request_comments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    request_id: Mapped[int] = mapped_column(ForeignKey("requests.id", ondelete="CASCADE"))
    author_user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    comment_text: Mapped[str] = mapped_column(Text)

    request: Mapped["Request"] = relationship(back_populates="comments")

class SparePart(Base):
    __tablename__ = "request_spare_parts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    request_id: Mapped[int] = mapped_column(ForeignKey("requests.id", ondelete="CASCADE"))
    part_name: Mapped[str] = mapped_column(String(200))
    quantity: Mapped[int] = mapped_column(Integer)
    ordered_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    received_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)

    request: Mapped["Request"] = relationship(back_populates="spare_parts")
