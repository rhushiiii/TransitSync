import networkx as nx
from sqlalchemy.orm import Session
from typing import Dict, Any
from app.models import Station, Service, LiveStatus
from app.config import settings

class GraphBuilder:
    """Builds and maintains the transport network graph"""
    
    _graph = None  # Singleton graph instance
    
    def __init__(self, db: Session):
        self.db = db
    
    def build_graph(self) -> nx.DiGraph:
        """Build weighted directed graph from database"""
        if GraphBuilder._graph is not None:
            return GraphBuilder._graph
        
        return self.rebuild_graph()
    
    def rebuild_graph(self) -> nx.DiGraph:
        """Force rebuild of the graph"""
        G = nx.DiGraph()
        
        # Add all stations as nodes
        stations = self.db.query(Station).all()
        for station in stations:
            G.add_node(station.name, 
                      id=station.id,
                      latitude=station.latitude,
                      longitude=station.longitude,
                      type=station.station_type)
        
        # Add all services as edges with weights
        services = self.db.query(Service).all()
        
        for service in services:
            # Get live status for dynamic weight
            live_status = self.db.query(LiveStatus).filter(
                LiveStatus.service_id == service.service_id
            ).first()
            
            delay = live_status.live_delay_minutes if live_status else 0
            capacity = live_status.capacity_utilization if live_status else 0.5
            status = live_status.status if live_status else "on_time"
            
            # Skip cancelled services
            if status == "cancelled":
                continue
            
            # Calculate dynamic weight
            weight = self._calculate_edge_weight(
                base_time=service.base_travel_time,
                delay=delay,
                capacity=capacity
            )
            
            from_station = service.station_from.name
            to_station = service.station_to.name
            
            # Add edge (or update if exists with lower weight)
            if G.has_edge(from_station, to_station):
                existing_weight = G[from_station][to_station]["weight"]
                if weight < existing_weight:
                    G[from_station][to_station].update({
                        "weight": weight,
                        "service_id": service.service_id,
                        "mode": service.mode,
                        "route_id": service.route_id,
                        "travel_time": service.base_travel_time,
                        "delay": delay,
                        "capacity": capacity
                    })
            else:
                G.add_edge(from_station, to_station,
                          weight=weight,
                          service_id=service.service_id,
                          mode=service.mode,
                          route_id=service.route_id,
                          travel_time=service.base_travel_time,
                          delay=delay,
                          capacity=capacity)
        
        GraphBuilder._graph = G
        return G
    
    def _calculate_edge_weight(self, base_time: int, delay: int, capacity: float) -> float:
        """
        Calculate edge weight using:
        - Base travel time
        - Current delay (with penalty)
        - Crowd penalty based on capacity utilization
        """
        delay_penalty = delay * settings.DELAY_PENALTY_WEIGHT
        crowd_penalty = (capacity ** 2) * base_time * settings.CROWD_PENALTY_WEIGHT
        
        return base_time + delay + delay_penalty + crowd_penalty
    
    def update_edge_weight(self, from_station: str, to_station: str, 
                          delay: int, capacity: float):
        """Update a specific edge weight after delay/capacity change"""
        if GraphBuilder._graph is None:
            return
        
        G = GraphBuilder._graph
        if G.has_edge(from_station, to_station):
            base_time = G[from_station][to_station]["travel_time"]
            new_weight = self._calculate_edge_weight(base_time, delay, capacity)
            G[from_station][to_station]["weight"] = new_weight
            G[from_station][to_station]["delay"] = delay
            G[from_station][to_station]["capacity"] = capacity
    
    @classmethod
    def invalidate_cache(cls):
        """Invalidate the graph cache"""
        cls._graph = None
