from __future__ import annotations
from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.database import Base

class MetricSetting(Base):
    __tablename__ = 'metric_settings'
    id: Mapped[int] = mapped_column(primary_key=True)
    metric_name: Mapped[str] = mapped_column(String(50), unique=True)
    formula: Mapped[str] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(default=True)
    kpis: Mapped[list['Kpi']] = relationship(back_populates='setting', passive_deletes='all')
