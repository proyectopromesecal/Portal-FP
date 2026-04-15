# 📧 Sistema de Envío de Correos Electrónicos - Guía Rápida (SMTP)

## ✅ ¡Nueva Implementación SMTP!

Se ha migrado el sistema de envío de correos de Azure OAuth2 a **SMTP estándar**. Este método es mucho más sencillo y robusto cuando existen restricciones de permisos en Azure AD.

---

## 📁 Archivos Principales

| Archivo | Descripción |
|---------|-------------|
| `backend/email_service.py` | Servicio de correo por SMTP (Office 365/Standard) |
| `backend/email_routes.py` | Rutas API REST para envío de correos |
| `.env` | Configuración de credenciales SMTP |
| `test_smtp.py` | Script de prueba para el nuevo método SMTP |

---

## 🚨 ACCIÓN REQUERIDA (Configuración)

Para que el correo funcione, debes actualizar las siguientes variables en tu archivo `.env`:

```env
# ===== Configuración SMTP =====
SMTP_SERVER=smtp.office365.com
SMTP_PORT=587
SMTP_USER=mesa.hector@promesecal.gob.do
SMTP_PASSWORD=TU_CONTRASEÑA_O_APP_PASSWORD
MAIL_SENDER_ADDRESS=mesa.hector@promesecal.gob.do
```

### 💡 Nota sobre Office 365:
Si tienes **Autenticación de Dos Factores (MFA)** activa, la contraseña normal no funcionará. Debes crear una **"Contraseña de aplicación"**:
1. Entra a tu cuenta de Microsoft → **Seguridad**.
2. Opciones de seguridad avanzada → **Contraseñas de aplicación**.
3. Crea una nueva y úsala en `SMTP_PASSWORD`.

---

## 🚀 Cómo Probar el Sistema

### Paso 1: Configurar el `.env`
Agrega tus credenciales en la sección SMTP.

### Paso 2: Ejecutar Script de Prueba
```bash
.\venv\Scripts\python.exe test_smtp.py
```

### Paso 3: Iniciar la Aplicación
```bash
.\venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```

### Paso 4: Probar desde el Navegador
Abre la documentación interactiva: http://localhost:8000/docs
- Prueba el endpoint `GET /api/email/test`

---

## 📚 API Endpoints Disponibles

### 1. Probar Configuración
`GET /api/email/test` -> Envía un correo automático de prueba.

### 2. Envío Simple
`POST /api/email/send-simple`
```json
{
  "to_email": "destinatario@ejemplo.com",
  "subject": "Prueba",
  "body": "<h1>Hola</h1>"
}
```

---

## ✨ Ventajas del Método SMTP
- ✅ No requiere permisos especiales de Administrador de TI en Azure.
- ✅ Configuración instantánea en el `.env`.
- ✅ Compatible con cualquier servidor de correo.
- ✅ Soporta HTML y plantillas profesionales.

---

## 📋 Checklist
- [x] Servicio SMTP implementado
- [x] Rutas actualizadas
- [x] Script de prueba `test_smtp.py` creado
- [ ] Configurar `SMTP_PASSWORD` en `.env`
- [ ] Ejecutar `test_smtp.py` y verificar recepción

**¡Todo listo! Con SMTP ya no tendrás bloqueos por permisos de Azure AD. 🎉**
