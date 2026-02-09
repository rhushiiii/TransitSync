from sqlalchemy import Column, Integer, String, Float
from app.database import Base

class Station(Base):
    __tablename__ = "stations"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    station_type = Column(String(50), default="multi")  # metro, bus, lastmile, multi
    zone = Column(String(50), nullable=True)
