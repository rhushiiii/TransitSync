from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func
from app.database import Base

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    alert_type = Column(String(50), nullable=False)  # delay, disruption, missed_connection, reroute
    severity = Column(String(20), default="medium")  # low, medium, high, critical
    title = Column(String(200), nullable=False)
    message = Column(String(500), nullable=False)
    affected_services = Column(String(500), nullable=True)  # Comma-separated service IDs
    affected_stations = Column(String(500), nullable=True)  # Comma-separated station names
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    resolved_at = Column(DateTime, nullable=True)
