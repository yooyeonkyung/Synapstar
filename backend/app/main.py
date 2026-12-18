from fastapi import FastAPI

from app.api import graph, health

app = FastAPI(title="Synapstar API")
app.include_router(health.router, prefix="/api")
app.include_router(graph.router, prefix="/api")
