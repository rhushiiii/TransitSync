from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Dict
import random

from app.models import Station, Service, LiveStatus, Route, Alert
from app.database import Base, engine

class DataSimulator:
    """Generates simulated city transport data"""
    
    # Simulated city data (based on a fictional transit system)
    STATIONS = [
        # Metro stations (Blue Line)
        {"name": "Central Station", "lat": 28.6139, "lon": 77.2090, "type": "multi", "zone": "A"},
        {"name": "Tech Park", "lat": 28.6280, "lon": 77.2195, "type": "metro", "zone": "A"},
        {"name": "University", "lat": 28.6350, "lon": 77.2250, "type": "metro", "zone": "B"},
        {"name": "Business District", "lat": 28.6420, "lon": 77.2180, "type": "multi", "zone": "B"},
        {"name": "Airport Terminal", "lat": 28.5560, "lon": 77.1000, "type": "metro", "zone": "C"},
        
        # Metro stations (Red Line)
        {"name": "Old City", "lat": 28.6560, "lon": 77.2310, "type": "metro", "zone": "A"},
        {"name": "Market Square", "lat": 28.6450, "lon": 77.2400, "type": "multi", "zone": "A"},
        {"name": "Stadium", "lat": 28.6100, "lon": 77.2370, "type": "metro", "zone": "B"},
        
        # Bus terminals
        {"name": "North Terminal", "lat": 28.6650, "lon": 77.2100, "type": "bus", "zone": "B"},
        {"name": "South Hub", "lat": 28.5900, "lon": 77.2200, "type": "bus", "zone": "C"},
        {"name": "East Junction", "lat": 28.6200, "lon": 77.2600, "type": "bus", "zone": "B"},
        {"name": "West Gate", "lat": 28.6300, "lon": 77.1800, "type": "bus", "zone": "A"},
        
        # Residential areas
        {"name": "Green Valley", "lat": 28.6700, "lon": 77.2350, "type": "lastmile", "zone": "C"},
        {"name": "Lake View", "lat": 28.5800, "lon": 77.2450, "type": "lastmile", "zone": "C"},
        {"name": "Hill Side", "lat": 28.6400, "lon": 77.1650, "type": "lastmile", "zone": "B"},
    ]
    
    ROUTES = [
        {"id": "METRO-BLUE", "name": "Blue Line Metro", "mode": "metro", 
         "stations": ["Airport Terminal", "Central Station", "Tech Park", "University", "Business District"], 
         "color": "#3B82F6"},
        {"id": "METRO-RED", "name": "Red Line Metro", "mode": "metro",
         "stations": ["Central Station", "Stadium", "Market Square", "Old City"],
         "color": "#EF4444"},
        {"id": "BUS-101", "name": "City Circle Bus", "mode": "bus",
         "stations": ["Central Station", "North Terminal", "Old City", "East Junction", "South Hub", "Central Station"],
         "color": "#22C55E"},
        {"id": "BUS-202", "name": "Express Bus", "mode": "bus",
         "stations": ["Business District", "West Gate", "Airport Terminal"],
         "color": "#F59E0B"},
        {"id": "BUS-303", "name": "Cross Town Bus", "mode": "bus",
         "stations": ["North Terminal", "University", "Market Square", "East Junction"],
         "color": "#8B5CF6"},
        {"id": "AUTO-NORTH", "name": "North Auto Stand", "mode": "lastmile",
         "stations": ["North Terminal", "Green Valley"],
         "color": "#EC4899"},
        {"id": "AUTO-SOUTH", "name": "South Auto Stand", "mode": "lastmile",
         "stations": ["South Hub", "Lake View"],
         "color": "#14B8A6"},
        {"id": "AUTO-WEST", "name": "West Auto Stand", "mode": "lastmile",
         "stations": ["West Gate", "Hill Side"],
         "color": "#F97316"},
    ]
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_tables(self):
        """Create all database tables"""
        Base.metadata.create_all(bind=engine)
    
    def seed_database(self):
        """Seed the database with simulated data"""
        self.create_tables()
        self._seed_stations()
        self._seed_routes()
        self._seed_services()
        self._seed_live_status()
        self.db.commit()
    
    def _seed_stations(self):
        """Add all stations"""
        for station_data in self.STATIONS:
            existing = self.db.query(Station).filter(Station.name == station_data["name"]).first()
            if not existing:
                station = Station(
                    name=station_data["name"],
                    latitude=station_data["lat"],
                    longitude=station_data["lon"],
                    station_type=station_data["type"],
                    zone=station_data["zone"]
                )
                self.db.add(station)
    
    def _seed_routes(self):
        """Add all routes"""
        for route_data in self.ROUTES:
            existing = self.db.query(Route).filter(Route.route_id == route_data["id"]).first()
            if not existing:
                route = Route(
                    route_id=route_data["id"],
                    name=route_data["name"],
                    mode=route_data["mode"],
                    stations=route_data["stations"],
                    color=route_data["color"]
                )
                self.db.add(route)
    
    def _seed_services(self):
        """Generate services for all routes"""
        self.db.commit()  # Ensure stations exist
        
        base_time = datetime.now().replace(hour=6, minute=0, second=0, microsecond=0)
        service_count = 0
        
        for route in self.ROUTES:
            # Generate services throughout the day
            frequency = 10 if route["mode"] == "metro" else 15 if route["mode"] == "bus" else 20
            num_services = 48 if route["mode"] == "metro" else 32 if route["mode"] == "bus" else 24
            
            for i in range(num_services):
                departure_time = base_time + timedelta(minutes=i * frequency)
                
                # Create service for each segment in the route
                stations = route["stations"]
                for j in range(len(stations) - 1):
                    from_station = self.db.query(Station).filter(Station.name == stations[j]).first()
                    to_station = self.db.query(Station).filter(Station.name == stations[j + 1]).first()
                    
                    if from_station and to_station:
                        # Calculate travel time based on mode
                        travel_times = {"metro": 5, "bus": 8, "lastmile": 10}
                        travel_time = travel_times.get(route["mode"], 7)
                        
                        service_id = f"{route['id']}-{i:03d}-{j}"
                        
                        existing = self.db.query(Service).filter(Service.service_id == service_id).first()
                        if not existing:
                            segment_departure = departure_time + timedelta(minutes=j * travel_time)
                            service = Service(
                                service_id=service_id,
                                mode=route["mode"],
                                route_id=route["id"],
                                station_from_id=from_station.id,
                                station_to_id=to_station.id,
                                scheduled_departure=segment_departure,
                                scheduled_arrival=segment_departure + timedelta(minutes=travel_time),
                                base_travel_time=travel_time,
                                frequency=frequency
                            )
                            self.db.add(service)
                            service_count += 1
        
        return service_count
    
    def _seed_live_status(self):
        """Generate initial live status for all services"""
        self.db.commit()  # Ensure services exist
        
        services = self.db.query(Service).all()
        
        for service in services:
            existing = self.db.query(LiveStatus).filter(LiveStatus.service_id == service.service_id).first()
            if not existing:
                # Simulate some delays (20% of services delayed)
                is_delayed = random.random() < 0.2
                delay = random.randint(2, 15) if is_delayed else 0
                
                # Random capacity
                capacity = round(random.uniform(0.3, 0.9), 2)
                
                status = LiveStatus(
                    service_id=service.service_id,
                    live_delay_minutes=delay,
                    capacity_utilization=capacity,
                    status="delayed" if delay > 0 else "on_time"
                )
                self.db.add(status)
    
    def generate_random_delay_event(self) -> Dict:
        """Generate a random delay event for testing"""
        services = self.db.query(Service).all()
        if not services:
            return {}
        
        service = random.choice(services)
        delay = random.randint(5, 25)
        
        reasons = [
            "Signal failure",
            "Overcrowding at station",
            "Technical issue",
            "Weather conditions",
            "Track maintenance",
            "Medical emergency",
            "Security check"
        ]
        
        return {
            "service_id": service.service_id,
            "delay_minutes": delay,
            "reason": random.choice(reasons)
        }
    
    def simulate_disruption(self, route_id: str) -> Dict:
        """Simulate a major disruption on a route"""
        route = self.db.query(Route).filter(Route.route_id == route_id).first()
        if not route:
            return {}
        
        # Pick random affected stations
        stations = route.stations
        if len(stations) > 2:
            start_idx = random.randint(0, len(stations) - 3)
            affected = stations[start_idx:start_idx + 2]
        else:
            affected = stations
        
        severities = ["medium", "high", "critical"]
        
        return {
            "route_id": route_id,
            "affected_stations": affected,
            "severity": random.choice(severities),
            "message": f"Service suspended between {affected[0]} and {affected[-1]} due to operational issues."
        }
