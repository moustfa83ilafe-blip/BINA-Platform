
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import (
    organizations,
    buildings,
    spaces,
    assets,
    maintenance,
    work_orders,
    inventory,
    work_order_materials,
)


app = FastAPI(
    title="BINA Platform API",
    description="Integrated Facility Management Platform",
    version="1.0.0",
)


# CORS configuration
# Development configuration only.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# API Routers
API_PREFIX = "/api/v1"

app.include_router(
    organizations.router,
    prefix=API_PREFIX,
)

app.include_router(
    buildings.router,
    prefix=API_PREFIX,
)

app.include_router(
    spaces.router,
    prefix=API_PREFIX,
)

app.include_router(
    assets.router,
    prefix=API_PREFIX,
)

app.include_router(
    maintenance.router,
    prefix=API_PREFIX,
)

app.include_router(
    work_orders.router,
    prefix=API_PREFIX,
)

app.include_router(
    inventory.router,
    prefix=API_PREFIX,
)

app.include_router(
    work_order_materials.router,
    prefix=API_PREFIX,
)


# Home endpoint
@app.get("/")
def home():
    return {
        "platform": "BINA",
        "message": "Welcome to BINA Platform",
        "version": "1.0.0",
    }


# Application health endpoint
@app.get("/api/v1/health")
def health():
    return {
        "status": "healthy",
        "platform": "BINA",
    }


# API information
@app.get("/api/v1")
def api_info():
    return {
        "name": "BINA API",
        "version": "1.0.0",
        "modules": [
            "Organizations",
            "Buildings",
            "Spaces",
            "Assets",
            "Maintenance",
            "Work Orders",
            "Inventory",
            "Work Order Materials",
        ],
    }
