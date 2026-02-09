from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List

from app.database import get_db
from app.models import Station, Service, LiveStatus
from app.schemas import RoutePlanRequest, RoutePlanResponse, RouteSegment
from app.services.pathfinder import PathFinder
from app.services.graph_builder import GraphBuilder

router = APIRouter(prefix="/plan-route", tags=["Routing"])

@router.post("", response_model=RoutePlanResponse)
async def plan_route(request: RoutePlanRequest, db: Session = Depends(get_db)):
    """Plan optimal multimodal route from origin to destination"""
    
    # Validate stations exist
    origin_station = db.query(Station).filter(Station.name == request.origin).first()
    dest_station = db.query(Station).filter(Station.name == request.destination).first()
    
    if not origin_station:
        raise HTTPException(status_code=404, detail=f"Origin station '{request.origin}' not found")
    if not dest_station:
        raise HTTPException(status_code=404, detail=f"Destination station '{request.destination}' not found")
    
    # Build graph and find path
    graph_builder = GraphBuilder(db)
    graph = graph_builder.build_graph()
    
    pathfinder = PathFinder(graph, db)
    result = pathfinder.find_optimal_route(
        origin=request.origin,
        destination=request.destination,
        departure_time=request.departure_time
    )
    
    if not result["path"]:
        raise HTTPException(status_code=404, detail="No route found between origin and destination")
    
    # Build response
    segments = []
    current_time = request.departure_time
    warnings = []
    
    for edge in result["edges"]:
        # Get live status
        live_status = db.query(LiveStatus).filter(LiveStatus.service_id == edge["service_id"]).first()
        delay = live_status.live_delay_minutes if live_status else 0
        capacity = live_status.capacity_utilization if live_status else 0.5
        
        departure = current_time + timedelta(minutes=delay)
        arrival = departure + timedelta(minutes=edge["travel_time"])
        
        # Generate instructions
        mode_name = edge["mode"].capitalize()
        instructions = f"Take {mode_name} {edge['route_id']} from {edge['from']} to {edge['to']}"
        
        if delay > 0:
            instructions += f" (delayed by {delay} min)"
            if delay > 10:
                warnings.append(f"Significant delay on {edge['route_id']}: {delay} minutes")
        
        if capacity > 0.8:
            warnings.append(f"High crowd levels on {edge['route_id']} ({int(capacity*100)}% capacity)")
        
        segments.append(RouteSegment(
            service_id=edge["service_id"],
            mode=edge["mode"],
            route_name=edge["route_id"],
            from_station=edge["from"],
            to_station=edge["to"],
            departure=departure,
            arrival=arrival,
            delay_minutes=delay,
            capacity=capacity,
            instructions=instructions
        ))
        
        current_time = arrival + timedelta(minutes=2)  # Transfer time
    
    arrival_time = segments[-1].arrival if segments else request.departure_time
    total_duration = int((arrival_time - request.departure_time).total_seconds() / 60)
    
    return RoutePlanResponse(
        origin=request.origin,
        destination=request.destination,
        departure_time=request.departure_time,
        arrival_time=arrival_time,
        total_duration_minutes=total_duration,
        segments=segments,
        transfer_count=len(segments) - 1,
        warnings=warnings
    )
