"""
Rutas API para el envío de correos electrónicos
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
import logging

from email_service import email_service

# Configurar logging
logger = logging.getLogger(__name__)

# Crear router
router = APIRouter(tags=["Email"])


# ===== Modelos Pydantic =====

class SimpleEmailRequest(BaseModel):
    """Modelo para envío simple de correo"""
    to_email: EmailStr = Field(..., description="Dirección de correo del destinatario")
    subject: str = Field(..., min_length=1, max_length=200, description="Asunto del correo")
    body: str = Field(..., min_length=1, description="Cuerpo del correo (HTML)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "to_email": "destinatario@ejemplo.com",
                "subject": "Prueba de correo",
                "body": "<h1>Hola</h1><p>Este es un correo de prueba.</p>"
            }
        }


class EmailRequest(BaseModel):
    """Modelo completo para envío de correo"""
    to_recipients: List[EmailStr] = Field(..., min_items=1, description="Lista de destinatarios")
    subject: str = Field(..., min_length=1, max_length=200, description="Asunto del correo")
    body: str = Field(..., min_length=1, description="Cuerpo del correo")
    body_type: str = Field(default="HTML", description="Tipo de contenido (HTML o Text)")
    cc_recipients: Optional[List[EmailStr]] = Field(default=None, description="Destinatarios en copia (CC)")
    bcc_recipients: Optional[List[EmailStr]] = Field(default=None, description="Destinatarios en copia oculta (BCC)")
    importance: str = Field(default="normal", description="Importancia (low, normal, high)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "to_recipients": ["destinatario1@ejemplo.com", "destinatario2@ejemplo.com"],
                "subject": "Notificación importante",
                "body": "<h1>Mensaje</h1><p>Contenido del correo.</p>",
                "body_type": "HTML",
                "importance": "high"
            }
        }


class PharmacyNotificationRequest(BaseModel):
    """Modelo para notificaciones de farmacias"""
    to_email: EmailStr = Field(..., description="Dirección de correo del destinatario")
    pharmacy_name: str = Field(..., min_length=1, description="Nombre de la farmacia")
    action: str = Field(..., description="Acción realizada (registrada, actualizada, eliminada)")
    details: Optional[str] = Field(default="", description="Detalles adicionales")
    
    class Config:
        json_schema_extra = {
            "example": {
                "to_email": "admin@ejemplo.com",
                "pharmacy_name": "Farmacia Central",
                "action": "registrada",
                "details": "Ubicación: Calle Principal #123, Santo Domingo"
            }
        }


class EmailResponse(BaseModel):
    """Modelo de respuesta para envío de correo"""
    success: bool
    message: str
    details: Optional[dict] = None


# ===== Rutas =====

@router.post("/send-simple", response_model=EmailResponse, status_code=status.HTTP_200_OK)
async def send_simple_email(request: SimpleEmailRequest):
    """
    Envía un correo simple a un solo destinatario
    
    - **to_email**: Dirección de correo del destinatario
    - **subject**: Asunto del correo
    - **body**: Cuerpo del correo en formato HTML
    """
    try:
        result = await email_service.send_simple_email(
            to_email=request.to_email,
            subject=request.subject,
            body=request.body
        )
        
        if result["success"]:
            return EmailResponse(
                success=True,
                message="Correo enviado exitosamente",
                details=result
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Error al enviar correo")
            )
            
    except Exception as e:
        logger.error(f"Error en send_simple_email: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al enviar correo: {str(e)}"
        )


@router.post("/send", response_model=EmailResponse, status_code=status.HTTP_200_OK)
async def send_email(request: EmailRequest):
    """
    Envía un correo con opciones avanzadas
    
    - **to_recipients**: Lista de destinatarios principales
    - **subject**: Asunto del correo
    - **body**: Cuerpo del correo
    - **body_type**: Tipo de contenido (HTML o Text)
    - **cc_recipients**: Destinatarios en copia (opcional)
    - **bcc_recipients**: Destinatarios en copia oculta (opcional)
    - **importance**: Importancia del correo (low, normal, high)
    """
    try:
        # Validar tipo de cuerpo
        if request.body_type not in ["HTML", "Text"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="body_type debe ser 'HTML' o 'Text'"
            )
        
        # Validar importancia
        if request.importance not in ["low", "normal", "high"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="importance debe ser 'low', 'normal' o 'high'"
            )
        
        result = await email_service.send_email(
            to_recipients=request.to_recipients,
            subject=request.subject,
            body=request.body,
            body_type=request.body_type,
            cc_recipients=request.cc_recipients,
            bcc_recipients=request.bcc_recipients,
            importance=request.importance
        )
        
        if result["success"]:
            return EmailResponse(
                success=True,
                message="Correo enviado exitosamente",
                details=result
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Error al enviar correo")
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error en send_email: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al enviar correo: {str(e)}"
        )


@router.post("/send-pharmacy-notification", response_model=EmailResponse, status_code=status.HTTP_200_OK)
async def send_pharmacy_notification(request: PharmacyNotificationRequest):
    """
    Envía una notificación sobre acciones realizadas en farmacias
    
    - **to_email**: Dirección de correo del destinatario
    - **pharmacy_name**: Nombre de la farmacia
    - **action**: Acción realizada (registrada, actualizada, eliminada)
    - **details**: Detalles adicionales (opcional)
    """
    try:
        result = await email_service.send_notification_email(
            to_email=request.to_email,
            pharmacy_name=request.pharmacy_name,
            action=request.action,
            details=request.details
        )
        
        if result["success"]:
            return EmailResponse(
                success=True,
                message="Notificación enviada exitosamente",
                details=result
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Error al enviar notificación")
            )
            
    except Exception as e:
        logger.error(f"Error en send_pharmacy_notification: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al enviar notificación: {str(e)}"
        )


@router.get("/test", response_model=EmailResponse)
async def test_email_configuration():
    """
    Prueba la configuración de correo enviando un correo de prueba
    al remitente configurado
    """
    try:
        import os
        from dotenv import load_dotenv
        load_dotenv()
        
        test_email = os.getenv("MAIL_SENDER_ADDRESS")
        
        if not test_email:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="MAIL_SENDER_ADDRESS no está configurado en .env"
            )
        
        result = await email_service.send_simple_email(
            to_email=test_email,
            subject="Prueba de Configuración - Sistema de Farmacias",
            body="""
            <html>
            <body style="font-family: Arial, sans-serif; padding: 20px;">
                <h2 style="color: #667eea;">✅ Configuración de Correo Exitosa</h2>
                <p>Este es un correo de prueba del Sistema de Gestión de Farmacias.</p>
                <p>Si recibes este correo, significa que la configuración de SMTP está funcionando correctamente.</p>
                <hr>
                <p style="font-size: 12px; color: #666;">
                    Sistema de Mapa de Farmacias<br>
                    Enviado automáticamente
                </p>
            </body>
            </html>
            """
        )
        
        if result["success"]:
            return EmailResponse(
                success=True,
                message=f"Correo de prueba enviado a {test_email}",
                details=result
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Error al enviar correo de prueba")
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error en test_email_configuration: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al probar configuración: {str(e)}"
        )
