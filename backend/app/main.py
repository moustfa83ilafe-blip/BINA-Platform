
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import organizations

app = FastAPI(
    title="BINA Platform API",
    description="Integrated Facility Management Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    organizations.router,
    prefix="/api/v1"
)


@app.get("/")
def home():
    return {
        "platform": "BINA",
        "message": "Welcome to BINA Platform",
        "version": "1.0.0"
    }


@app.get("/api/v1/health")
def health():
    return {
        "status": "healthy",
        "platform": "BINA"
    }


@app.get("/api/v1")
def api_info():
    return {
        "name": "BINA API",
        "version": "1.0.0",
        "modules": [
            "Organizations"
        ]
    }
from app.routers import organizations, buildings, spaces, assests, 
maintenance, work_orders, inventory, work_order_materials
    
app.include_router(
    buildings.router,
    prefix="/api/v1"
)
app.include_router(
    spaces.router,
    prefix="/api/v1"
)
app.include_router(
    assets.router,
    prefix="/api/v1"
)
app.include_router(
    maintenance.router,
    prefix="/api/v1"
)

app.include_router(
    work_orders.router,
    prefix="/api/v1"
)
app.include_router(
    inventory.router,
    prefix="/api/v1"
)
app.include_router(
    work_order_materials.router,
    prefix="/api/v1"
)
