from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List

from app.database import get_db
from app.models import Alert, LiveStatus, Service
from app.schemas import AlertCreate, AlertResponse, DelayInjection, DisruptionInjection
from app.websocket.manager import manager

router = APIRouter(prefix="/alerts", tags=["Alerts"])

@router.get("", response_model=List[AlertResponse])
async def get_active_alerts(db: Session = Depends(get_db)):
    """Returns all active disruption alerts"""
    alerts = db.query(Alert).filter(Alert.is_active == True).order_by(Alert.created_at.desc()).all()
    return alerts

@router.post("", response_model=AlertResponse)
async def create_alert(alert: AlertCreate, db: Session = Depends(get_db)):
    """Create a new alert"""
    new_alert = Alert(
        alert_type=alert.alert_type.value,
        severity=alert.severity.value,
        title=alert.title,
        message=alert.message,
        affected_services=alert.affected_services,
        affected_stations=alert.affected_stations
    )
    db.add(new_alert)
    db.commit()
    db.refresh(new_alert)
    
    # Broadcast alert via WebSocket
    await manager.broadcast({
        "type": "alert",
        "alert": {
            "id": new_alert.id,
            "type": new_alert.alert_type,
            "severity": new_alert.severity,
            "title": new_alert.title,
            "message": new_alert.message
        },
        "timestamp": datetime.now().isoformat()
    })
    
    return new_alert

@router.post("/inject-delay")
async def inject_delay(injection: DelayInjection, db: Session = Depends(get_db)):
    """Admin: Inject delay into a service for testing"""
    
    # Find service
    service = db.query(Service).filter(Service.service_id == injection.service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail=f"Service '{injection.service_id}' not found")
    
    # Update live status
    live_status = db.query(LiveStatus).filter(LiveStatus.service_id == injection.service_id).first()
    
    if live_status:
        live_status.live_delay_minutes = injection.delay_minutes
        live_status.status = "delayed" if injection.delay_minutes > 0 else "on_time"
    else:
        live_status = LiveStatus(
            service_id=injection.service_id,
            live_delay_minutes=injection.delay_minutes,
            status="delayed" if injection.delay_minutes > 0 else "on_time"
        )
        db.add(live_status)
    
    # Create alert
    alert = Alert(
        alert_type="delay",
        severity="medium" if injection.delay_minutes < 15 else "high",
        title=f"Delay on {service.route_id}",
        message=f"{injection.reason}. Service {injection.service_id} delayed by {injection.delay_minutes} minutes.",
        affected_services=injection.service_id
    )
    db.add(alert)
    db.commit()
    
    # Broadcast via WebSocket
    await manager.broadcast({
        "type": "delay_update",
        "service_id": injection.service_id,
        "route_id": service.route_id,
        "delay_minutes": injection.delay_minutes,
        "reason": injection.reason,
        "timestamp": datetime.now().isoformat()
    })
    
    return {
        "message": f"Injected {injection.delay_minutes} minute delay on service {injection.service_id}",
        "service_id": injection.service_id,
        "delay_minutes": injection.delay_minutes
    }

@router.post("/inject-disruption")
async def inject_disruption(disruption: DisruptionInjection, db: Session = Depends(get_db)):
    """Admin: Inject a disruption affecting multiple stations"""
    
    # Create alert
    alert = Alert(
        alert_type="disruption",
        severity=disruption.severity.value,
        title=f"Disruption on {disruption.route_id}",
        message=disruption.message,
        affected_stations=",".join(disruption.affected_stations)
    )
    db.add(alert)
    
    # Cancel affected services
    affected_services = db.query(Service).filter(Service.route_id == disruption.route_id).all()
    cancelled_count = 0
    
    for service in affected_services:
        live_status = db.query(LiveStatus).filter(LiveStatus.service_id == service.service_id).first()
        if live_status:
            live_status.status = "cancelled"
            live_status.live_delay_minutes = 999
        else:
            db.add(LiveStatus(
                service_id=service.service_id,
                status="cancelled",
                live_delay_minutes=999
            ))
        cancelled_count += 1
    
    db.commit()
    
    # Broadcast via WebSocket
    await manager.broadcast({
        "type": "disruption",
        "route_id": disruption.route_id,
        "affected_stations": disruption.affected_stations,
        "severity": disruption.severity.value,
        "message": disruption.message,
        "timestamp": datetime.now().isoformat()
    })
    
    return {
        "message": f"Disruption created on {disruption.route_id}",
        "affected_services": cancelled_count,
        "affected_stations": disruption.affected_stations
    }

@router.delete("/{alert_id}")
async def resolve_alert(alert_id: int, db: Session = Depends(get_db)):
    """Resolve an alert"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.is_active = False
    alert.resolved_at = datetime.now()
    db.commit()
    
    await manager.broadcast({
        "type": "alert_resolved",
        "alert_id": alert_id,
        "timestamp": datetime.now().isoformat()
    })
    
    return {"message": f"Alert {alert_id} resolved"}
