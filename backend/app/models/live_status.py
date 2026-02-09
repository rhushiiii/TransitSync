from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base

class LiveStatus(Base):
    __tablename__ = "live_status"
    
    id = Column(Integer, primary_key=True, index=True)
    service_id = Column(String(50), ForeignKey("services.service_id"), nullable=False, index=True)
    live_delay_minutes = Column(Integer, default=0)
    capacity_utilization = Column(Float, default=0.5)  # 0-1
    status = Column(String(20), default="on_time")  # on_time, delayed, cancelled
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
