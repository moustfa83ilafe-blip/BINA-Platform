import asyncio
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import settings
from app.database import AuthorizationError
from app.dependencies import get_current_user
from app.routers import assets, audit_logs, auth, buildings, contracts, dashboard, health, inventory, maintenance, organizations, records, spaces, users, work_order_materials, work_orders, notifications, attachments, reports


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Use the existing API process for email delivery; no extra Render service."""
    worker_task = None
    email_ready = (
        settings.email_provider.lower() == "brevo"
        and bool(settings.brevo_api_key.strip())
        and bool(settings.brevo_sender_email.strip())
    )
    if email_ready:
        from app.email_outbox_runtime import run_email_outbox_worker

        worker_task = asyncio.create_task(run_email_outbox_worker())
    try:
        yield
    finally:
        if worker_task is not None:
            worker_task.cancel()
            try:
                await worker_task
            except asyncio.CancelledError:
                pass


production_mode = settings.environment.lower() == "production"
app = FastAPI(
    title=settings.app_name,
    description="Integrated Facility Management Platform API",
    version=settings.app_version,
    docs_url=None if production_mode else "/docs",
    redoc_url=None if production_mode else "/redoc",
    openapi_url=None if production_mode else "/openapi.json",
    lifespan=lifespan,
)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list, allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"], allow_headers=["Authorization", "Content-Type"])

API_PREFIX = "/api/v1"


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    if request.url.path.startswith(API_PREFIX):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(AuthorizationError)
async def authorization_error_handler(request: Request, exc: AuthorizationError):
    return JSONResponse(status_code=403, content={"detail": str(exc)})

app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(health.router, prefix=API_PREFIX)
protected = [Depends(get_current_user)]
for router in (organizations.router, buildings.router, spaces.router, assets.router, maintenance.router, work_orders.router, inventory.router, work_order_materials.router, users.router, contracts.router, records.router, audit_logs.router, dashboard.router, notifications.router, attachments.router, reports.router):
    app.include_router(router, prefix=API_PREFIX, dependencies=protected)

@app.get("/")
def home(): return {"platform": "BINA", "message": "Welcome to BINA Platform", "version": settings.app_version}

@app.get("/api/v1/health")
def health(): return {"status": "ok", "platform": "BINA", "version": settings.app_version}

@app.get("/api/v1")
def api_info():
    return {"name": "BINA API", "version": settings.app_version, "modules": ["Authentication", "Organizations", "User Management", "Buildings", "Spaces", "Assets", "Maintenance", "Work Orders", "Inventory", "Work Order Materials", "Contracts", "Audit Logs", "Dashboard", "Notifications", "Attachments", "Reports and CSV Export"]}
