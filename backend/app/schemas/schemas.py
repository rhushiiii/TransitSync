from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from enum import Enum

# Enums
class TransportMode(str, Enum):
    metro = "metro"
    bus = "bus"
    lastmile = "lastmile"

class AlertSeverity(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"

class AlertType(str, Enum):
    delay = "delay"
    disruption = "disruption"
    missed_connection = "missed_connection"
    reroute = "reroute"

# Station Schemas
class StationBase(BaseModel):
    name: str
    latitude: float
    longitude: float
    station_type: str = "multi"
    zone: Optional[str] = None

class StationCreate(StationBase):
    pass

class StationResponse(StationBase):
    id: int
    
    class Config:
        from_attributes = True

# Service Schemas
class ServiceBase(BaseModel):
    service_id: str
    mode: TransportMode
    route_id: str
    station_from: str
    station_to: str
    scheduled_departure: datetime
    scheduled_arrival: datetime

class ServiceIngest(BaseModel):
    service_id: str
    mode: TransportMode
    route_id: str
    station_from: str
    station_to: str
    scheduled_departure: datetime
    scheduled_arrival: datetime
    live_delay_minutes: int = 0
    capacity_utilization: float = 0.5

class ServiceResponse(BaseModel):
    service_id: str
    mode: str
    route_id: str
    station_from: str
    station_to: str
    scheduled_departure: datetime
    scheduled_arrival: datetime
    live_delay_minutes: int
    capacity_utilization: float
    
    class Config:
        from_attributes = True

# Live Status Schemas
class LiveStatusUpdate(BaseModel):
    service_id: str
    live_delay_minutes: int
    capacity_utilization: float = 0.5
    status: str = "on_time"

class LiveStatusResponse(BaseModel):
    service_id: str
    live_delay_minutes: int
    capacity_utilization: float
    status: str
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Route Planning Schemas
class RoutePlanRequest(BaseModel):
    origin: str
    destination: str
    departure_time: datetime

class RouteSegment(BaseModel):
    service_id: str
    mode: str
    route_name: str
    from_station: str
    to_station: str
    departure: datetime
    arrival: datetime
    delay_minutes: int
    capacity: float
    instructions: str

class RoutePlanResponse(BaseModel):
    origin: str
    destination: str
    departure_time: datetime
    arrival_time: datetime
    total_duration_minutes: int
    segments: List[RouteSegment]
    transfer_count: int
    warnings: List[str]

# Prediction Schemas
class PredictMissRequest(BaseModel):
    service_id: str
    connecting_service_id: str
    transfer_station: str

class PredictMissResponse(BaseModel):
    will_miss_connection: bool
    probability: float
    buffer_time_minutes: int
    available_buffer_minutes: int
    reason: str
    alternative_services: List[str]

# Alert Schemas
class AlertCreate(BaseModel):
    alert_type: AlertType
    severity: AlertSeverity = AlertSeverity.medium
    title: str
    message: str
    affected_services: Optional[str] = None
    affected_stations: Optional[str] = None

class AlertResponse(BaseModel):
    id: int
    alert_type: str
    severity: str
    title: str
    message: str
    affected_services: Optional[str]
    affected_stations: Optional[str]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Network Graph Schema
class NetworkNode(BaseModel):
    id: int
    name: str
    latitude: float
    longitude: float
    station_type: str

class NetworkEdge(BaseModel):
    from_station: str
    to_station: str
    mode: str
    route_id: str
    travel_time: int
    current_delay: int
    capacity: float

class NetworkResponse(BaseModel):
    nodes: List[NetworkNode]
    edges: List[NetworkEdge]

# Ingest Schemas
class IngestRequest(BaseModel):
    services: List[ServiceIngest]

class IngestResponse(BaseModel):
    ingested_count: int
    message: str

# Delay Injection (Admin)
class DelayInjection(BaseModel):
    service_id: str
    delay_minutes: int
    reason: str = "Manual injection"

class DisruptionInjection(BaseModel):
    route_id: str
    affected_stations: List[str]
    severity: AlertSeverity
    message: str
