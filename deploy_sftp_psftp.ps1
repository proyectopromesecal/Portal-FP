# Script de despliegue usando PSFTP (alternativa sin WinSCP)
# PSFTP viene incluido con PuTTY: https://www.putty.org/

$ServerIP = "10.70.69.37"
$User = "mesahector"
$Password = "Farmacia123"
$RemotePath = "/home/$User/mapa-farmacias"
$ZipName = "mapa-farmacias.zip"

Write-Host "=== Despliegue via SFTP (PSFTP) a $ServerIP ===" -ForegroundColor Cyan

# 1. Verificar si PSFTP está instalado
$PSFTPPath = "psftp.exe"
if (-not (Get-Command psftp -ErrorAction SilentlyContinue)) {
    Write-Error "PSFTP no está instalado o no está en el PATH."
    Write-Host "Descarga PuTTY desde: https://www.putty.org/" -ForegroundColor Yellow
    Write-Host "O instala con: choco install putty" -ForegroundColor Yellow
    exit 1
}

Write-Host "✓ PSFTP encontrado" -ForegroundColor Green

# 2. Comprimir el proyecto
Write-Host "`n--> Comprimiendo archivos del proyecto..." -ForegroundColor Yellow
if (Test-Path $ZipName) { Remove-Item $ZipName -Force }

$FilesToCompress = Get-ChildItem -Path . -Exclude @(
    "venv", ".git", "__pycache__", ".vscode", "*.zip", 
    "node_modules", ".env", "*.log"
)

Compress-Archive -Path $FilesToCompress -DestinationPath $ZipName -Force
Write-Host "✓ Archivo comprimido: $ZipName" -ForegroundColor Green

# 3. Crear script de PSFTP
$PSFTPScript = @"
cd $RemotePath
put $ZipName
put deployment\remote_setup.sh
bye
"@

$ScriptPath = ".\psftp_script.txt"
$PSFTPScript | Out-File -FilePath $ScriptPath -Encoding ASCII

# 4. Crear archivo de contraseña (temporal)
$PasswordFile = ".\temp_password.txt"
$Password | Out-File -FilePath $PasswordFile -Encoding ASCII -NoNewline

# 5. Ejecutar PSFTP
Write-Host "`n--> Subiendo archivos via SFTP..." -ForegroundColor Yellow
Write-Host "    Conectando a ${User}@${ServerIP}..." -ForegroundColor Cyan

# Usar echo para pasar la contraseña a psftp
$env:PSFTP_PASSWORD = $Password
echo y | psftp -b $ScriptPath -pw $Password "${User}@${ServerIP}"

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Archivos subidos exitosamente" -ForegroundColor Green
}
else {
    Write-Error "Error al subir archivos."
    Remove-Item $ScriptPath -Force -ErrorAction SilentlyContinue
    Remove-Item $PasswordFile -Force -ErrorAction SilentlyContinue
    exit 1
}

# 6. Limpiar archivos temporales
Remove-Item $ScriptPath -Force -ErrorAction SilentlyContinue
Remove-Item $PasswordFile -Force -ErrorAction SilentlyContinue

# 7. Ejecutar instalación remota via SSH
Write-Host "`n--> Ejecutando instalación en el servidor..." -ForegroundColor Yellow

$SSHCommands = @"
cd $RemotePath && \
unzip -o $ZipName && \
chmod +x remote_setup.sh && \
./remote_setup.sh
"@

ssh -t "${User}@${ServerIP}" $SSHCommands

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✓ Despliegue completado exitosamente!" -ForegroundColor Green
}
else {
    Write-Error "Error durante la instalación remota."
    exit 1
}

# 8. Limpiar ZIP local
Remove-Item $ZipName -Force -ErrorAction SilentlyContinue

Write-Host "`n=== Proceso Finalizado ===" -ForegroundColor Cyan
Write-Host "La aplicación debería estar corriendo en: http://${ServerIP}:5000" -ForegroundColor Green
