from fastapi import APIRouter, HTTPException
from services.proveedores_service import ProveedoresService
from models.schemas import ProveedorCreate, ProveedorResponse
from typing import List

router = APIRouter(prefix="/proveedores")
service = ProveedoresService()

# ==========================================
# ✅ RUTAS BÁSICAS PRIMERO
# ==========================================
@router.get("/", response_model=List[ProveedorResponse])
async def listar_proveedores():
    return await service.listar_proveedores()

@router.post("/", response_model=ProveedorResponse)
async def crear_proveedor(proveedor: ProveedorCreate):
    return await service.crear_proveedor(proveedor)

# ==========================================
# ✅ RUTAS DINÁMICAS AL FINAL
# ==========================================
@router.get("/{proveedor_id}", response_model=ProveedorResponse)
async def obtener_proveedor(proveedor_id: int):
    return await service.obtener_proveedor(proveedor_id)

@router.put("/{proveedor_id}", response_model=ProveedorResponse)
async def actualizar_proveedor(proveedor_id: int, proveedor: ProveedorCreate):
    return await service.actualizar_proveedor(proveedor_id, proveedor)

@router.delete("/{proveedor_id}")
async def eliminar_proveedor(proveedor_id: int):
    return await service.eliminar_proveedor(proveedor_id)
