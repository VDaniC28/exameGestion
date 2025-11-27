from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import Optional, List


# ============================================================
# PROVEEDORES
# ============================================================

class ProveedorBase(BaseModel):
    nombre: str = Field(..., min_length=2)
    contacto: str
    telefono: Optional[str] = None
    email: Optional[str] = None
    direccion: Optional[str] = None


class ProveedorCreate(ProveedorBase):
    pass


class ProveedorResponse(ProveedorBase):
    id: int
    fecha_creacion: datetime

    class Config:
        from_attributes = True


# ============================================================
# EQUIPOS
# ============================================================

class EquipoBase(BaseModel):
    numero_serie: str
    tipo: str
    marca: str
    modelo: str
    fecha_compra: date
    proveedor_id: int
    ubicacion_actual: str
    estado: str = Field(default="operativo")


class EquipoCreate(EquipoBase):
    pass


class EquipoResponse(EquipoBase):
    id: int
    fecha_creacion: datetime
    proveedor: Optional[ProveedorResponse] = None

    class Config:
        from_attributes = True


# ============================================================
# MANTENIMIENTOS
# ============================================================

class MantenimientoBase(BaseModel):
    equipo_id: int
    tipo: str
    fecha_programada: date
    descripcion: str
    costo: Optional[float] = 0.0


class MantenimientoCreate(MantenimientoBase):
    pass


class MantenimientoResponse(MantenimientoBase):
    id: int
    fecha_creacion: datetime
    completado: bool = False
    fecha_completado: Optional[datetime] = None
    equipo: Optional[EquipoResponse] = None

    class Config:
        from_attributes = True


# ============================================================
# DASHBOARD / REPORTES
# ============================================================

class DashboardStats(BaseModel):
    total_equipos: int
    equipos_por_estado: List[dict]
    equipos_por_tipo: List[dict]
    ultimos_equipos: List[EquipoResponse]


class MantenimientoStats(BaseModel):
    total_mantenimientos: int
    mantenimientos_pendientes: int
    mantenimientos_por_tipo: List[dict]
    costo_total_mantenimientos: float
    proximos_mantenimientos: int
