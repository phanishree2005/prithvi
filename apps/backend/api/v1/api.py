from fastapi import APIRouter
from .endpoints import auth, forecasts, simulation, copilot, geospatial

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(forecasts.router, prefix="/forecasts", tags=["forecasts"])
api_router.include_router(simulation.router, prefix="/simulation", tags=["simulation"])
api_router.include_router(copilot.router, prefix="/copilot", tags=["copilot"])
api_router.include_router(geospatial.router, prefix="/geospatial", tags=["geospatial"])

try:
    from .endpoints.graphql_api import graphql_app
    api_router.include_router(graphql_app, prefix="/graphql", tags=["graphql"])
except ImportError:
    pass
