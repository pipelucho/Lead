"""
Aplicación principal de la API FastAPI.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import leads_routes
from config import config

# Crear la aplicación FastAPI
app = FastAPI(
    title="Lead Generation API",
    description="API para gestión de leads (personas y empresas)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar dominios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar rutas
app.include_router(leads_routes.router, prefix="/api/v1", tags=["leads"])


@app.get("/")
async def root():
    """Endpoint raíz."""
    return {
        "message": "Lead Generation API",
        "version": "1.0.0",
        "environment": config.ENVIRONMENT,
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Endpoint de health check."""
    from services import db_service
    
    db_status = "ok" if db_service.test_connection() else "error"
    
    return {
        "status": "ok",
        "database": db_status,
        "environment": config.ENVIRONMENT
    }
