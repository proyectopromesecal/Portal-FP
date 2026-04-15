#!/bin/bash
# remote_setup.sh - Script de instalación automática en el servidor

SERVER_IP="10.70.69.37"
PROJECT_DIR="/var/www/portal-farmacias"
USER="mesahector"

echo "=== Iniciando instalación en $SERVER_IP ==="

# 1. Instalar dependencias del sistema
echo "--> Instalando paquetes del sistema..."
sudo apt-get update
sudo apt-get install -y apache2 python3 python3-pip python3-venv libapache2-mod-wsgi-py3 unzip curl gnupg2

# 2. Instalar Drivers SQL Server (Ubuntu 22.04 asumido, ajustar si es otra distro)
if ! command -v sqlcmd &> /dev/null; then
    echo "--> Instalando Drivers SQL Server..."
    curl https://packages.microsoft.com/keys/microsoft.asc | sudo tee /etc/apt/trusted.gpg.d/microsoft.asc
    curl https://packages.microsoft.com/config/ubuntu/22.04/prod.list | sudo tee /etc/apt/sources.list.d/mssql-release.list
    sudo apt-get update
    sudo ACCEPT_EULA=Y apt-get install -y msodbcsql18 mssql-tools18 unixodbc-dev
fi

# 3. Preparar directorio
echo "--> Configurando directorio del proyecto..."
if [ -d "$PROJECT_DIR" ]; then
    sudo rm -rf "$PROJECT_DIR"
fi
sudo mkdir -p "$PROJECT_DIR"
sudo chown -R $USER:$USER "$PROJECT_DIR"
sudo chown -R $USER:$USER /var/www/html

# 4. Descomprimir proyecto
echo "--> Descomprimiendo archivos..."
unzip -o /home/$USER/proyecto_final.zip -d "$PROJECT_DIR"

# 5. Configurar Python
echo "--> Configurando entorno Python..."
cd "$PROJECT_DIR"
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn

# 6. Configurar .env (Crear un .env básico si no existe o usar el subido)
# NOTA: Asegúrate de que el .env tenga las credenciales correctas.

# 7. Configurar Systemd
echo "--> Configurando servicio Systemd..."
sudo cp deployment/farmacias.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable farmacias
sudo systemctl restart farmacias

# 8. Configurar Apache
echo "--> Configurando Apache..."
sudo a2enmod proxy proxy_http rewrite
sudo cp deployment/farmacias.conf /etc/apache2/sites-available/
sudo a2dissite 000-default.conf
sudo a2ensite farmacias.conf
sudo systemctl restart apache2

echo "=== Despliegue completado exitosamente ==="
echo "Visite http://$SERVER_IP para ver la aplicación."
