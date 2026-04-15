# Guía de Despliegue via SFTP

Esta guía explica cómo desplegar la aplicación usando **SFTP** en lugar de SCP directo.

## 📋 Requisitos Previos

Necesitas **UNA** de estas herramientas instaladas:

### Opción 1: WinSCP (Recomendado - Interfaz Gráfica)
- **Descargar:** https://winscp.net/eng/download.php
- **Ventajas:** Interfaz visual, fácil de usar, gratuito
- **Script:** `deploy_sftp.ps1`

### Opción 2: PuTTY/PSFTP (Línea de Comandos)
- **Descargar:** https://www.putty.org/
- **Ventajas:** Ligero, incluye herramientas SSH
- **Script:** `deploy_sftp_psftp.ps1`

---

## 🚀 Método 1: Script Automatizado con WinSCP

### Instalación de WinSCP
1. Descarga desde: https://winscp.net/eng/download.php
2. Instala con las opciones por defecto
3. No necesitas abrir la aplicación, el script lo usa automáticamente

### Uso
```powershell
# Ejecutar el script de despliegue
.\deploy_sftp.ps1
```

El script hará:
1. ✅ Comprimir el proyecto
2. ✅ Subir archivos via SFTP
3. ✅ Ejecutar instalación en el servidor
4. ✅ Limpiar archivos temporales

---

## 🚀 Método 2: Script con PSFTP (PuTTY)

### Instalación de PuTTY
```powershell
# Con Chocolatey (si lo tienes instalado)
choco install putty

# O descarga manual desde: https://www.putty.org/
```

### Uso
```powershell
# Ejecutar el script alternativo
.\deploy_sftp_psftp.ps1
```

---

## 🖱️ Método 3: WinSCP Manual (Interfaz Gráfica)

Si prefieres usar la interfaz gráfica de WinSCP:

### Paso 1: Abrir WinSCP
1. Abre WinSCP
2. Crea una nueva sesión con estos datos:
   - **Protocolo:** SFTP
   - **Host:** `10.70.69.37`
   - **Puerto:** `22`
   - **Usuario:** `mesahector`
   - **Contraseña:** `Farmacia123`

### Paso 2: Conectar
1. Haz clic en "Login"
2. Si aparece un aviso de seguridad, acepta la clave del servidor

### Paso 3: Transferir Archivos
1. En el panel izquierdo (local), navega a: `C:\Temp\Mapa-Farmacias`
2. En el panel derecho (remoto), navega a: `/home/mesahector/mapa-farmacias`
3. Selecciona los archivos a transferir:
   - `mapa-farmacias.zip` (comprímelo primero manualmente)
   - `deployment/remote_setup.sh`
4. Arrastra los archivos del panel izquierdo al derecho

### Paso 4: Ejecutar Instalación
Abre PuTTY o PowerShell y ejecuta:
```powershell
ssh mesahector@10.70.69.37
cd mapa-farmacias
unzip -o mapa-farmacias.zip
chmod +x remote_setup.sh
./remote_setup.sh
```

---

## 📊 Comparación de Métodos

| Método | Velocidad | Facilidad | Automatización |
|--------|-----------|-----------|----------------|
| **deploy_sftp.ps1** (WinSCP) | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| **deploy_sftp_psftp.ps1** (PuTTY) | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ |
| **WinSCP Manual** | ⭐⭐ | ⭐⭐⭐ | ⭐ |
| **deploy_to_remote.ps1** (SCP) | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ |

---

## 🔧 Configuración del Servidor

### Datos de Conexión
```
IP: 10.70.69.37
Usuario: mesahector
Contraseña: Farmacia123
Puerto SFTP: 22
Ruta Remota: /home/mesahector/mapa-farmacias
```

### Verificar que SFTP está habilitado
```bash
# En el servidor, verificar configuración SSH
sudo nano /etc/ssh/sshd_config

# Debe contener:
Subsystem sftp /usr/lib/openssh/sftp-server
```

---

## ❓ Solución de Problemas

### Error: "WinSCP no encontrado"
**Solución:** Instala WinSCP desde https://winscp.net/eng/download.php

### Error: "PSFTP no encontrado"
**Solución:** 
```powershell
choco install putty
# O descarga desde https://www.putty.org/
```

### Error: "Connection refused"
**Solución:** Verifica que el servidor SSH esté corriendo:
```bash
sudo systemctl status ssh
sudo systemctl start ssh
```

### Error: "Permission denied"
**Solución:** Verifica usuario y contraseña:
- Usuario: `mesahector`
- Contraseña: `Farmacia123`

### Transferencia muy lenta
**Solución:** 
- Verifica tu conexión de red
- Usa compresión (ya incluida en los scripts)
- Considera usar rsync en su lugar

---

## 🎯 Ventajas de SFTP vs SCP

| Característica | SFTP | SCP |
|----------------|------|-----|
| **Seguridad** | ✅ Cifrado SSH | ✅ Cifrado SSH |
| **Reanudar transferencias** | ✅ Sí | ❌ No |
| **Listar archivos remotos** | ✅ Sí | ❌ No |
| **Interfaz gráfica** | ✅ WinSCP | ❌ No nativa |
| **Velocidad** | ⭐⭐⭐ | ⭐⭐⭐ |
| **Facilidad de uso** | ⭐⭐⭐ | ⭐⭐ |

---

## 📝 Notas Adicionales

- **Seguridad:** Nunca compartas las contraseñas en repositorios públicos
- **Automatización:** Los scripts pueden ejecutarse en CI/CD
- **Logs:** WinSCP genera logs en `winscp_log.txt` para debugging
- **Compresión:** Los archivos se comprimen antes de transferir para ahorrar tiempo

---

## 🔗 Enlaces Útiles

- [WinSCP Documentation](https://winscp.net/eng/docs/start)
- [PuTTY Documentation](https://www.chiark.greenend.org.uk/~sgtatham/putty/docs.html)
- [SFTP vs SCP Comparison](https://www.ssh.com/academy/ssh/sftp-ssh-file-transfer-protocol)

---

## 📞 Soporte

Si tienes problemas con el despliegue:
1. Revisa los logs en `winscp_log.txt`
2. Verifica la conectividad: `ping 10.70.69.37`
3. Prueba la conexión SSH: `ssh mesahector@10.70.69.37`
