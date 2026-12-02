from __future__ import annotations
from datetime import datetime
from sqlalchemy import String, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.database import Base

class Role(Base):
    __tablename__ = 'roles'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30), unique=True)
    users: Mapped[list['User']] = relationship(back_populates='role')

class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    email: Mapped[str] = mapped_column(String(100), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role_id: Mapped[int] = mapped_column(ForeignKey('roles.id', ondelete='RESTRICT'))
    created_at: Mapped[datetime] = mapped_column(server_default=func.current_timestamp())
    role: Mapped['Role'] = relationship(back_populates='users')
    sales: Mapped[list['Sale']] = relationship(back_populates='manager', passive_deletes='all')
    reports: Mapped[list['Report']] = relationship(back_populates='creator', passive_deletes='all')
