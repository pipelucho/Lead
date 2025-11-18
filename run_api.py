"""
Script para ejecutar la API de Lead Generation.
"""
import uvicorn
from config import config

if __name__ == "__main__":
    # Configuración del servidor
    host = "0.0.0.0"
    port = 8000
    
    print("="*60)
    print("        Lead Generation API Server")
    print("="*60)
    print(f"Environment: {config.ENVIRONMENT}")
    print(f"Server: http://{host}:{port}")
    print(f"Docs: http://{host}:{port}/docs")
    print(f"ReDoc: http://{host}:{port}/redoc")
    print("="*60)
    print("\nPresiona Ctrl+C para detener el servidor\n")
    
    # Ejecutar servidor
    uvicorn.run(
        "api.main:app",
        host=host,
        port=port,
        reload=True,  # Auto-reload en desarrollo
        log_level="info"
    )
