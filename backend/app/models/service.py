from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class Service(Base):
    __tablename__ = "services"
    
    id = Column(Integer, primary_key=True, index=True)
    service_id = Column(String(50), nullable=False, unique=True, index=True)
    mode = Column(String(20), nullable=False)  # metro, bus, lastmile
    route_id = Column(String(50), nullable=False)
    station_from_id = Column(Integer, ForeignKey("stations.id"), nullable=False)
    station_to_id = Column(Integer, ForeignKey("stations.id"), nullable=False)
    scheduled_departure = Column(DateTime, nullable=False)
    scheduled_arrival = Column(DateTime, nullable=False)
    base_travel_time = Column(Integer, nullable=False)  # minutes
    frequency = Column(Integer, default=10)  # minutes between services
    
    station_from = relationship("Station", foreign_keys=[station_from_id])
    station_to = relationship("Station", foreign_keys=[station_to_id])
