from sqlalchemy import Column, Integer, String, JSON, DateTime
from sqlalchemy.sql import func
from app.database import Base

class Route(Base):
    __tablename__ = "routes"
    
    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(String(50), nullable=False, unique=True, index=True)
    name = Column(String(100), nullable=False)
    mode = Column(String(20), nullable=False)  # metro, bus, lastmile
    stations = Column(JSON, nullable=False)  # List of station IDs in order
    color = Column(String(10), default="#3B82F6")
    created_at = Column(DateTime, server_default=func.now())
