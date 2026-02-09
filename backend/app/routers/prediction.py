from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Service, LiveStatus
from app.schemas import PredictMissRequest, PredictMissResponse
from app.services.predictor import ConnectionPredictor

router = APIRouter(prefix="/predict-miss", tags=["Prediction"])

@router.post("", response_model=PredictMissResponse)
async def predict_missed_connection(request: PredictMissRequest, db: Session = Depends(get_db)):
    """Predict if a connection will be missed based on current delays"""
    
    # Get services
    service1 = db.query(Service).filter(Service.service_id == request.service_id).first()
    service2 = db.query(Service).filter(Service.service_id == request.connecting_service_id).first()
    
    if not service1:
        raise HTTPException(status_code=404, detail=f"Service '{request.service_id}' not found")
    if not service2:
        raise HTTPException(status_code=404, detail=f"Connecting service '{request.connecting_service_id}' not found")
    
    # Get live status
    status1 = db.query(LiveStatus).filter(LiveStatus.service_id == request.service_id).first()
    status2 = db.query(LiveStatus).filter(LiveStatus.service_id == request.connecting_service_id).first()
    
    predictor = ConnectionPredictor(db)
    result = predictor.predict_miss(
        arriving_service=service1,
        arriving_status=status1,
        departing_service=service2,
        departing_status=status2,
        transfer_station=request.transfer_station
    )
    
    return PredictMissResponse(
        will_miss_connection=result["will_miss"],
        probability=result["probability"],
        buffer_time_minutes=result["required_buffer"],
        available_buffer_minutes=result["available_buffer"],
        reason=result["reason"],
        alternative_services=result["alternatives"]
    )
