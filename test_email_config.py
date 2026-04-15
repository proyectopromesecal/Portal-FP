
import asyncio
import os
import logging
from dotenv import load_dotenv
from backend.email_service import email_service

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_configuration():
    load_dotenv()
    
    # Verificar variables
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("MAIL_SENDER_ADDRESS")
    target = os.getenv("MAIL_TO_ADDRESS") or sender
    
    print("\n" + "="*60)
    print("PRUEBA DE CONFIGURACIÓN DE CORREO ELECTRÓNICO (SMTP)")
    print("="*60 + "\n")
    
    print(f"📋 Usuario SMTP: {smtp_user}")
    print(f"📧 Remitente: {sender}")
    print(f"🎯 Destinatario: {target}")
    print("-" * 30)

    if not smtp_pass or smtp_pass == "TU_CONTRASEÑA_AQUÍ":
        print("\n❌ ERROR: No has configurado la contraseña en el archivo .env")
        return

    print("\n⏳ Enviando correo de prueba...")
    
    result = await email_service.send_simple_email(
        to_email=target,
        subject="Prueba de Configuración SMTP - Sistema de Farmacias",
        body="""
        <html>
        <body style="font-family: Arial, sans-serif; padding: 20px; line-height: 1.6;">
            <h2 style="color: #137286;">✅ ¡Conexión SMTP Exitosa!</h2>
            <p>Este correo confirma que el <b>Sistema de Gestión de Farmacias</b> está configurado correctamente para enviar correos usando SMTP.</p>
            <div style="background: #e0f2f1; padding: 15px; border-radius: 8px; border-left: 5px solid #137286;">
                <b>Detalles de la prueba:</b><br>
                • Método: SMTP con STARTTLS<br>
                • Usuario: {user}<br>
                • Estado: Funcionando
            </div>
        </body>
        </html>
        """.format(user=smtp_user)
    )

    if result["success"]:
        print("\n✅ ¡CORREO ENVIADO EXITOSAMENTE!")
        print(f"Por favor, revisa la bandeja de entrada de: {target}")
    else:
        print("\n❌ FALLÓ EL ENVÍO")
        print(f"Error: {result.get('message')}")
        print(f"Detalle Técnico: {result.get('error')}")

if __name__ == "__main__":
    asyncio.run(test_configuration())
