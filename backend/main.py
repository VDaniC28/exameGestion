from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
from datetime import datetime
import logging

# Cargar env
load_dotenv()

# logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Importar config y routers (config debe ejecutarse antes de usar supabase)
from config import supabase

# Importar routers desde la carpeta routes
from routes.proveedores import router as proveedores_router
from routes.equipos import router as equipos_router
from routes.mantenimientos import router as mantenimientos_router

app = FastAPI(
    title="TI Management API", 
    version="1.0.0",
    description="API para la gestión de equipos TI, proveedores y mantenimientos",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especifica los dominios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



# ✅ CORRECTO (con /api/v1)
app.include_router(equipos_router, prefix="/api/v1", tags=["equipos"])
app.include_router(proveedores_router, prefix="/api/v1", tags=["proveedores"])
app.include_router(mantenimientos_router, prefix="/api/v1", tags=["mantenimientos"])



@app.get("/")
async def root():
    return {
        "message": "TI Management API - Universidad Pública",
        "status": "running",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0",
        "endpoints": {
            "documentación": "/docs",
            "proveedores": "/api/v1/proveedores/",
            "equipos": "/api/v1/equipos/",
            "mantenimientos": "/api/v1/mantenimientos/"
        }
    }

@app.get("/health")
async def health_check():
    """Endpoint de salud simplificado - CORREGIDO"""
    try:
        # Prueba básica de conexión a Supabase
        if supabase:
            # Intentar una consulta simple que no dependa de tablas específicas
            try:
                # Consulta simple a una tabla que debería existir
                result = supabase.table("proveedores").select("id").limit(1).execute()
                db_status = "connected" if hasattr(result, 'data') else "unknown"
            except Exception as db_error:
                logger.warning(f"Error en consulta de salud: {db_error}")
                db_status = "error"
            
            return {
                "status": "healthy",
                "timestamp": datetime.now().isoformat(),
                "database": db_status,
                "supabase": "connected",
                "services": {
                    "proveedores": "available",
                    "equipos": "available",
                    "mantenimientos": "available"
                }
            }
        else:
            return {
                "status": "degraded",
                "timestamp": datetime.now().isoformat(),
                "database": "disconnected",
                "supabase": "not_configured",
                "services": {
                    "proveedores": "unavailable",
                    "equipos": "unavailable",
                    "mantenimientos": "unavailable"
                }
            }
    except Exception as e:
        logger.error(f"Error en health check: {e}")
        return {
            "status": "unhealthy",
            "timestamp": datetime.now().isoformat(),
            "database": "error",
            "error": str(e),
            "services": {
                "proveedores": "error",
                "equipos": "error",
                "mantenimientos": "error"
            }
        }

@app.get("/test-supabase")
async def test_supabase():
    """Endpoint de prueba de Supabase - CORREGIDO"""
    try:
        if not supabase:
            return {"error": "Cliente Supabase no configurado"}
        
        # Probar conexión con proveedores
        proveedores_result = supabase.table("proveedores").select("*").limit(5).execute()
        
        # Probar conexión con equipos
        equipos_result = supabase.table("equipos").select("*").limit(5).execute()
        
        # Probar conexión con mantenimientos
        mantenimientos_result = supabase.table("mantenimientos").select("*").limit(5).execute()
        
        return {
            "status": "success",
            "database_connection": "ok",
            "tables": {
                "proveedores": {
                    "count": len(proveedores_result.data) if proveedores_result.data else 0,
                    "sample": proveedores_result.data[:2] if proveedores_result.data else []
                },
                "equipos": {
                    "count": len(equipos_result.data) if equipos_result.data else 0,
                    "sample": equipos_result.data[:2] if equipos_result.data else []
                },
                "mantenimientos": {
                    "count": len(mantenimientos_result.data) if mantenimientos_result.data else 0,
                    "sample": mantenimientos_result.data[:2] if mantenimientos_result.data else []
                }
            }
        }
    except Exception as e:
        logger.error(f"Error en test-supabase: {e}")
        return {
            "error": str(e), 
            "type": type(e).__name__,
            "database_connection": "failed"
        }

@app.get("/api/v1/dashboard/estadisticas")
async def dashboard_estadisticas():
    """Endpoint consolidado para estadísticas del dashboard"""
    try:
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        
        # Obtener estadísticas de equipos
        total_equipos = supabase.table("equipos").select("id", count="exact").execute()
        equipos_estado = supabase.table("equipos").select("estado").execute()
        equipos_tipo = supabase.table("equipos").select("tipo").execute()
        
        # Obtener estadísticas de mantenimientos
        total_mantenimientos = supabase.table("mantenimientos").select("id", count="exact").execute()
        mantenimientos_pendientes = supabase.table("mantenimientos").select("id", count="exact").eq("completado", False).execute()
        costo_total = supabase.table("mantenimientos").select("costo").execute()
        
        # Obtener estadísticas de proveedores
        total_proveedores = supabase.table("proveedores").select("id", count="exact").execute()
        
        # Procesar estadísticas de equipos
        estados_count = {}
        if equipos_estado.data:
            for equipo in equipos_estado.data:
                estado = equipo.get('estado', 'desconocido')
                estados_count[estado] = estados_count.get(estado, 0) + 1
        
        tipos_count = {}
        if equipos_tipo.data:
            for equipo in equipos_tipo.data:
                tipo = equipo.get('tipo', 'desconocido')
                tipos_count[tipo] = tipos_count.get(tipo, 0) + 1
        
        # Calcular costo total de mantenimientos
        total_costo = sum(item.get('costo', 0) for item in (costo_total.data or []) if item.get('costo') is not None)
        
        return {
            "resumen": {
                "total_equipos": getattr(total_equipos, "count", len(total_equipos.data) if total_equipos.data else 0),
                "total_mantenimientos": getattr(total_mantenimientos, "count", len(total_mantenimientos.data) if total_mantenimientos.data else 0),
                "mantenimientos_pendientes": getattr(mantenimientos_pendientes, "count", len(mantenimientos_pendientes.data) if mantenimientos_pendientes.data else 0),
                "total_proveedores": getattr(total_proveedores, "count", len(total_proveedores.data) if total_proveedores.data else 0),
                "costo_total_mantenimientos": total_costo
            },
            "equipos_por_estado": [{"estado": k, "cantidad": v} for k, v in estados_count.items()],
            "equipos_por_tipo": [{"tipo": k, "cantidad": v} for k, v in tipos_count.items()],
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error obteniendo estadísticas del dashboard: {e}")
        return {
            "error": "Error obteniendo estadísticas",
            "timestamp": datetime.now().isoformat()
        }

# Manejo de excepciones global
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Error no manejado: {exc}")
    return {
        "error": "Error interno del servidor",
        "detail": str(exc),
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    host = os.getenv("BACKEND_HOST", "0.0.0.0")
    port = int(os.getenv("BACKEND_PORT", "8000"))
    logger.info(f"Iniciando servidor en {host}:{port}")
    logger.info(f"Documentación disponible en: http://{host}:{port}/docs")
    uvicorn.run(app, host=host, port=port, log_level="info", reload=False)