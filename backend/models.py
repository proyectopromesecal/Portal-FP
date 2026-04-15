"""
Database models for the pharmacy application
"""
from sqlalchemy import Column, Integer, String, Float
from database import Base


class Farmacia(Base):
    """
    Farmacia model representing a pharmacy location
    """
    __tablename__ = "farmacias"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nombre = Column(String(200), nullable=False)
    direccion = Column(String(500), nullable=False)
    latitud = Column(Float, nullable=False)
    longitud = Column(Float, nullable=False)
    categoria = Column(String(100), nullable=True)
    region = Column(String(100), nullable=True)
    provincia = Column(String(100), nullable=True)
    contacto = Column(String(50), nullable=True)
    codigo = Column(String(50), nullable=True)
    ip = Column(String(50), nullable=True)
    isp = Column(String(50), nullable=True)
    estado_conexion = Column(Integer, default=0)
    fecha_ultimo_chequeo = Column(String(50), nullable=True)
    estado = Column(String(50), default="Abierta")

    def to_dict(self):
        """
        Convert model to dictionary for JSON serialization
        """
        return {
            "id": self.id,
            "nombre": self.nombre,
            "direccion": self.direccion,
            "latitud": self.latitud,
            "longitud": self.longitud,
            "categoria": self.categoria,
            "region": self.region,
            "provincia": self.provincia,
            "contacto": self.contacto,
            "codigo": self.codigo,
            "ip": self.ip,
            "isp": self.isp,
            "estado_conexion": self.estado_conexion,
            "fecha_ultimo_chequeo": self.fecha_ultimo_chequeo,
        }
