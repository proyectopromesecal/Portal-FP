#!/bin/bash
set -e

echo "Verificando unzip..."
if ! command -v unzip &> /dev/null; then
    echo "Instalando unzip..."
    echo 'Farmacia123' | sudo -S apt-get update -qq
    echo 'Farmacia123' | sudo -S apt-get install -y unzip
    echo "âœ“ unzip instalado"
else
    echo "âœ“ unzip ya estÃ¡ instalado"
fi

echo ""
echo "Descomprimiendo archivos..."
cd /home/mesahector/mapa-farmacias
if [ -f "mapa-farmacias.zip" ]; then
    unzip -o mapa-farmacias.zip
    echo "âœ“ Archivos descomprimidos"
else
    echo "ADVERTENCIA: mapa-farmacias.zip no encontrado"
    echo "Los archivos deben estar ya descomprimidos"
fi

echo ""
echo "Configurando permisos..."
if [ -f "remote_setup.sh" ]; then
    chmod +x remote_setup.sh
    echo "âœ“ Permisos configurados"
elif [ -f "deployment/remote_setup.sh" ]; then
    chmod +x deployment/remote_setup.sh
    echo "âœ“ Permisos configurados"
fi

echo ""
echo "Ejecutando instalaciÃ³n..."
if [ -f "remote_setup.sh" ]; then
    ./remote_setup.sh
elif [ -f "deployment/remote_setup.sh" ]; then
    ./deployment/remote_setup.sh
else
    echo "ERROR: Script de instalaciÃ³n no encontrado"
    exit 1
fi