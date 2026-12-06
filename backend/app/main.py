
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone

# ==========================================
# BINA PLATFORM 1.0
# Main Backend Application
# ==========================================

app = FastAPI(
    title="BINA Platform API",
    description="Integrated Facility Management Platform",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# ==========================================
# CORS CONFIGURATION
# Development configuration only
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# ROOT ENDPOINT
# ==========================================

@app.get("/")
def root():
    return {
        "platform": "BINA",
        "name": "Integrated Facility Management Platform",
        "version": "1.0.0",
        "status": "running",
        "languages": ["ar", "en", "fr"]
    }

# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/api/v1/health")
def health_check():
    return {
        "status": "healthy",
        "service": "BINA Backend",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

# ==========================================
# API INFORMATION
# ==========================================

@app.get("/api/v1")
def api_information():
    return {
        "name": "BINA API",
        "version": "1.0.0",
        "modules": [
            "organizations",
            "users",
            "buildings",
            "assets",
            "maintenance",
            "work_orders",
            "inventory",
            "contracts",
            "notifications",
            "reports"
        ]
    }
