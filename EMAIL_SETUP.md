# 📧 Configuración de Envío de Correos Electrónicos (SMTP)

## Descripción General

Este sistema ha sido actualizado para usar **SMTP estándar** para el envío de correos electrónicos. Es compatible con Office 365, Gmail y la mayoría de proveedores corporativos.

## 🔧 Configuración en `.env`

Debes configurar las siguientes variables en tu archivo `.env`:

```env
# Servidor de salida (ej: smtp.office365.com)
SMTP_SERVER=smtp.office365.com

# Puerto (ej: 587 para TLS)
SMTP_PORT=587

# Tu correo electrónico completo
SMTP_USER=tu.correo@empresa.com

# Tu contraseña real o contraseña de aplicación
SMTP_PASSWORD=tu_password_aqui

# Dirección que aparecerá como remitente
MAIL_SENDER_ADDRESS=tu.correo@empresa.com
```

### 🔐 Seguridad en Office 365 (MFA)
Si tu cuenta tiene habilitada la verificación en dos pasos, **la contraseña normal no funcionará**. Debes generar una **Contraseña de Aplicación**:
1. Inicia sesión en tu cuenta de Microsoft.
2. Ve a **Seguridad** → **Opciones de seguridad avanzada**.
3. Busca **Contraseñas de aplicación** y haz clic en "Crear una nueva contraseña de aplicación".
4. Copia esa contraseña (de 16 caracteres) y ponla en `SMTP_PASSWORD`.

---

## 📚 API Endpoints

### 1. Prueba de Configuración
**Endpoint:** `GET /api/email/test`  
Envía un correo automático a tu propia dirección para verificar la conexión.

### 2. Envío Simple
**Endpoint:** `POST /api/email/send-simple`  
Cuerpo JSON:
```json
{
  "to_email": "destinatario@ejemplo.com",
  "subject": "Asunto del mensaje",
  "body": "<h1>Hola</h1><p>Contenido HTML aquí.</p>"
}
```

### 3. Notificación de Farmacia
**Endpoint:** `POST /api/email/send-pharmacy-notification`  
Envía un correo con diseño predefinido para acciones de farmacia.
```json
{
  "to_email": "admin@ejemplo.com",
  "pharmacy_name": "Farmacia Central",
  "action": "registrada",
  "details": "Ubicación: Calle Principal #123"
}
```

---

## 🔍 Solución de Problemas

### Error: "Authentication unsuccessful"
- Verifica que el usuario y la contraseña sean correctos.
- Si usas MFA, asegúrate de estar usando una **Contraseña de Aplicación**.
- Verifica que el servidor SMTP y el puerto sean los correctos.

### Error: "Connection timed out"
- Verifica tu conexión a internet.
- Asegúrate de que el puerto (587) no esté bloqueado por un firewall.

---

## 🧪 Pruebas Locales
Puedes usar el script incluido para probar sin necesidad de levantar el servidor:
```bash
python test_email_config.py
```
