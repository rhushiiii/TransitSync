from fastapi import WebSocket
from typing import List, Dict
import json

class ConnectionManager:
    """Manages WebSocket connections for real-time updates"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
    
    async def send_personal_message(self, message: Dict, websocket: WebSocket):
        await websocket.send_json(message)
    
    async def broadcast(self, message: Dict):
        """Broadcast message to all connected clients"""
        disconnected = []
        
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)
        
        # Clean up disconnected clients
        for conn in disconnected:
            self.disconnect(conn)
    
    async def broadcast_delay_update(self, service_id: str, delay: int, route_id: str):
        """Broadcast a delay update"""
        await self.broadcast({
            "type": "delay_update",
            "service_id": service_id,
            "route_id": route_id,
            "delay_minutes": delay
        })
    
    async def broadcast_alert(self, alert: Dict):
        """Broadcast an alert"""
        await self.broadcast({
            "type": "alert",
            "alert": alert
        })
    
    async def broadcast_reroute(self, affected_route: str, new_path: List[str], reason: str):
        """Broadcast a reroute suggestion"""
        await self.broadcast({
            "type": "reroute",
            "affected_route": affected_route,
            "suggested_path": new_path,
            "reason": reason
        })

# Global instance
manager = ConnectionManager()
