from fastapi import HTTPException
import logging
from typing import List, Dict, Any
from datetime import datetime, timedelta, date
from models.schemas import MantenimientoCreate, MantenimientoResponse
from config import supabase

logger = logging.getLogger(__name__)


class MantenimientoService:
    
    def convert_dates_to_strings(self, data: dict) -> dict:
        """Convertir todos los campos de fecha/datetime a strings ISO"""
        for key, value in data.items():
            if isinstance(value, datetime):
                data[key] = value.isoformat()
            elif isinstance(value, date):
                data[key] = value.strftime('%Y-%m-%d')
        return data
    
    async def crear_mantenimiento(self, mantenimiento: MantenimientoCreate):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            # Verificar que el equipo existe
            equipo = supabase.table("equipos").select("id, numero_serie").eq("id", mantenimiento.equipo_id).execute()
            if not equipo.data:
                raise HTTPException(status_code=404, detail="Equipo no encontrado")
            
            # Validar tipo de mantenimiento
            tipos_validos = ['preventivo', 'correctivo', 'calibracion', 'limpieza']
            if mantenimiento.tipo not in tipos_validos:
                raise HTTPException(status_code=400, detail=f"Tipo de mantenimiento inválido. Debe ser uno de: {', '.join(tipos_validos)}")
            
            data = mantenimiento.dict()
            data = self.convert_dates_to_strings(data)
            response = supabase.table("mantenimientos").insert(data).execute()
            
            if response.data:
                logger.info(f"Mantenimiento creado: {response.data[0].get('id')} para equipo {mantenimiento.equipo_id}")
                return response.data[0]
            else:
                logger.error(f"Insert mantenimientos returned empty response: {response}")
                raise HTTPException(status_code=400, detail="Error al crear mantenimiento")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error creando mantenimiento: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def listar_mantenimientos(self):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            response = supabase.table("mantenimientos").select("*, equipos(*, proveedores(*))").execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error listando mantenimientos: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def obtener_mantenimiento(self, mantenimiento_id: int):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            response = supabase.table("mantenimientos").select("*, equipos(*, proveedores(*))").eq("id", mantenimiento_id).execute()
            if response.data:
                return response.data[0]
            else:
                raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error obteniendo mantenimiento: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def actualizar_mantenimiento(self, mantenimiento_id: int, mantenimiento: MantenimientoCreate):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            existing = supabase.table("mantenimientos").select("id").eq("id", mantenimiento_id).execute()
            if not existing.data:
                raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
            
            # Verificar que el equipo existe si se está actualizando
            if mantenimiento.equipo_id:
                equipo = supabase.table("equipos").select("id").eq("id", mantenimiento.equipo_id).execute()
                if not equipo.data:
                    raise HTTPException(status_code=404, detail="Equipo no encontrado")
            
            data = mantenimiento.dict()
            data = self.convert_dates_to_strings(data)
            response = supabase.table("mantenimientos").update(data).eq("id", mantenimiento_id).execute()
            
            if response.data:
                logger.info(f"Mantenimiento actualizado: {mantenimiento_id}")
                return response.data[0]
            else:
                raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error actualizando mantenimiento: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def eliminar_mantenimiento(self, mantenimiento_id: int):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            existing = supabase.table("mantenimientos").select("id").eq("id", mantenimiento_id).execute()
            if not existing.data:
                raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
            
            response = supabase.table("mantenimientos").delete().eq("id", mantenimiento_id).execute()
            logger.info(f"Mantenimiento eliminado: {mantenimiento_id}")
            return {"message": "Mantenimiento eliminado correctamente"}
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error eliminando mantenimiento: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def mantenimientos_programados(self):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            hoy = datetime.now().date().isoformat()
            response = supabase.table("mantenimientos").select("*, equipos(*, proveedores(*))").gte("fecha_programada", hoy).execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error obteniendo mantenimientos programados: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def mantenimientos_pendientes(self):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            response = supabase.table("mantenimientos").select("*, equipos(*, proveedores(*))").eq("completado", False).execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error obteniendo mantenimientos pendientes: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def mantenimientos_completados(self):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            response = supabase.table("mantenimientos").select("*, equipos(*, proveedores(*))").eq("completado", True).execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error obteniendo mantenimientos completados: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def completar_mantenimiento(self, mantenimiento_id: int):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            existing = supabase.table("mantenimientos").select("id").eq("id", mantenimiento_id).execute()
            if not existing.data:
                raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
            
            data = {
                "completado": True,
                "fecha_completado": datetime.now().isoformat()
            }
            response = supabase.table("mantenimientos").update(data).eq("id", mantenimiento_id).execute()
            
            if response.data:
                logger.info(f"Mantenimiento completado: {mantenimiento_id}")
                return response.data[0]
            else:
                raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error completando mantenimiento: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def mantenimientos_por_equipo(self, equipo_id: int):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            # Verificar que el equipo existe
            equipo = supabase.table("equipos").select("id").eq("id", equipo_id).execute()
            if not equipo.data:
                raise HTTPException(status_code=404, detail="Equipo no encontrado")
            
            response = supabase.table("mantenimientos").select("*, equipos(*, proveedores(*))").eq("equipo_id", equipo_id).execute()
            return response.data or []
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error obteniendo mantenimientos por equipo: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def mantenimientos_por_tipo(self, tipo: str):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            # Validar tipo
            tipos_validos = ['preventivo', 'correctivo', 'calibracion', 'limpieza']
            if tipo not in tipos_validos:
                raise HTTPException(status_code=400, detail=f"Tipo de mantenimiento inválido. Debe ser uno de: {', '.join(tipos_validos)}")
            
            response = supabase.table("mantenimientos").select("*, equipos(*, proveedores(*))").eq("tipo", tipo).execute()
            return response.data or []
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error obteniendo mantenimientos por tipo: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def estadisticas_mantenimientos(self) -> Dict[str, Any]:
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            # Total de mantenimientos
            total_mantenimientos = supabase.table("mantenimientos").select("id", count="exact").execute()
            
            # Mantenimientos pendientes
            mantenimientos_pendientes = supabase.table("mantenimientos").select("id", count="exact").eq("completado", False).execute()
            
            # Mantenimientos por tipo
            mantenimientos_tipo = supabase.table("mantenimientos").select("tipo").execute()
            
            # Costo total
            costo_total = supabase.table("mantenimientos").select("costo").execute()
            
            # Próximos mantenimientos (próximos 7 días)
            fecha_limite = (datetime.now().date() + timedelta(days=7)).isoformat()
            proximos_mantenimientos = supabase.table("mantenimientos").select("*, equipos(*)").eq("completado", False).lte("fecha_programada", fecha_limite).execute()

            # Procesar estadísticas por tipo
            tipos_count = {}
            if mantenimientos_tipo.data:
                for mantenimiento in mantenimientos_tipo.data:
                    tipo = mantenimiento.get('tipo', 'desconocido')
                    tipos_count[tipo] = tipos_count.get(tipo, 0) + 1

            # Calcular costo total
            total_costo = sum(item.get('costo', 0) for item in (costo_total.data or []) if item.get('costo') is not None)

            total_count = getattr(total_mantenimientos, "count", len(total_mantenimientos.data) if total_mantenimientos.data else 0)
            pendientes_count = getattr(mantenimientos_pendientes, "count", len(mantenimientos_pendientes.data) if mantenimientos_pendientes.data else 0)

            return {
                "total_mantenimientos": total_count,
                "mantenimientos_pendientes": pendientes_count,
                "mantenimientos_por_tipo": [{"tipo": k, "cantidad": v} for k, v in tipos_count.items()],
                "costo_total_mantenimientos": total_costo,
                "proximos_mantenimientos": len(proximos_mantenimientos.data) if proximos_mantenimientos.data else 0,
                "mantenimientos_proximos_detalle": proximos_mantenimientos.data or []
            }
        except Exception as e:
            logger.error(f"Error obteniendo estadísticas de mantenimientos: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def mantenimientos_vencidos(self):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            hoy = datetime.now().date().isoformat()
            response = supabase.table("mantenimientos").select("*, equipos(*, proveedores(*))").lt("fecha_programada", hoy).eq("completado", False).execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error obteniendo mantenimientos vencidos: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    async def reprogramar_mantenimiento(self, mantenimiento_id: int, nueva_fecha: str):
        if not supabase:
            raise HTTPException(status_code=503, detail="Servicio de base de datos no disponible")
        try:
            existing = supabase.table("mantenimientos").select("id").eq("id", mantenimiento_id).execute()
            if not existing.data:
                raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
            
            # Validar formato de fecha
            try:
                datetime.strptime(nueva_fecha, '%Y-%m-%d')
            except ValueError:
                raise HTTPException(status_code=400, detail="Formato de fecha inválido. Use YYYY-MM-DD")
            
            data = {"fecha_programada": nueva_fecha}
            response = supabase.table("mantenimientos").update(data).eq("id", mantenimiento_id).execute()
            
            if response.data:
                logger.info(f"Mantenimiento {mantenimiento_id} reprogramado para: {nueva_fecha}")
                return response.data[0]
            else:
                raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error reprogramando mantenimiento: {e}")
            raise HTTPException(status_code=400, detail=str(e))
