from app.routers.ingest import router as ingest_router
from app.routers.routing import router as routing_router
from app.routers.prediction import router as prediction_router
from app.routers.network import router as network_router
from app.routers.alerts import router as alerts_router

__all__ = ["ingest_router", "routing_router", "prediction_router", "network_router", "alerts_router"]
