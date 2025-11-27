from fastapi import HTTPException
import logging
from typing import List
from models.schemas import ProveedorCreate, ProveedorResponse
from config import supabase

logger = logging.getLogger(__name__)


class ProveedoresService:
    async def crear_proveedor(self, proveedor: ProveedorCreate):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            data = proveedor.dict()
            response = supabase.table("proveedores").insert(data).execute()
            if response.data:
                return response.data[0]
            else:
                logger.error(f"Insert proveedores returned empty response: {response}")
                raise HTTPException(status_code=400, detail="Error al crear proveedor")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error creando proveedor: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def listar_proveedores(self):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            response = supabase.table("proveedores").select("*").execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error listando proveedores: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def obtener_proveedor(self, proveedor_id: int):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            response = supabase.table("proveedores").select("*").eq("id", proveedor_id).execute()
            if response.data:
                return response.data[0]
            else:
                raise HTTPException(status_code=404, detail="Proveedor no encontrado")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error obteniendo proveedor: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def actualizar_proveedor(self, proveedor_id: int, proveedor: ProveedorCreate):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            data = proveedor.dict()
            response = supabase.table("proveedores").update(data).eq("id", proveedor_id).execute()
            if response.data:
                return response.data[0]
            else:
                raise HTTPException(status_code=404, detail="Proveedor no encontrado")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error actualizando proveedor: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def eliminar_proveedor(self, proveedor_id: int):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            response = supabase.table("proveedores").delete().eq("id", proveedor_id).execute()
            return {"message": "Proveedor eliminado correctamente"}
        except Exception as e:
            logger.error(f"Error eliminando proveedor: {e}")
            raise HTTPException(status_code=400, detail=str(e))
