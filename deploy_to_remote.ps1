# Script de despliegue automático para Windows
$ServerIP = "10.70.69.37"
$User = "mesahector"
$RemotePath = "/home/$User"
$ZipName = "mapa-farmacias.zip"

Write-Host "=== Iniciando Despliegue a $ServerIP ===" -ForegroundColor Cyan

# 1. Comprobar si ssh/scp están disponibles
if (-not (Get-Command ssh -ErrorAction SilentlyContinue)) {
    Write-Error "El cliente OpenSSH no está instalado o no está en el PATH."
    exit
}

# 2. Comprimir el proyecto (excluyendo venv y archivos innecesarios)
Write-Host "--> Comprimiendo archivos del proyecto..." -ForegroundColor Yellow
if (Test-Path $ZipName) { Remove-Item $ZipName }
# Usamos Compress-Archive excluyendo carpetas pesadas
$exclude = @("venv", ".git", "__pycache__", ".vscode", "deployment\*.zip")
Get-ChildItem -Path . -Exclude $exclude | Compress-Archive -DestinationPath $ZipName -Update

# 3. Subir el ZIP y el script de setup al servidor
Write-Host "--> Subiendo archivos al servidor (Se le pedirá la contraseña)..." -ForegroundColor Yellow
Write-Host "    Usuario: $User"
Write-Host "    Contraseña: (Ingrese 'Farmacia123' cuando se lo pida)" -ForegroundColor Magenta

scp $ZipName "deployment/remote_setup.sh" "${User}@${ServerIP}:${RemotePath}"

if ($LASTEXITCODE -ne 0) {
    Write-Error "Fallo al subir archivos. Verifique usuario/IP."
    exit
}

# 4. Ejecutar el script de instalación en el servidor
Write-Host "--> Ejecutando instalación remota..." -ForegroundColor Yellow
ssh -t "${User}@${ServerIP}" "chmod +x ~/remote_setup.sh && ~/remote_setup.sh"

Write-Host "=== Proceso Finalizado ===" -ForegroundColor Cyan
