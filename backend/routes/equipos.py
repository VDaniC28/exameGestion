from fastapi import APIRouter, HTTPException
from services.equipos_service import EquiposService
from models.schemas import EquipoCreate, EquipoResponse
from typing import List

router = APIRouter(prefix="/equipos")
service = EquiposService()

# ==========================================
# ✅ PASO 1: RUTAS ESPECÍFICAS PRIMERO
# ==========================================
@router.get("/dashboard/estadisticas")  # ← PRIMERO las más específicas
async def obtener_estadisticas():
    return await service.obtener_estadisticas()

@router.get("/ubicacion/{ubicacion}")  # ← Rutas con prefijos específicos
async def equipos_por_ubicacion(ubicacion: str):
    return await service.equipos_por_ubicacion(ubicacion)

@router.get("/estado/{estado}")
async def equipos_por_estado(estado: str):
    return await service.equipos_por_estado(estado)

@router.get("/tipo/{tipo}")
async def equipos_por_tipo(tipo: str):
    return await service.equipos_por_tipo(tipo)

@router.get("/proveedor/{proveedor_id}")
async def equipos_por_proveedor(proveedor_id: int):
    return await service.equipos_por_proveedor(proveedor_id)

# ==========================================
# ✅ PASO 2: RUTAS BÁSICAS (GET/POST sin parámetros)
# ==========================================
@router.get("/", response_model=List[EquipoResponse])
async def listar_equipos():
    return await service.listar_equipos()

@router.post("/", response_model=EquipoResponse)
async def crear_equipo(equipo: EquipoCreate):
    return await service.crear_equipo(equipo)

# ==========================================
# ✅ PASO 3: RUTAS DINÁMICAS AL FINAL
# ==========================================
@router.get("/{equipo_id}", response_model=EquipoResponse)  # ← AL FINAL
async def obtener_equipo(equipo_id: int):
    return await service.obtener_equipo(equipo_id)

@router.put("/{equipo_id}", response_model=EquipoResponse)
async def actualizar_equipo(equipo_id: int, equipo: EquipoCreate):
    return await service.actualizar_equipo(equipo_id, equipo)

@router.delete("/{equipo_id}")
async def eliminar_equipo(equipo_id: int):
    return await service.eliminar_equipo(equipo_id)
