"""
Servicio de envío de correos electrónicos usando SMTP (Compatible con Office 365, Gmail, etc.)
"""

import os
import logging
import smtplib
from email.message import EmailMessage
from email.utils import formataddr
from typing import List, Optional, Dict, Any
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Configuración de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailService:
    """
    Servicio para enviar correos electrónicos usando SMTP estándar.
    Mucho más sencillo de configurar que OAuth2.
    """
    
    def __init__(self):
        """Inicializa el servicio con las credenciales SMTP"""
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.office365.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER")
        self.smtp_password = os.getenv("SMTP_PASSWORD")
        self.sender_address = os.getenv("MAIL_SENDER_ADDRESS")
        
        # Validar configuración
        if not all([self.smtp_user, self.smtp_password, self.sender_address]):
            logger.warning("Configuración SMTP incompleta en .env")
            
        logger.info(f"EmailService SMTP inicializado ({self.smtp_server})")

    async def send_email(
        self,
        to_recipients: List[str],
        subject: str,
        body: str,
        body_type: str = "HTML",
        cc_recipients: Optional[List[str]] = None,
        bcc_recipients: Optional[List[str]] = None,
        importance: str = "normal"
    ) -> Dict[str, Any]:
        """
        Envía un correo electrónico usando smtplib (asíncrono simulado para mantener interfaz)
        """
        try:
            # Crear el mensaje
            msg = EmailMessage()
            msg['Subject'] = subject
            msg['From'] = formataddr(("Sistema Gestión Farmacias", self.sender_address))
            msg['To'] = ", ".join(to_recipients)
            
            if cc_recipients:
                msg['Cc'] = ", ".join(cc_recipients)
            if bcc_recipients:
                msg['Bcc'] = ", ".join(bcc_recipients)
            
            if importance == "high":
                msg['Importance'] = 'high'
                msg['X-Priority'] = '1'

            # Configurar el cuerpo
            if body_type.upper() == "HTML":
                msg.set_content("Tu cliente de correo no soporta HTML.")
                msg.add_alternative(body, subtype='html')
            else:
                msg.set_content(body)

            # Enviar usando SMTP
            # Nota: Office 365 requiere STARTTLS
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Correo enviado exitosamente a {to_recipients}")
            return {
                "success": True, 
                "message": "Correo enviado con éxito",
                "recipients": to_recipients
            }

        except Exception as e:
            logger.error(f"Error enviando correo por SMTP: {str(e)}")
            return {
                "success": False,
                "message": f"Fallo en envío SMTP: {str(e)}",
                "error": str(e)
            }

    async def send_simple_email(self, to_email: str, subject: str, body: str) -> Dict[str, Any]:
        return await self.send_email([to_email], subject, body)

    async def send_notification_email(self, to_email: str, pharmacy_name: str, action: str, details: str = "") -> Dict[str, Any]:
        # Mantengo la misma lógica de plantilla estética que teníamos
        subject = f"Notificación: Farmacia {action}"
        body = f"""
        <html>
        <body style="font-family: Arial, sans-serif;">
            <div style="background: #137286; color: white; padding: 20px; border-radius: 10px 10px 0 0;">
                <h1>🏥 Gestión de Farmacias</h1>
            </div>
            <div style="padding: 20px; border: 1px solid #ddd; border-top: none;">
                <h2>Aviso de Farmacia {action}</h2>
                <p>Se ha realizado una acción en la farmacia:</p>
                <div style="background: #f4f4f4; padding: 15px; border-left: 5px solid #137286;">
                    <strong>📍 {pharmacy_name}</strong>
                    <p>{details}</p>
                </div>
            </div>
        </body>
        </html>
        """
        return await self.send_email([to_email], subject, body)

# Instancia global para compatibilidad
email_service = EmailService()
AzureEmailService = EmailService # Alias para evitar romper importaciones existentes
