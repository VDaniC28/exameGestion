from fastapi import HTTPException
import logging
from typing import List, Dict, Any
from models.schemas import EquipoCreate, EquipoResponse
from config import supabase
from datetime import datetime, date

logger = logging.getLogger(__name__)


class EquiposService:
    
    def convert_dates_to_strings(self, data: dict) -> dict:
        """Convertir todos los campos de fecha a strings ISO"""
        for key, value in data.items():
            if isinstance(value, datetime):
                data[key] = value.isoformat()
            elif isinstance(value, date):
                data[key] = value.strftime('%Y-%m-%d')
        return data
    
    async def crear_equipo(self, equipo: EquipoCreate):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            # Verificar si el número de serie ya existe
            existing = supabase.table("equipos").select("id").eq("numero_serie", equipo.numero_serie).execute()
            if existing.data:
                raise HTTPException(status_code=400, detail="El número de serie ya existe")
            
            # Verificar que el proveedor existe
            if equipo.proveedor_id:
                proveedor = supabase.table("proveedores").select("id").eq("id", equipo.proveedor_id).execute()
                if not proveedor.data:
                    raise HTTPException(status_code=404, detail="Proveedor no encontrado")
            
            data = equipo.dict()
            data = self.convert_dates_to_strings(data)
            response = supabase.table("equipos").insert(data).execute()
            
            if response.data:
                logger.info(f"Equipo creado: {response.data[0].get('id')}")
                return response.data[0]
            else:
                logger.error(f"Insert equipos returned empty response: {response}")
                raise HTTPException(status_code=400, detail="Error al crear equipo")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error creando equipo: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def listar_equipos(self):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            response = supabase.table("equipos").select("*, proveedores(*)").execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error listando equipos: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def obtener_equipo(self, equipo_id: int):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            response = supabase.table("equipos").select("*, proveedores(*)").eq("id", equipo_id).execute()
            if response.data:
                return response.data[0]
            else:
                raise HTTPException(status_code=404, detail="Equipo no encontrado")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error obteniendo equipo: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def actualizar_equipo(self, equipo_id: int, equipo: EquipoCreate):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            existing = supabase.table("equipos").select("id").eq("id", equipo_id).execute()
            if not existing.data:
                raise HTTPException(status_code=404, detail="Equipo no encontrado")
            
            # Verificar que el proveedor existe si se está actualizando
            if equipo.proveedor_id:
                proveedor = supabase.table("proveedores").select("id").eq("id", equipo.proveedor_id).execute()
                if not proveedor.data:
                    raise HTTPException(status_code=404, detail="Proveedor no encontrado")
            
            data = equipo.dict()
            data = self.convert_dates_to_strings(data)
            response = supabase.table("equipos").update(data).eq("id", equipo_id).execute()
            
            if response.data:
                logger.info(f"Equipo actualizado: {equipo_id}")
                return response.data[0]
            else:
                raise HTTPException(status_code=404, detail="Equipo no encontrado")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error actualizando equipo: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def eliminar_equipo(self, equipo_id: int):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            existing = supabase.table("equipos").select("id").eq("id", equipo_id).execute()
            if not existing.data:
                raise HTTPException(status_code=404, detail="Equipo no encontrado")
            
            response = supabase.table("equipos").delete().eq("id", equipo_id).execute()
            logger.info(f"Equipo eliminado: {equipo_id}")
            return {"message": "Equipo eliminado correctamente"}
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error eliminando equipo: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def equipos_por_ubicacion(self, ubicacion: str):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            response = supabase.table("equipos").select("*, proveedores(*)").eq("ubicacion_actual", ubicacion).execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error obteniendo equipos por ubicación: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def equipos_por_estado(self, estado: str):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            response = supabase.table("equipos").select("*, proveedores(*)").eq("estado", estado).execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error obteniendo equipos por estado: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def equipos_por_tipo(self, tipo: str):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            response = supabase.table("equipos").select("*, proveedores(*)").eq("tipo", tipo).execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error obteniendo equipos por tipo: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def equipos_por_proveedor(self, proveedor_id: int):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            # Verificar que el proveedor existe
            proveedor = supabase.table("proveedores").select("id").eq("id", proveedor_id).execute()
            if not proveedor.data:
                raise HTTPException(status_code=404, detail="Proveedor no encontrado")
            
            response = supabase.table("equipos").select("*, proveedores(*)").eq("proveedor_id", proveedor_id).execute()
            return response.data or []
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error obteniendo equipos por proveedor: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def obtener_estadisticas(self) -> Dict[str, Any]:
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            # Total de equipos
            total_equipos = supabase.table("equipos").select("id", count="exact").execute()
            
            # Equipos por estado
            equipos_estado = supabase.table("equipos").select("estado").execute()
            
            # Equipos por tipo
            equipos_tipo = supabase.table("equipos").select("tipo").execute()
            
            # Últimos equipos agregados
            ultimos_equipos = supabase.table("equipos").select("*, proveedores(*)").order("fecha_creacion", desc=True).limit(5).execute()

            # Procesar estadísticas por estado
            estados_count = {}
            if equipos_estado.data:
                for equipo in equipos_estado.data:
                    estado = equipo.get('estado', 'desconocido')
                    estados_count[estado] = estados_count.get(estado, 0) + 1

            # Procesar estadísticas por tipo
            tipos_count = {}
            if equipos_tipo.data:
                for equipo in equipos_tipo.data:
                    tipo = equipo.get('tipo', 'desconocido')
                    tipos_count[tipo] = tipos_count.get(tipo, 0) + 1

            total_count = getattr(total_equipos, "count", len(total_equipos.data) if total_equipos.data else 0)

            return {
                "total_equipos": total_count,
                "equipos_por_estado": [{"estado": k, "cantidad": v} for k, v in estados_count.items()],
                "equipos_por_tipo": [{"tipo": k, "cantidad": v} for k, v in tipos_count.items()],
                "ultimos_equipos": ultimos_equipos.data or []
            }
        except Exception as e:
            logger.error(f"Error obteniendo estadísticas: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def buscar_equipos(self, query: str):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            response = supabase.table("equipos").select("*, proveedores(*)").or_(
                f"numero_serie.ilike.%{query}%,marca.ilike.%{query}%,modelo.ilike.%{query}%,tipo.ilike.%{query}%"
            ).execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error buscando equipos: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def cambiar_estado_equipo(self, equipo_id: int, nuevo_estado: str):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            # Validar estado
            estados_validos = ['operativo', 'mantenimiento', 'baja', 'reparacion', 'almacen']
            if nuevo_estado not in estados_validos:
                raise HTTPException(status_code=400, detail=f"Estado inválido. Debe ser uno de: {', '.join(estados_validos)}")
            
            existing = supabase.table("equipos").select("id").eq("id", equipo_id).execute()
            if not existing.data:
                raise HTTPException(status_code=404, detail="Equipo no encontrado")
            
            data = {"estado": nuevo_estado}
            response = supabase.table("equipos").update(data).eq("id", equipo_id).execute()
            
            if response.data:
                logger.info(f"Estado del equipo {equipo_id} cambiado a: {nuevo_estado}")
                return response.data[0]
            else:
                raise HTTPException(status_code=404, detail="Equipo no encontrado")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error cambiando estado del equipo: {e}")
            raise HTTPException(status_code=400, detail=str(e))
