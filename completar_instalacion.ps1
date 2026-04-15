# Script para completar la instalación después de subir archivos via WinSCP
# Este script maneja la instalación de unzip y la descompresión

$ServerIP = "10.70.69.37"
$User = "mesahector"
$Password = "Farmacia123"
$RemotePath = "/home/$User/mapa-farmacias"

Write-Host "`n=== Completando Instalación en el Servidor ===" -ForegroundColor Cyan

Write-Host "`n[1/4] Verificando si unzip está instalado..." -ForegroundColor Yellow

# Crear script temporal que se ejecutará en el servidor
$RemoteScript = @"
#!/bin/bash
set -e

echo "Verificando unzip..."
if ! command -v unzip &> /dev/null; then
    echo "Instalando unzip..."
    echo '$Password' | sudo -S apt-get update -qq
    echo '$Password' | sudo -S apt-get install -y unzip
    echo "✓ unzip instalado"
else
    echo "✓ unzip ya está instalado"
fi

echo ""
echo "Descomprimiendo archivos..."
cd $RemotePath
if [ -f "mapa-farmacias.zip" ]; then
    unzip -o mapa-farmacias.zip
    echo "✓ Archivos descomprimidos"
else
    echo "ADVERTENCIA: mapa-farmacias.zip no encontrado"
    echo "Los archivos deben estar ya descomprimidos"
fi

echo ""
echo "Configurando permisos..."
if [ -f "remote_setup.sh" ]; then
    chmod +x remote_setup.sh
    echo "✓ Permisos configurados"
elif [ -f "deployment/remote_setup.sh" ]; then
    chmod +x deployment/remote_setup.sh
    echo "✓ Permisos configurados"
fi

echo ""
echo "Ejecutando instalación..."
if [ -f "remote_setup.sh" ]; then
    ./remote_setup.sh
elif [ -f "deployment/remote_setup.sh" ]; then
    ./deployment/remote_setup.sh
else
    echo "ERROR: Script de instalación no encontrado"
    exit 1
fi
"@

# Guardar script localmente
$LocalScriptPath = ".\temp_install.sh"
$RemoteScript | Out-File -FilePath $LocalScriptPath -Encoding UTF8 -NoNewline

Write-Host "[OK] Script de instalación creado" -ForegroundColor Green

Write-Host "`n[2/4] Subiendo script al servidor..." -ForegroundColor Yellow

# Subir script usando SCP
scp $LocalScriptPath "${User}@${ServerIP}:${RemotePath}/temp_install.sh"

if ($LASTEXITCODE -eq 0) {
    Write-Host "[OK] Script subido" -ForegroundColor Green
}
else {
    Write-Host "ERROR: No se pudo subir el script" -ForegroundColor Red
    Remove-Item $LocalScriptPath -Force
    exit 1
}

Write-Host "`n[3/4] Ejecutando instalación en el servidor..." -ForegroundColor Yellow
Write-Host "      (Esto puede tomar varios minutos)" -ForegroundColor Cyan

# Ejecutar script remoto
ssh -t "${User}@${ServerIP}" "cd $RemotePath && chmod +x temp_install.sh && ./temp_install.sh"

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n[OK] Instalación completada!" -ForegroundColor Green
}
else {
    Write-Host "`nADVERTENCIA: Verifica el estado en el servidor" -ForegroundColor Yellow
}

Write-Host "`n[4/4] Limpiando archivos temporales..." -ForegroundColor Yellow
Remove-Item $LocalScriptPath -Force -ErrorAction SilentlyContinue
ssh "${User}@${ServerIP}" "rm -f $RemotePath/temp_install.sh"

Write-Host "`n=== Proceso Completado ===" -ForegroundColor Cyan
Write-Host "Aplicación disponible en: http://${ServerIP}:5000`n" -ForegroundColor Green

# Verificar estado del servicio
Write-Host "Verificando estado del servicio..." -ForegroundColor Yellow
ssh "${User}@${ServerIP}" "sudo systemctl status farmacias --no-pager -l | head -20"
