# 🖱️ Guía: Usar WinSCP Manualmente (Interfaz Gráfica)

Esta guía te muestra cómo desplegar la aplicación usando la interfaz gráfica de WinSCP, sin necesidad de scripts.

---

## 📥 Paso 1: Descargar e Instalar WinSCP

### Descargar
1. Ve a: **https://winscp.net/eng/download.php**
2. Descarga la versión "Installation package"
3. Ejecuta el instalador
4. Sigue las opciones por defecto

### Verificar Instalación
- WinSCP se instalará en: `C:\Program Files (x86)\WinSCP\`
- Busca el icono en el menú de inicio: **WinSCP**

---

## 🔌 Paso 2: Configurar la Conexión

### Abrir WinSCP
1. Abre **WinSCP** desde el menú de inicio
2. Se abrirá la ventana "Login"

### Configurar Sesión Nueva
En la ventana de login, ingresa estos datos:

```
┌─────────────────────────────────────────┐
│ File protocol:  SFTP                    │
│ Host name:      10.70.69.37             │
│ Port number:    22                      │
│ User name:      mesahector              │
│ Password:       Farmacia123             │
└─────────────────────────────────────────┘
```

**Detalles:**
- **File protocol:** Selecciona `SFTP` del menú desplegable
- **Host name:** `10.70.69.37`
- **Port number:** `22` (por defecto)
- **User name:** `mesahector`
- **Password:** `Farmacia123`

### Guardar la Sesión (Opcional)
1. Haz clic en el botón **"Save"**
2. Dale un nombre: `Servidor Farmacias`
3. Marca **"Save password"** (opcional, para no ingresarla cada vez)
4. Haz clic en **"OK"**

---

## 🔐 Paso 3: Conectar al Servidor

### Iniciar Conexión
1. Con los datos ingresados, haz clic en **"Login"**
2. **Primera vez:** Aparecerá un aviso de seguridad:
   ```
   "The server's host key was not found in the cache..."
   ```
3. Haz clic en **"Yes"** para aceptar y guardar la clave del servidor

### Conexión Exitosa
Si todo está correcto, verás:
- **Panel izquierdo:** Tu computadora local (Windows)
- **Panel derecho:** El servidor remoto (Linux)

```
┌──────────────────┬──────────────────┐
│   TU PC (Local)  │  Servidor Remoto │
│                  │                  │
│  C:\Temp\...     │  /home/mesa...   │
│                  │                  │
└──────────────────┴──────────────────┘
```

---

## 📤 Paso 4: Preparar Archivos para Subir

### En tu PC (antes de abrir WinSCP)
1. Abre PowerShell en `C:\Temp\Mapa-Farmacias`
2. Comprime el proyecto:
   ```powershell
   # Eliminar ZIP anterior si existe
   Remove-Item mapa-farmacias.zip -Force -ErrorAction SilentlyContinue
   
   # Comprimir archivos (excluyendo venv, .git, etc.)
   $files = Get-ChildItem -Path . -Exclude @("venv", ".git", "__pycache__", ".vscode", "*.zip", "node_modules", ".env", "*.log")
   Compress-Archive -Path $files -DestinationPath mapa-farmacias.zip -Force
   
   Write-Host "Archivo comprimido: mapa-farmacias.zip"
   ```

---

## 🚀 Paso 5: Transferir Archivos

### Navegar en WinSCP

**Panel Izquierdo (Local):**
1. Navega a: `C:\Temp\Mapa-Farmacias`
2. Deberías ver:
   - `mapa-farmacias.zip`
   - Carpeta `deployment`

**Panel Derecho (Remoto):**
1. Navega a: `/home/mesahector`
2. Si no existe la carpeta `mapa-farmacias`, créala:
   - Clic derecho → **"New"** → **"Directory"**
   - Nombre: `mapa-farmacias`
3. Entra a la carpeta `mapa-farmacias`

### Transferir Archivos

**Método 1: Arrastrar y Soltar** ⭐ (Más fácil)
1. Selecciona `mapa-farmacias.zip` en el panel izquierdo
2. Arrástralo al panel derecho
3. Espera a que termine la transferencia
4. Repite con `deployment\remote_setup.sh`

**Método 2: Copiar/Pegar**
1. Selecciona `mapa-farmacias.zip`
2. Haz clic derecho → **"Upload"**
3. Confirma la transferencia

**Método 3: Botón Upload**
1. Selecciona los archivos
2. Haz clic en el botón **"Upload"** en la barra de herramientas
3. Confirma

### Verificar Transferencia
En el panel derecho deberías ver:
```
/home/mesahector/mapa-farmacias/
├── mapa-farmacias.zip
└── remote_setup.sh
```

---

## ⚙️ Paso 6: Ejecutar Instalación en el Servidor

### Opción A: Desde WinSCP (Consola Integrada)

1. En WinSCP, ve a: **Commands** → **Open Terminal** (o presiona `Ctrl+T`)
2. Se abrirá una consola SSH
3. Ejecuta estos comandos:

```bash
# Ir al directorio
cd /home/mesahector/mapa-farmacias

# Descomprimir
unzip -o mapa-farmacias.zip

# Dar permisos
chmod +x remote_setup.sh

# Ejecutar instalación
./remote_setup.sh
```

### Opción B: Desde PowerShell/CMD

```powershell
# Conectar via SSH
ssh mesahector@10.70.69.37

# Cuando pida contraseña, ingresa: Farmacia123

# Luego ejecuta:
cd /home/mesahector/mapa-farmacias
unzip -o mapa-farmacias.zip
chmod +x remote_setup.sh
./remote_setup.sh
```

### Opción C: Usar PuTTY

1. Abre **PuTTY** (viene con WinSCP)
2. Host: `10.70.69.37`
3. Port: `22`
4. Haz clic en **"Open"**
5. Login: `mesahector`
6. Password: `Farmacia123`
7. Ejecuta los comandos del Paso A

---

## ✅ Paso 7: Verificar que la Aplicación Esté Corriendo

### Verificar el Servicio

```bash
# Ver estado del servicio
sudo systemctl status farmacias

# Si no está corriendo, iniciarlo
sudo systemctl start farmacias

# Habilitar inicio automático
sudo systemctl enable farmacias
```

### Probar la Aplicación

1. Abre un navegador
2. Ve a: **http://10.70.69.37:5000**
3. Deberías ver la aplicación de Mapa de Farmacias

---

## 🎨 Características Útiles de WinSCP

### Sincronización Automática
1. Ve a: **Commands** → **Keep Remote Directory up to Date**
2. Selecciona el directorio local
3. WinSCP subirá automáticamente los cambios

### Editar Archivos Remotos
1. Doble clic en cualquier archivo del servidor
2. Se abrirá en tu editor
3. Al guardar, WinSCP lo sube automáticamente

### Comparar Directorios
1. Ve a: **Commands** → **Compare Directories**
2. WinSCP mostrará las diferencias entre local y remoto

### Marcadores (Bookmarks)
1. Navega a una carpeta frecuente
2. Presiona `Ctrl+D` para crear un marcador
3. Acceso rápido desde el menú **Bookmarks**

---

## 🔧 Configuraciones Recomendadas

### Mejorar Velocidad de Transferencia

1. Ve a: **Options** → **Preferences**
2. Selecciona: **Transfer**
3. Ajusta:
   - **Transfer resume/transfer to temporary filename:** `Enable`
   - **Maximal number of transfers at the same time:** `4`

### Configurar Editor Predeterminado

1. Ve a: **Options** → **Preferences**
2. Selecciona: **Editors**
3. Agrega tu editor favorito (VS Code, Notepad++, etc.)

---

## 📊 Ventajas de Usar WinSCP Manual

| Ventaja | Descripción |
|---------|-------------|
| **Visual** | Ves exactamente qué archivos estás transfiriendo |
| **Control** | Puedes seleccionar archivos específicos |
| **Edición** | Edita archivos remotos directamente |
| **Sincronización** | Mantén carpetas sincronizadas automáticamente |
| **Seguro** | Conexión cifrada SFTP |
| **Logs** | Registro completo de todas las operaciones |

---

## ❓ Solución de Problemas

### "Connection refused"
**Causa:** El servidor SSH no está corriendo
**Solución:**
```bash
sudo systemctl start ssh
sudo systemctl enable ssh
```

### "Permission denied"
**Causa:** Credenciales incorrectas
**Solución:** Verifica:
- Usuario: `mesahector`
- Contraseña: `Farmacia123`

### "Network error: Connection timed out"
**Causa:** Firewall o red
**Solución:**
```bash
# Verificar conectividad
ping 10.70.69.37

# Verificar puerto SSH
telnet 10.70.69.37 22
```

### Transferencia muy lenta
**Solución:**
1. Comprime archivos antes de transferir
2. Ajusta configuraciones de transferencia (ver arriba)
3. Verifica tu conexión de red

---

## 🎯 Flujo de Trabajo Recomendado

### Para Desarrollo Diario:

1. **Primera vez:**
   - Configura la sesión en WinSCP
   - Guarda las credenciales
   - Crea marcadores a carpetas frecuentes

2. **Cada actualización:**
   - Comprime el proyecto localmente
   - Abre WinSCP (sesión guardada)
   - Arrastra el ZIP al servidor
   - Ejecuta instalación desde la consola integrada

3. **Para cambios pequeños:**
   - Usa "Keep Remote Directory up to Date"
   - Edita archivos directamente en WinSCP
   - Los cambios se suben automáticamente

---

## 📝 Atajos de Teclado Útiles

| Atajo | Acción |
|-------|--------|
| `F5` | Copiar archivos |
| `F6` | Mover archivos |
| `F8` | Eliminar archivos |
| `Ctrl+T` | Abrir terminal |
| `Ctrl+D` | Crear marcador |
| `Ctrl+R` | Refrescar |
| `Alt+F1` | Cambiar directorio local |
| `Alt+F2` | Cambiar directorio remoto |

---

## 🔗 Recursos Adicionales

- **Documentación Oficial:** https://winscp.net/eng/docs/start
- **Video Tutoriales:** https://winscp.net/eng/docs/videos
- **Foro de Soporte:** https://winscp.net/forum/

---

## 📞 Datos de Conexión (Referencia Rápida)

```
Protocolo:  SFTP
Host:       10.70.69.37
Puerto:     22
Usuario:    mesahector
Contraseña: Farmacia123
Ruta:       /home/mesahector/mapa-farmacias
```

---

## ✨ Próximos Pasos

Después de dominar WinSCP manual, considera:
1. Automatizar con los scripts PowerShell creados
2. Configurar sincronización automática
3. Integrar con Git para mejor control de versiones
4. Configurar backups automáticos

---

**¡Listo!** Ahora puedes desplegar tu aplicación usando WinSCP de forma visual y controlada. 🚀
