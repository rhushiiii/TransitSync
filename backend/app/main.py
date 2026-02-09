from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager

from app.config import settings
from app.database import get_db, engine, Base
from app.routers import ingest_router, routing_router, prediction_router, network_router, alerts_router
from app.websocket.manager import manager
from app.services.simulator import DataSimulator

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database and seed data on startup"""
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Seed with simulated data
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        simulator = DataSimulator(db)
        simulator.seed_database()
        print("✅ Database seeded with simulated transit data")
    finally:
        db.close()
    
    yield
    
    # Cleanup on shutdown
    print("🛑 Shutting down TransitSync")

app = FastAPI(
    title="TransitSync API",
    description="Real-time multimodal public transport coordination system",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(ingest_router)
app.include_router(routing_router)
app.include_router(prediction_router)
app.include_router(network_router)
app.include_router(alerts_router)

@app.get("/")
async def root():
    return {
        "name": "TransitSync API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            # Echo back for heartbeat
            await websocket.send_json({"type": "pong", "message": data})
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/stations")
async def get_stations(db: Session = Depends(get_db)):
    """Get all stations"""
    from app.models import Station
    stations = db.query(Station).all()
    return [{"id": s.id, "name": s.name, "lat": s.latitude, "lon": s.longitude, "type": s.station_type} for s in stations]

@app.get("/routes")
async def get_routes(db: Session = Depends(get_db)):
    """Get all routes"""
    from app.models import Route
    routes = db.query(Route).all()
    return [{"id": r.route_id, "name": r.name, "mode": r.mode, "stations": r.stations, "color": r.color} for r in routes]

@app.post("/simulate/delay")
async def simulate_random_delay(db: Session = Depends(get_db)):
    """Simulate a random delay for testing"""
    simulator = DataSimulator(db)
    event = simulator.generate_random_delay_event()
    
    if event:
        from app.schemas import DelayInjection
        from app.routers.alerts import inject_delay
        
        injection = DelayInjection(**event)
        result = await inject_delay(injection, db)
        return result
    
    return {"message": "No services available for simulation"}

@app.post("/simulate/disruption/{route_id}")
async def simulate_route_disruption(route_id: str, db: Session = Depends(get_db)):
    """Simulate a disruption on a specific route"""
    simulator = DataSimulator(db)
    event = simulator.simulate_disruption(route_id)
    
    if event:
        from app.schemas import DisruptionInjection, AlertSeverity
        from app.routers.alerts import inject_disruption
        
        injection = DisruptionInjection(
            route_id=event["route_id"],
            affected_stations=event["affected_stations"],
            severity=AlertSeverity(event["severity"]),
            message=event["message"]
        )
        result = await inject_disruption(injection, db)
        return result
    
    return {"message": "Route not found"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
