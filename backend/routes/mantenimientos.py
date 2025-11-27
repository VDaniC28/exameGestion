from fastapi import APIRouter, HTTPException
from services.mantenimiento_service import MantenimientoService
from models.schemas import MantenimientoCreate, MantenimientoResponse
from typing import List

router = APIRouter(prefix="/mantenimientos")
service = MantenimientoService()

# ==========================================
# ✅ PASO 1: RUTAS ESPECÍFICAS PRIMERO
# ==========================================
@router.get("/dashboard/mantenimientos")  # ← PRIMERO
async def estadisticas_mantenimientos():
    return await service.estadisticas_mantenimientos()

@router.get("/programados/")  # ← Rutas con nombres específicos
async def mantenimientos_programados():
    return await service.mantenimientos_programados()

@router.get("/pendientes/")
async def mantenimientos_pendientes():
    return await service.mantenimientos_pendientes()

@router.get("/completados/")
async def mantenimientos_completados():
    return await service.mantenimientos_completados()

@router.get("/equipo/{equipo_id}")  # ← Rutas con prefijos específicos
async def mantenimientos_por_equipo(equipo_id: int):
    return await service.mantenimientos_por_equipo(equipo_id)

@router.get("/tipo/{tipo}")
async def mantenimientos_por_tipo(tipo: str):
    return await service.mantenimientos_por_tipo(tipo)

# ==========================================
# ✅ PASO 2: RUTAS BÁSICAS
# ==========================================
@router.get("/", response_model=List[MantenimientoResponse])
async def listar_mantenimientos():
    return await service.listar_mantenimientos()

@router.post("/", response_model=MantenimientoResponse)
async def crear_mantenimiento(mantenimiento: MantenimientoCreate):
    return await service.crear_mantenimiento(mantenimiento)

# ==========================================
# ✅ PASO 3: RUTAS DINÁMICAS AL FINAL
# ==========================================
@router.get("/{mantenimiento_id}", response_model=MantenimientoResponse)  # ← AL FINAL
async def obtener_mantenimiento(mantenimiento_id: int):
    return await service.obtener_mantenimiento(mantenimiento_id)

@router.put("/{mantenimiento_id}/completar")  # ← Específica antes de genérica
async def completar_mantenimiento(mantenimiento_id: int):
    return await service.completar_mantenimiento(mantenimiento_id)

@router.put("/{mantenimiento_id}", response_model=MantenimientoResponse)
async def actualizar_mantenimiento(mantenimiento_id: int, mantenimiento: MantenimientoCreate):
    return await service.actualizar_mantenimiento(mantenimiento_id, mantenimiento)

@router.delete("/{mantenimiento_id}")
async def eliminar_mantenimiento(mantenimiento_id: int):
    return await service.eliminar_mantenimiento(mantenimiento_id)
