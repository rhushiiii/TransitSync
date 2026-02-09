from sqlalchemy.orm import Session
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from app.models import Service, LiveStatus
from app.config import settings

class ConnectionPredictor:
    """Predicts missed connections based on delays and buffer times"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def predict_miss(self, arriving_service: Service, arriving_status: Optional[LiveStatus],
                    departing_service: Service, departing_status: Optional[LiveStatus],
                    transfer_station: str) -> Dict:
        """
        Predict if a connection will be missed
        
        Logic:
        1. Calculate actual arrival time (scheduled + delay)
        2. Calculate available buffer (departure - arrival)
        3. Apply historical delay patterns (simulated)
        4. Determine miss probability
        """
        # Get delays
        arriving_delay = arriving_status.live_delay_minutes if arriving_status else 0
        departing_delay = departing_status.live_delay_minutes if departing_status else 0
        
        # Calculate times
        actual_arrival = arriving_service.scheduled_arrival + timedelta(minutes=arriving_delay)
        actual_departure = departing_service.scheduled_departure + timedelta(minutes=departing_delay)
        
        # Available buffer (can be negative if already missed)
        available_buffer = int((actual_departure - actual_arrival).total_seconds() / 60)
        
        # Required buffer based on station type and modes
        required_buffer = self._calculate_required_buffer(
            arriving_service.mode,
            departing_service.mode,
            transfer_station
        )
        
        # Calculate miss probability
        if available_buffer < 0:
            probability = 1.0
            will_miss = True
            reason = f"Connection already missed. Arriving {abs(available_buffer)} minutes after departure."
        elif available_buffer < required_buffer:
            # Probabilistic miss based on buffer shortage
            shortage = required_buffer - available_buffer
            probability = min(0.95, 0.3 + (shortage / required_buffer) * 0.6)
            will_miss = probability > 0.5
            reason = f"High risk: Only {available_buffer} min buffer vs {required_buffer} min required."
        else:
            # Safe buffer, but factor in delay volatility
            excess = available_buffer - required_buffer
            probability = max(0.05, 0.3 - (excess / 10) * 0.1)
            will_miss = False
            reason = f"Safe connection: {available_buffer} min buffer available."
        
        # Find alternative services
        alternatives = self._find_alternatives(
            departing_service.route_id,
            departing_service.station_from.name if hasattr(departing_service.station_from, 'name') else transfer_station,
            actual_arrival
        )
        
        return {
            "will_miss": will_miss,
            "probability": round(probability, 2),
            "required_buffer": required_buffer,
            "available_buffer": available_buffer,
            "reason": reason,
            "alternatives": alternatives
        }
    
    def _calculate_required_buffer(self, from_mode: str, to_mode: str, station: str) -> int:
        """
        Calculate required buffer time based on:
        - Mode of transport
        - Station complexity
        - Time of day patterns
        """
        base_buffer = settings.DEFAULT_BUFFER_TIME
        
        # Mode-based adjustments
        mode_penalties = {
            ("metro", "metro"): 0,
            ("metro", "bus"): 3,
            ("bus", "metro"): 3,
            ("bus", "bus"): 2,
            ("metro", "lastmile"): 5,
            ("bus", "lastmile"): 4,
            ("lastmile", "metro"): 5,
            ("lastmile", "bus"): 4,
        }
        
        penalty = mode_penalties.get((from_mode, to_mode), 3)
        
        return base_buffer + penalty
    
    def _find_alternatives(self, route_id: str, station: str, 
                          after_time: datetime) -> List[str]:
        """Find alternative services departing after the given time"""
        # Query for services on same route departing later
        alternatives = self.db.query(Service).filter(
            Service.route_id == route_id,
            Service.scheduled_departure > after_time
        ).order_by(Service.scheduled_departure).limit(3).all()
        
        return [s.service_id for s in alternatives]
    
    def batch_predict(self, journey_segments: List[Dict]) -> List[Dict]:
        """
        Predict connection risks for an entire journey
        """
        predictions = []
        
        for i in range(len(journey_segments) - 1):
            arriving = journey_segments[i]
            departing = journey_segments[i + 1]
            
            # Get services
            arr_service = self.db.query(Service).filter(
                Service.service_id == arriving["service_id"]
            ).first()
            dep_service = self.db.query(Service).filter(
                Service.service_id == departing["service_id"]
            ).first()
            
            if arr_service and dep_service:
                arr_status = self.db.query(LiveStatus).filter(
                    LiveStatus.service_id == arriving["service_id"]
                ).first()
                dep_status = self.db.query(LiveStatus).filter(
                    LiveStatus.service_id == departing["service_id"]
                ).first()
                
                prediction = self.predict_miss(
                    arr_service, arr_status,
                    dep_service, dep_status,
                    arriving["to_station"]
                )
                prediction["transfer_point"] = arriving["to_station"]
                predictions.append(prediction)
        
        return predictions
