# Script de Despliegue para /var/www/mapa-farmacias
$ServerIP = "10.70.69.37"
$User = "mesahector"
$Password = "Farmacia123"
$RemotePath = "/var/www/mapa-farmacias"
$ZipName = "mapa-farmacias.zip"

Write-Host "`n=== Iniciando Despliegue en $RemotePath ===`n" -ForegroundColor Cyan

# 1. Comprimir Proyecto
Write-Host "[1/4] Comprimiendo archivos..." -ForegroundColor Yellow
if (Test-Path $ZipName) { Remove-Item $ZipName -Force }
$FilesToCompress = Get-ChildItem -Path . -Exclude @("venv", ".git", "__pycache__", ".vscode", "*.zip", "node_modules", ".env", "*.log")
Compress-Archive -Path $FilesToCompress -DestinationPath $ZipName -Force
Write-Host "[OK] Archivo preparado" -ForegroundColor Green

# 2. Preparar el servidor (Permisos en /var/www)
Write-Host "`n[2/4] Preparando carpeta en el servidor..." -ForegroundColor Yellow
$PrepareCmd = "echo '$Password' | sudo -S mkdir -p $RemotePath && echo '$Password' | sudo -S chown `${User}:${User}` $RemotePath"
ssh "${User}@${ServerIP}" $PrepareCmd
Write-Host "[OK] Carpeta lista" -ForegroundColor Green

# 3. Subir archivos
Write-Host "`n[3/4] Subiendo archivos via SCP..." -ForegroundColor Yellow
scp $ZipName "deployment/remote_setup.sh" "${User}@${ServerIP}:${RemotePath}/"
if ($LASTEXITCODE -ne 0) { 
    Write-Host "ERROR al subir archivos" -ForegroundColor Red
    exit 1 
}
Write-Host "[OK] Archivos subidos" -ForegroundColor Green

# 4. Ejecutar Instalación Remota
Write-Host "`n[4/4] Ejecutando instalacion en el servidor..." -ForegroundColor Yellow
Write-Host "      (Se usara sudo con la contraseña proporcionada)" -ForegroundColor Cyan

$RemoteInstallCmd = "cd $RemotePath && unzip -o $ZipName && chmod +x remote_setup.sh && echo '$Password' | sudo -S ./remote_setup.sh"
ssh -t "${User}@${ServerIP}" $RemoteInstallCmd

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n=== DESPLIEGUE FINALIZADO EXITOSAMENTE ===" -ForegroundColor Green
    Write-Host "Aplicación en: http://${ServerIP}:5000" -ForegroundColor Cyan
}
else {
    Write-Host "`nERROR durante el despliegue" -ForegroundColor Red
}

# Limpiar localmente
Remove-Item $ZipName -Force -ErrorAction SilentlyContinue
