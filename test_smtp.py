
import asyncio
import os
from dotenv import load_dotenv
from backend.email_service import email_service

load_dotenv()

async def test_smtp():
    destinatario = os.getenv("MAIL_TO_ADDRESS") or os.getenv("MAIL_SENDER_ADDRESS")
    
    print("--- INICIANDO PRUEBA SMTP ---")
    print(f"Servidor: {os.getenv('SMTP_SERVER')}")
    print(f"Usuario: {os.getenv('SMTP_USER')}")
    print(f"Enviando a: {destinatario}")
    print("----------------------------")
    
    result = await email_service.send_simple_email(
        to_email=destinatario,
        subject="Prueba de Correo SMTP - Sistema Farmacias",
        body="<h1>¡Funciona!</h1><p>Este correo ha sido enviado usando el nuevo método SMTP.</p>"
    )
    
    if result["success"]:
        print("\n✅ ¡ÉXITO! El correo ha sido enviado correctamente.")
    else:
        print("\n❌ FALLÓ EL ENVÍO.")
        print(f"Error: {result.get('error')}")
        print("\n💡 Sugerencia: Si usas Office 365 y tienes MFA," 
              "debes crear una 'Contraseña de aplicación' en tu cuenta de Microsoft.")

if __name__ == "__main__":
    asyncio.run(test_smtp())
