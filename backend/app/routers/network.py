from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Station, Service, LiveStatus
from app.schemas import NetworkResponse, NetworkNode, NetworkEdge

router = APIRouter(prefix="/network", tags=["Network"])

@router.get("", response_model=NetworkResponse)
async def get_network(db: Session = Depends(get_db)):
    """Returns the full transport network graph"""
    
    # Get all stations
    stations = db.query(Station).all()
    nodes = [
        NetworkNode(
            id=s.id,
            name=s.name,
            latitude=s.latitude,
            longitude=s.longitude,
            station_type=s.station_type
        )
        for s in stations
    ]
    
    # Get all services with live status
    services = db.query(Service).all()
    edges = []
    
    for service in services:
        live_status = db.query(LiveStatus).filter(LiveStatus.service_id == service.service_id).first()
        
        edges.append(NetworkEdge(
            from_station=service.station_from.name,
            to_station=service.station_to.name,
            mode=service.mode,
            route_id=service.route_id,
            travel_time=service.base_travel_time,
            current_delay=live_status.live_delay_minutes if live_status else 0,
            capacity=live_status.capacity_utilization if live_status else 0.5
        ))
    
    return NetworkResponse(nodes=nodes, edges=edges)
