"""
Ejemplo de integración del sistema de correos con las rutas de farmacias
Este archivo muestra cómo agregar notificaciones automáticas cuando se registran,
actualizan o eliminan farmacias.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import os
from dotenv import load_dotenv

from .database import get_db
from .models import Farmacia
from .schemas import FarmaciaCreate, FarmaciaUpdate, FarmaciaResponse
from .email_service import email_service

load_dotenv()

router = APIRouter(prefix="/api/farmacias", tags=["Farmacias con Notificaciones"])


# Función auxiliar para enviar notificación
async def send_pharmacy_notification(
    pharmacy_name: str,
    action: str,
    details: str = ""
):
    """
    Envía una notificación por correo sobre una acción en farmacia
    """
    notification_email = os.getenv("MAIL_TO_ADDRESS")
    
    if notification_email:
        try:
            await email_service.send_notification_email(
                to_email=notification_email,
                pharmacy_name=pharmacy_name,
                action=action,
                details=details
            )
        except Exception as e:
            # Log el error pero no fallar la operación principal
            print(f"Error al enviar notificación: {str(e)}")


@router.post("/with-notification", response_model=FarmaciaResponse, status_code=status.HTTP_201_CREATED)
async def create_pharmacy_with_notification(
    farmacia: FarmaciaCreate,
    db: Session = Depends(get_db)
):
    """
    Crea una nueva farmacia y envía una notificación por correo
    
    Esta versión extiende el endpoint normal de creación agregando
    una notificación automática por correo electrónico.
    """
    # Crear la farmacia
    db_farmacia = Farmacia(**farmacia.dict())
    db.add(db_farmacia)
    db.commit()
    db.refresh(db_farmacia)
    
    # Preparar detalles para la notificación
    details = f"""
    📍 Ubicación: {farmacia.direccion}
    📞 Contacto: {farmacia.contacto if farmacia.contacto else 'No especificado'}
    🔢 Código: {farmacia.codigo if farmacia.codigo else 'No especificado'}
    🌍 Coordenadas: {farmacia.latitud}, {farmacia.longitud}
    """
    
    # Enviar notificación (asíncrono, no bloquea la respuesta)
    await send_pharmacy_notification(
        pharmacy_name=farmacia.nombre,
        action="registrada",
        details=details.strip()
    )
    
    return db_farmacia


@router.put("/{farmacia_id}/with-notification", response_model=FarmaciaResponse)
async def update_pharmacy_with_notification(
    farmacia_id: int,
    farmacia: FarmaciaUpdate,
    db: Session = Depends(get_db)
):
    """
    Actualiza una farmacia existente y envía una notificación por correo
    """
    # Buscar la farmacia
    db_farmacia = db.query(Farmacia).filter(Farmacia.id == farmacia_id).first()
    
    if not db_farmacia:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Farmacia con ID {farmacia_id} no encontrada"
        )
    
    # Actualizar campos
    update_data = farmacia.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_farmacia, field, value)
    
    db.commit()
    db.refresh(db_farmacia)
    
    # Preparar detalles de los cambios
    changed_fields = ", ".join(update_data.keys())
    details = f"""
    Campos actualizados: {changed_fields}
    
    📍 Ubicación actual: {db_farmacia.direccion}
    📞 Contacto: {db_farmacia.contacto if db_farmacia.contacto else 'No especificado'}
    """
    
    # Enviar notificación
    await send_pharmacy_notification(
        pharmacy_name=db_farmacia.nombre,
        action="actualizada",
        details=details.strip()
    )
    
    return db_farmacia


@router.delete("/{farmacia_id}/with-notification", status_code=status.HTTP_200_OK)
async def delete_pharmacy_with_notification(
    farmacia_id: int,
    db: Session = Depends(get_db)
):
    """
    Elimina una farmacia y envía una notificación por correo
    """
    # Buscar la farmacia
    db_farmacia = db.query(Farmacia).filter(Farmacia.id == farmacia_id).first()
    
    if not db_farmacia:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Farmacia con ID {farmacia_id} no encontrada"
        )
    
    # Guardar información antes de eliminar
    pharmacy_name = db_farmacia.nombre
    pharmacy_address = db_farmacia.direccion
    
    # Eliminar
    db.delete(db_farmacia)
    db.commit()
    
    # Enviar notificación
    details = f"📍 Ubicación: {pharmacy_address}"
    await send_pharmacy_notification(
        pharmacy_name=pharmacy_name,
        action="eliminada",
        details=details
    )
    
    return {
        "message": f"Farmacia '{pharmacy_name}' eliminada exitosamente",
        "notification_sent": True
    }


# ===== Ejemplo de uso programático =====

async def example_usage():
    """
    Ejemplo de cómo usar el servicio de correo directamente desde código Python
    """
    
    # Ejemplo 1: Enviar correo simple
    result = await email_service.send_simple_email(
        to_email="admin@ejemplo.com",
        subject="Nueva farmacia registrada",
        body="<h1>Farmacia Central</h1><p>Se ha registrado una nueva farmacia.</p>"
    )
    print(result)
    
    # Ejemplo 2: Enviar correo con CC
    result = await email_service.send_email(
        to_recipients=["admin@ejemplo.com"],
        subject="Actualización importante",
        body="<p>Se han actualizado los datos de la farmacia.</p>",
        cc_recipients=["supervisor@ejemplo.com"],
        importance="high"
    )
    print(result)
    
    # Ejemplo 3: Enviar notificación de farmacia
    result = await email_service.send_notification_email(
        to_email="admin@ejemplo.com",
        pharmacy_name="Farmacia del Pueblo",
        action="registrada",
        details="Ubicación: Calle Principal #456"
    )
    print(result)


# ===== Integración con eventos =====

class PharmacyEventNotifier:
    """
    Clase para manejar notificaciones de eventos de farmacias
    Puede ser extendida para incluir más tipos de eventos
    """
    
    @staticmethod
    async def on_pharmacy_created(pharmacy_data: dict):
        """Notificación cuando se crea una farmacia"""
        await send_pharmacy_notification(
            pharmacy_name=pharmacy_data["nombre"],
            action="registrada",
            details=f"Dirección: {pharmacy_data.get('direccion', 'N/A')}"
        )
    
    @staticmethod
    async def on_pharmacy_updated(pharmacy_data: dict, changes: dict):
        """Notificación cuando se actualiza una farmacia"""
        changed_fields = ", ".join(changes.keys())
        await send_pharmacy_notification(
            pharmacy_name=pharmacy_data["nombre"],
            action="actualizada",
            details=f"Campos modificados: {changed_fields}"
        )
    
    @staticmethod
    async def on_pharmacy_deleted(pharmacy_data: dict):
        """Notificación cuando se elimina una farmacia"""
        await send_pharmacy_notification(
            pharmacy_name=pharmacy_data["nombre"],
            action="eliminada",
            details=f"Dirección: {pharmacy_data.get('direccion', 'N/A')}"
        )
    
    @staticmethod
    async def send_daily_report(pharmacies: List[dict]):
        """Envía un reporte diario de farmacias"""
        notification_email = os.getenv("MAIL_TO_ADDRESS")
        
        if not notification_email:
            return
        
        # Construir HTML del reporte
        pharmacy_list = "".join([
            f"<li><strong>{p['nombre']}</strong> - {p['direccion']}</li>"
            for p in pharmacies
        ])
        
        body = f"""
        <html>
        <body style="font-family: Arial, sans-serif;">
            <h2>📊 Reporte Diario de Farmacias</h2>
            <p>Total de farmacias registradas: <strong>{len(pharmacies)}</strong></p>
            <h3>Listado:</h3>
            <ul>
                {pharmacy_list}
            </ul>
            <hr>
            <p style="font-size: 12px; color: #666;">
                Sistema de Gestión de Farmacias - Reporte automático
            </p>
        </body>
        </html>
        """
        
        await email_service.send_simple_email(
            to_email=notification_email,
            subject=f"📊 Reporte Diario - {len(pharmacies)} Farmacias",
            body=body
        )
