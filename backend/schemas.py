"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field


class FarmaciaBase(BaseModel):
    """
    Base schema for Farmacia with common fields
    """
    nombre: str = Field(..., min_length=1, max_length=200, description="Pharmacy name")
    direccion: str = Field(..., min_length=1, max_length=500, description="Pharmacy address")
    latitud: float = Field(..., ge=-90, le=90, description="Latitude coordinate")
    longitud: float = Field(..., ge=-180, le=180, description="Longitude coordinate")
    categoria: str | None = Field(None, max_length=100, description="Pharmacy category")
    region: str | None = Field(None, max_length=100, description="Region")
    provincia: str | None = Field(None, max_length=100, description="Province")
    contacto: str | None = Field(None, max_length=50, description="Contact number")
    codigo: str | None = Field(None, max_length=50, description="Pharmacy code")
    ip: str | None = Field(None, max_length=50, description="IP Address")
    isp: str | None = Field(None, max_length=50, description="ISP Provider")
    estado_conexion: int | None = Field(0, description="Connection status (0: offline, 1: online)")
    fecha_ultimo_chequeo: str | None = Field(None, max_length=50, description="Last check timestamp")
    estado: str | None = Field("Abierta", max_length=50, description="Operational status")


class FarmaciaCreate(FarmaciaBase):
    """
    Schema for creating a new pharmacy
    """
    pass


class FarmaciaUpdate(FarmaciaBase):
    """
    Schema for updating an existing pharmacy
    """
    nombre: str = Field(None, min_length=1, max_length=200)
    direccion: str = Field(None, min_length=1, max_length=500)
    latitud: float = Field(None, ge=-90, le=90)
    longitud: float = Field(None, ge=-180, le=180)
    categoria: str | None = Field(None, max_length=100)
    region: str | None = Field(None, max_length=100)
    provincia: str | None = Field(None, max_length=100)
    contacto: str | None = Field(None, max_length=50)
    codigo: str | None = Field(None, max_length=50)
    ip: str | None = Field(None, max_length=50)
    isp: str | None = Field(None, max_length=50)
    estado_conexion: int | None = Field(None)
    fecha_ultimo_chequeo: str | None = Field(None, max_length=50)
    estado: str | None = Field(None, max_length=50)


class FarmaciaResponse(FarmaciaBase):
    """
    Schema for pharmacy response with ID
    """
    id: int

    class Config:
        from_attributes = True
