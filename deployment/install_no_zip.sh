#!/bin/bash
# Script de instalación remota - Sin necesidad de unzip
# Ejecutar después de subir archivos directamente via WinSCP

set -e  # Salir si hay error

echo "=== Instalación de Mapa de Farmacias ==="
echo ""

# Directorio de trabajo
INSTALL_DIR="/home/mesahector/mapa-farmacias"
cd "$INSTALL_DIR"

echo "[1/6] Verificando Python..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 no está instalado"
    exit 1
fi
echo "✓ Python3 encontrado: $(python3 --version)"

echo ""
echo "[2/6] Creando entorno virtual..."
if [ -d "venv" ]; then
    echo "  Eliminando venv anterior..."
    rm -rf venv
fi
python3 -m venv venv
echo "✓ Entorno virtual creado"

echo ""
echo "[3/6] Activando entorno virtual..."
source venv/bin/activate
echo "✓ Entorno activado"

echo ""
echo "[4/6] Instalando dependencias..."
if [ -f "requirements.txt" ]; then
    pip install --upgrade pip
    pip install -r requirements.txt
    echo "✓ Dependencias instaladas"
else
    echo "ADVERTENCIA: requirements.txt no encontrado"
fi

echo ""
echo "[5/6] Configurando base de datos..."
if [ -f "backend/app.py" ]; then
    cd backend
    python3 -c "from app import db; db.create_all()" 2>/dev/null || echo "  Base de datos ya existe"
    cd ..
    echo "✓ Base de datos configurada"
fi

echo ""
echo "[6/6] Configurando servicio systemd..."
if [ -f "deployment/farmacias.service" ]; then
    sudo cp deployment/farmacias.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable farmacias
    sudo systemctl restart farmacias
    echo "✓ Servicio configurado e iniciado"
else
    echo "ADVERTENCIA: farmacias.service no encontrado"
fi

echo ""
echo "=== Instalación Completada ==="
echo ""
echo "Estado del servicio:"
sudo systemctl status farmacias --no-pager -l

echo ""
echo "Aplicación disponible en: http://$(hostname -I | awk '{print $1}'):5000"
echo ""
