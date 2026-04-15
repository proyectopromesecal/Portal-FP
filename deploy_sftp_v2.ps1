# Script de despliegue SFTP mejorado - Versión simplificada
# Requiere WinSCP instalado: https://winscp.net/eng/download.php

$ServerIP = "10.70.69.37"
$User = "mesahector"
$Password = "Farmacia123"
$RemotePath = "/home/$User/mapa-farmacias"
$ZipName = "mapa-farmacias.zip"

Write-Host "`n=== Despliegue via SFTP a $ServerIP ===`n" -ForegroundColor Cyan

# 1. Verificar WinSCP
$WinSCPPath = "C:\Program Files (x86)\WinSCP\WinSCP.com"
if (-not (Test-Path $WinSCPPath)) {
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
        Write-Host "ERROR: WinSCP no esta instalado." -ForegroundColor Red
        Write-Host "Descargalo desde: https://winscp.net/eng/download.php`n" -ForegroundColor Yellow
        exit 1
    }
}

Write-Host "[OK] WinSCP encontrado" -ForegroundColor Green

# 2. Comprimir proyecto
Write-Host "`n[1/4] Comprimiendo archivos..." -ForegroundColor Yellow
if (Test-Path $ZipName) { Remove-Item $ZipName -Force }

$FilesToCompress = Get-ChildItem -Path . -Exclude @(
    "venv", ".git", "__pycache__", ".vscode", "*.zip", 
    "node_modules", ".env", "*.log"
)

Compress-Archive -Path $FilesToCompress -DestinationPath $ZipName -Force
$SizeMB = [math]::Round((Get-Item $ZipName).Length / 1MB, 2)
Write-Host "[OK] Archivo comprimido: $ZipName ($SizeMB MB)" -ForegroundColor Green

# 3. Crear script WinSCP
Write-Host "`n[2/4] Subiendo archivos via SFTP..." -ForegroundColor Yellow

$WinSCPScript = @"
option batch abort
option confirm off
open sftp://${User}:${Password}@${ServerIP}
option transfer binary

# Crear directorio remoto
call mkdir -p $RemotePath

# Subir archivos
put "$ZipName" "$RemotePath/"
put "deployment\remote_setup.sh" "$RemotePath/"

# Cerrar
close
exit
"@

$ScriptPath = ".\winscp_upload.txt"
$WinSCPScript | Out-File -FilePath $ScriptPath -Encoding ASCII

# 4. Ejecutar WinSCP
& $WinSCPPath /script=$ScriptPath /log="winscp_log.txt"

if ($LASTEXITCODE -eq 0) {
    Write-Host "[OK] Archivos subidos exitosamente" -ForegroundColor Green
}
else {
    Write-Host "ERROR: Fallo al subir archivos. Revisa winscp_log.txt" -ForegroundColor Red
    Remove-Item $ScriptPath -Force -ErrorAction SilentlyContinue
    exit 1
}

Remove-Item $ScriptPath -Force

# 5. Ejecutar instalacion remota
Write-Host "`n[3/4] Ejecutando instalacion en el servidor..." -ForegroundColor Yellow
Write-Host "      (Ingresa la contrasena cuando se solicite: Farmacia123)" -ForegroundColor Cyan

# Crear script bash temporal para ejecutar en el servidor
$BashScript = @"
#!/bin/bash
cd $RemotePath
echo "Descomprimiendo archivos..."
unzip -o $ZipName
echo "Configurando permisos..."
chmod +x remote_setup.sh
echo "Ejecutando instalacion..."
./remote_setup.sh
"@

$LocalBashScript = ".\remote_install.sh"
$BashScript | Out-File -FilePath $LocalBashScript -Encoding ASCII

# Subir script bash
$WinSCPScript2 = @"
option batch abort
option confirm off
open sftp://${User}:${Password}@${ServerIP}
put "$LocalBashScript" "$RemotePath/"
close
exit
"@

$ScriptPath2 = ".\winscp_bash.txt"
$WinSCPScript2 | Out-File -FilePath $ScriptPath2 -Encoding ASCII
& $WinSCPPath /script=$ScriptPath2

Remove-Item $ScriptPath2 -Force
Remove-Item $LocalBashScript -Force

# Ejecutar via SSH
ssh "${User}@${ServerIP}" "chmod +x $RemotePath/remote_install.sh && $RemotePath/remote_install.sh"

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n[OK] Instalacion completada!" -ForegroundColor Green
}
else {
    Write-Host "`nADVERTENCIA: Verifica el estado en el servidor" -ForegroundColor Yellow
}

# 6. Limpiar archivos locales
Write-Host "`n[4/4] Limpiando archivos temporales..." -ForegroundColor Yellow
Remove-Item $ZipName -Force -ErrorAction SilentlyContinue
Remove-Item "winscp_log.txt" -Force -ErrorAction SilentlyContinue

Write-Host "`n=== Despliegue Finalizado ===" -ForegroundColor Cyan
Write-Host "Aplicacion disponible en: http://${ServerIP}:5000`n" -ForegroundColor Green
