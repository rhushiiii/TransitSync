from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List

from app.database import get_db
from app.models import Station, Service, LiveStatus
from app.schemas import IngestRequest, IngestResponse, ServiceIngest
from app.services.graph_builder import GraphBuilder
from app.websocket.manager import manager

router = APIRouter(prefix="/ingest", tags=["Ingest"])

@router.post("", response_model=IngestResponse)
async def ingest_transport_data(request: IngestRequest, db: Session = Depends(get_db)):
    """Ingest live or simulated transport data"""
    ingested = 0
    
    for service_data in request.services:
        # Get or create stations
        station_from = db.query(Station).filter(Station.name == service_data.station_from).first()
        station_to = db.query(Station).filter(Station.name == service_data.station_to).first()
        
        if not station_from or not station_to:
            continue
        
        # Check if service exists
        existing_service = db.query(Service).filter(Service.service_id == service_data.service_id).first()
        
        if existing_service:
            # Update existing service
            existing_service.scheduled_departure = service_data.scheduled_departure
            existing_service.scheduled_arrival = service_data.scheduled_arrival
        else:
            # Create new service
            travel_time = int((service_data.scheduled_arrival - service_data.scheduled_departure).total_seconds() / 60)
            new_service = Service(
                service_id=service_data.service_id,
                mode=service_data.mode.value,
                route_id=service_data.route_id,
                station_from_id=station_from.id,
                station_to_id=station_to.id,
                scheduled_departure=service_data.scheduled_departure,
                scheduled_arrival=service_data.scheduled_arrival,
                base_travel_time=travel_time
            )
            db.add(new_service)
        
        # Update or create live status
        live_status = db.query(LiveStatus).filter(LiveStatus.service_id == service_data.service_id).first()
        
        if live_status:
            live_status.live_delay_minutes = service_data.live_delay_minutes
            live_status.capacity_utilization = service_data.capacity_utilization
            live_status.status = "delayed" if service_data.live_delay_minutes > 0 else "on_time"
        else:
            new_status = LiveStatus(
                service_id=service_data.service_id,
                live_delay_minutes=service_data.live_delay_minutes,
                capacity_utilization=service_data.capacity_utilization,
                status="delayed" if service_data.live_delay_minutes > 0 else "on_time"
            )
            db.add(new_status)
        
        ingested += 1
    
    db.commit()
    
    # Rebuild graph with new data
    graph_builder = GraphBuilder(db)
    graph_builder.rebuild_graph()
    
    # Broadcast update via WebSocket
    await manager.broadcast({
        "type": "data_update",
        "message": f"Ingested {ingested} services",
        "timestamp": datetime.now().isoformat()
    })
    
    return IngestResponse(
        ingested_count=ingested,
        message=f"Successfully ingested {ingested} transport services"
    )
