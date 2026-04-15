# Guía de Despliegue en Linux (Ubuntu/Debian) con Apache

Esta guía asume que estás utilizando un servidor **Ubuntu 20.04/22.04 LTS** o **Debian 11/12**.

## 1. Prerrequisitos del Sistema

Instala Apache, Python y las herramientas necesarias.

```bash
sudo apt update
sudo apt install apache2 python3 python3-pip python3-venv libapache2-mod-wsgi-py3
```

### 1.1 Controlador ODBC para SQL Server
**CRÍTICO:** Como el proyecto usa SQL Server, necesitas instalar los drivers de Microsoft para Linux.

```bash
# Para Ubuntu 22.04
curl https://packages.microsoft.com/keys/microsoft.asc | sudo tee /etc/apt/trusted.gpg.d/microsoft.asc
curl https://packages.microsoft.com/config/ubuntu/22.04/prod.list | sudo tee /etc/apt/sources.list.d/mssql-release.list

sudo apt update
sudo ACCEPT_EULA=Y apt install -y msodbcsql18
# Opcional (herramientas bcp y sqlcmd)
sudo ACCEPT_EULA=Y apt install -y mssql-tools18
echo 'export PATH="$PATH:/opt/mssql-tools18/bin"' >> ~/.bashrc
source ~/.bashrc
# Librerías de desarrollo ODBC (necesarias para pyodbc)
sudo apt install -y unixodbc-dev
```
*Nota: Si usas una versión diferente de Linux, consulta la documentación oficial de Microsoft para `msodbcsql17` o `msodbcsql18`.*

## 2. Preparar el Proyecto

Vamos a instalar el proyecto en `/var/www/html/mapa-farmacias`.

```bash
# Crear directorio (ejecutar como root o con sudo)
sudo mkdir -p /var/www/html/mapa-farmacias
sudo chown -R $USER:$USER /var/www/html/mapa-farmacias

# Copiar archivos
# (Sube los archivos de tu proyecto local a esta carpeta, excluyendo venv, __pycache__, .git)
# La estructura debe quedar así:
# /var/www/html/mapa-farmacias/
# ├── backend/
# ├── frontend/
# ├── requirements.txt
# └── .env
```

## 3. Configurar Backend (Python)

```bash
cd /var/www/html/mapa-farmacias

# Crear entorno virtual
python3 -m venv venv

# Activar e instalar dependencias
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn  # Asegurarse de que gunicorn esté instalado

# Crear archivo .env
# Copia tu .env local y ajusta las credenciales de base de datos para producción
# IMPORTANTE: Asegúrate de que DB_DRIVER coincida con el instalado (ej. "ODBC Driver 18 for SQL Server")
nano .env
```

## 4. Configurar el Servicio (Systemd)x

Para que el backend corra siempre en segundo plano.

1.  Copia el archivo `deployment/farmacias.service` a systemd.
    ```bash
    sudo cp deployment/farmacias.service /etc/systemd/system/
    ```

2.  Edita el archivo si tus rutas son diferentes.
    ```bash
    sudo nano /etc/systemd/system/farmacias.service
    ```
    *Verifica `User`, `Group`, `WorkingDirectory` y `ExecStart`.*

3.  Inicia y habilita el servicio.
    ```bash
    sudo systemctl daemon-reload
    sudo systemctl start farmacias
    sudo systemctl enable farmacias
    ```

4.  Verifica que esté corriendo.
    ```bash
    sudo systemctl status farmacias
    # Debería decir "Active: active (running)"
    ```

## 5. Configurar Apache

1.  Habilita los módulos de proxy necesarios.
    ```bash
    sudo a2enmod proxy
    sudo a2enmod proxy_http
    sudo a2enmod rewrite
    ```

2.  Copia la configuración de Apache.
    ```bash
    sudo cp deployment/farmacias.conf /etc/apache2/sites-available/
    ```

3.  Edita el dominio si es necesario (`ServerName`).
    ```bash
    sudo nano /etc/apache2/sites-available/farmacias.conf
    ```

4.  Activa el sitio y recarga Apache.
    ```bash
    sudo a2dissite 000-default.conf  # Desactiva el sitio por defecto (opcional)
    sudo a2ensite farmacias.conf
    sudo systemctl restart apache2
    ```

## 6. Verificación Final

1.  Abre tu navegador y entra a `http://tu-dominio-o-ip/`.
2.  Deberías ver el mapa.
3.  Verifica que las peticiones a `/api/farmacias` funcionen (F12 > Network).

### Solución de Problemas Comunes

*   **Error 500 en API:** Revisa los logs de Gunicorn: `journalctl -u farmacias -f`
*   **Error de Base de Datos:** Verifica el `DB_DRIVER` en el archivo `.env`. En Linux suele ser `ODBC Driver 17 for SQL Server` o `ODBC Driver 18 for SQL Server`. Puedes ver los drivers instalados en `/etc/odbcinst.ini`.
*   **Archivos estáticos no cargan:** Verifica la directiva `Alias /static ...` en el archivo conf de Apache y asegúrate de que Apache tenga permisos de lectura sobre la carpeta `frontend`.
    ```bash
    sudo chown -R www-data:www-data /var/www/html/mapa-farmacias
    ```
