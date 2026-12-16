from sqlalchemy import String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.database import Base

class MetricSetting(Base):
    __tablename__ = 'metric_settings'
    id: Mapped[int] = mapped_column(primary_key=True)
    metric_name: Mapped[str] = mapped_column(String(50), unique=True)
    formula: Mapped[str] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    kpis: Mapped[list['Kpi']] = relationship(back_populates='setting')
