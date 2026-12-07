from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.dependencies import get_current_user
from app.routers import assets, auth, buildings, inventory, maintenance, organizations, spaces, work_order_materials, work_orders

app = FastAPI(title=settings.app_name, description="Integrated Facility Management Platform API", version=settings.app_version)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list, allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"], allow_headers=["Authorization", "Content-Type"])
API_PREFIX = "/api/v1"
app.include_router(auth.router, prefix=API_PREFIX)
protected = [Depends(get_current_user)]
for router in (organizations.router, buildings.router, spaces.router, assets.router, maintenance.router, work_orders.router, inventory.router, work_order_materials.router):
    app.include_router(router, prefix=API_PREFIX, dependencies=protected)

@app.get("/")
def home(): return {"platform": "BINA", "message": "Welcome to BINA Platform", "version": settings.app_version}

@app.get("/api/v1/health")
def health(): return {"status": "ok", "platform": "BINA", "version": settings.app_version}

@app.get("/api/v1")
def api_info():
    return {"name": "BINA API", "version": settings.app_version, "modules": ["Authentication", "Organizations", "Buildings", "Spaces", "Assets", "Maintenance", "Work Orders", "Inventory", "Work Order Materials"]}
