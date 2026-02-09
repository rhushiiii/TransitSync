import networkx as nx
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Dict, List, Any, Optional

class PathFinder:
    """Implements Dijkstra and dynamic rerouting algorithms"""
    
    def __init__(self, graph: nx.DiGraph, db: Session):
        self.graph = graph
        self.db = db
    
    def find_optimal_route(self, origin: str, destination: str, 
                          departure_time: datetime) -> Dict[str, Any]:
        """
        Find optimal multimodal route using Dijkstra's algorithm
        with dynamic edge weights
        """
        if origin not in self.graph.nodes or destination not in self.graph.nodes:
            return {"path": [], "edges": [], "total_weight": float('inf')}
        
        try:
            # Use Dijkstra to find shortest path by weight
            path = nx.dijkstra_path(self.graph, origin, destination, weight='weight')
            path_weight = nx.dijkstra_path_length(self.graph, origin, destination, weight='weight')
            
            # Build edge list with details
            edges = []
            for i in range(len(path) - 1):
                from_station = path[i]
                to_station = path[i + 1]
                edge_data = self.graph[from_station][to_station]
                
                edges.append({
                    "from": from_station,
                    "to": to_station,
                    "service_id": edge_data.get("service_id", ""),
                    "mode": edge_data.get("mode", ""),
                    "route_id": edge_data.get("route_id", ""),
                    "travel_time": edge_data.get("travel_time", 0),
                    "delay": edge_data.get("delay", 0),
                    "weight": edge_data.get("weight", 0)
                })
            
            return {
                "path": path,
                "edges": edges,
                "total_weight": path_weight
            }
            
        except nx.NetworkXNoPath:
            return {"path": [], "edges": [], "total_weight": float('inf')}
    
    def find_alternative_routes(self, origin: str, destination: str,
                                excluded_edges: List[tuple], k: int = 3) -> List[Dict]:
        """
        Find K alternative routes avoiding specified edges
        Used for rerouting when disruptions occur
        """
        # Create a copy of the graph
        G_temp = self.graph.copy()
        
        # Remove excluded edges
        for edge in excluded_edges:
            if G_temp.has_edge(edge[0], edge[1]):
                G_temp.remove_edge(edge[0], edge[1])
        
        alternatives = []
        
        try:
            # Find up to k shortest paths
            paths = list(nx.shortest_simple_paths(G_temp, origin, destination, weight='weight'))
            
            for i, path in enumerate(paths[:k]):
                if len(path) > 1:
                    path_weight = sum(
                        self.graph[path[j]][path[j+1]]['weight'] 
                        for j in range(len(path)-1)
                        if self.graph.has_edge(path[j], path[j+1])
                    )
                    alternatives.append({
                        "path": path,
                        "weight": path_weight,
                        "rank": i + 1
                    })
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            pass
        
        return alternatives
    
    def calculate_transfer_points(self, path: List[str]) -> List[Dict]:
        """
        Identify transfer points where mode changes
        """
        if len(path) < 3:
            return []
        
        transfers = []
        prev_mode = None
        
        for i in range(len(path) - 1):
            from_station = path[i]
            to_station = path[i + 1]
            
            if self.graph.has_edge(from_station, to_station):
                current_mode = self.graph[from_station][to_station].get("mode")
                
                if prev_mode and current_mode != prev_mode:
                    transfers.append({
                        "station": from_station,
                        "from_mode": prev_mode,
                        "to_mode": current_mode,
                        "segment_index": i
                    })
                
                prev_mode = current_mode
        
        return transfers
    
    def estimate_total_time(self, edges: List[Dict], transfer_time: int = 3) -> int:
        """
        Estimate total journey time including transfers
        """
        if not edges:
            return 0
        
        travel_time = sum(e.get("travel_time", 0) + e.get("delay", 0) for e in edges)
        
        # Add transfer time for mode changes
        num_transfers = 0
        prev_mode = None
        for edge in edges:
            if prev_mode and edge.get("mode") != prev_mode:
                num_transfers += 1
            prev_mode = edge.get("mode")
        
        return travel_time + (num_transfers * transfer_time)
