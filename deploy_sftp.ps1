# Script de despliegue usando SFTP con WinSCP
# Requiere WinSCP instalado: https://winscp.net/eng/download.php

$ServerIP = "10.70.69.37"
$User = "mesahector"
$Password = "Farmacia123"  # O usar -prompt para pedirla
$RemotePath = "/home/$User/mapa-farmacias"
$ZipName = "mapa-farmacias.zip"

Write-Host "=== Despliegue via SFTP a $ServerIP ===" -ForegroundColor Cyan

# 1. Verificar si WinSCP está instalado
$WinSCPPath = "C:\Program Files (x86)\WinSCP\WinSCP.com"
if (-not (Test-Path $WinSCPPath)) {
    Write-Host "WinSCP no encontrado en la ruta por defecto." -ForegroundColor Yellow
    Write-Host "Buscando en otras ubicaciones..." -ForegroundColor Yellow
    
    # Buscar en rutas alternativas
    $AlternativePaths = @(
        "C:\Program Files\WinSCP\WinSCP.com",
        "$env:ProgramFiles\WinSCP\WinSCP.com",
        "${env:ProgramFiles(x86)}\WinSCP\WinSCP.com"
    )
    
    foreach ($path in $AlternativePaths) {
        if (Test-Path $path) {
            $WinSCPPath = $path
            break
        }
    }
    
    if (-not (Test-Path $WinSCPPath)) {
        Write-Error "WinSCP no está instalado."
        Write-Host "Descárgalo desde: https://winscp.net/eng/download.php" -ForegroundColor Yellow
        Write-Host "O usa el método alternativo con psftp (ver deploy_sftp_psftp.ps1)" -ForegroundColor Yellow
        exit 1
    }
}

Write-Host "✓ WinSCP encontrado: $WinSCPPath" -ForegroundColor Green

# 2. Comprimir el proyecto
Write-Host "`n--> Comprimiendo archivos del proyecto..." -ForegroundColor Yellow
if (Test-Path $ZipName) { Remove-Item $ZipName -Force }

# Excluir carpetas innecesarias
$FilesToCompress = Get-ChildItem -Path . -Exclude @(
    "venv", ".git", "__pycache__", ".vscode", "*.zip", 
    "node_modules", ".env", "*.log"
)

Compress-Archive -Path $FilesToCompress -DestinationPath $ZipName -Force
Write-Host "✓ Archivo comprimido: $ZipName ($('{0:N2}' -f ((Get-Item $ZipName).Length / 1MB)) MB)" -ForegroundColor Green

# 3. Crear script de WinSCP
$WinSCPScript = @"
option batch abort
option confirm off
open sftp://${User}:${Password}@${ServerIP}
option transfer binary

# Crear directorio remoto si no existe
call mkdir -p $RemotePath

# Subir archivos
put "$ZipName" "$RemotePath/"
put "deployment\remote_setup.sh" "$RemotePath/"

# Cerrar conexión
close
exit
"@

$ScriptPath = ".\winscp_script.txt"
$WinSCPScript | Out-File -FilePath $ScriptPath -Encoding ASCII

# 4. Ejecutar WinSCP
Write-Host "`n--> Subiendo archivos via SFTP..." -ForegroundColor Yellow
& $WinSCPPath /script=$ScriptPath /log="winscp_log.txt"

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Archivos subidos exitosamente" -ForegroundColor Green
}
else {
    Write-Error "Error al subir archivos. Revisa winscp_log.txt para detalles."
    exit 1
}

# 5. Limpiar script temporal
Remove-Item $ScriptPath -Force

# 6. Ejecutar instalación remota via SSH
Write-Host "`n--> Ejecutando instalación en el servidor..." -ForegroundColor Yellow
Write-Host "    (Se le pedirá la contraseña SSH)" -ForegroundColor Magenta

# Comando SSH en una sola línea (compatible con PowerShell)
# Usamos comillas simples para que && no sea interpretado por PowerShell
$SSHCommand = 'cd /home/mesahector/mapa-farmacias && unzip -o mapa-farmacias.zip && chmod +x remote_setup.sh && ./remote_setup.sh'

ssh -t "${User}@${ServerIP}" $SSHCommand

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✓ Despliegue completado exitosamente!" -ForegroundColor Green
}
else {
    Write-Error "Error durante la instalación remota."
    exit 1
}

# 7. Limpiar archivos locales
Write-Host "`n--> Limpiando archivos temporales..." -ForegroundColor Yellow
Remove-Item $ZipName -Force -ErrorAction SilentlyContinue
Remove-Item "winscp_log.txt" -Force -ErrorAction SilentlyContinue

Write-Host "`n=== Proceso Finalizado ===" -ForegroundColor Cyan
Write-Host "La aplicación debería estar corriendo en: http://${ServerIP}:5000" -ForegroundColor Green
