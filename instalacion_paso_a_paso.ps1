# Script simplificado - Instalación manual paso a paso
# Ejecuta cada comando cuando se te pida

$ServerIP = "10.70.69.37"
$User = "mesahector"
$RemotePath = "/home/$User/mapa-farmacias"

Write-Host "`n=== Instalación Manual Paso a Paso ===" -ForegroundColor Cyan
Write-Host "Contraseña SSH: Farmacia123" -ForegroundColor Yellow
Write-Host "Presiona Enter después de cada paso...`n" -ForegroundColor Yellow

# Paso 1
Write-Host "[Paso 1/5] Conectar al servidor e instalar unzip" -ForegroundColor Green
Write-Host "Comando:" -ForegroundColor Cyan
Write-Host "  ssh ${User}@${ServerIP}" -ForegroundColor White
Write-Host "`nDespués de conectar, ejecuta:" -ForegroundColor Cyan
Write-Host "  sudo apt-get install -y unzip" -ForegroundColor White
Write-Host "  exit" -ForegroundColor White
Read-Host "`nPresiona Enter cuando hayas completado este paso"

# Paso 2
Write-Host "`n[Paso 2/5] Descomprimir archivos" -ForegroundColor Green
Write-Host "Comando:" -ForegroundColor Cyan
Write-Host "  ssh ${User}@${ServerIP} 'cd $RemotePath && unzip -o mapa-farmacias.zip'" -ForegroundColor White
ssh "${User}@${ServerIP}" "cd $RemotePath && unzip -o mapa-farmacias.zip"
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Archivos descomprimidos" -ForegroundColor Green
}
Read-Host "`nPresiona Enter para continuar"

# Paso 3
Write-Host "`n[Paso 3/5] Configurar permisos" -ForegroundColor Green
ssh "${User}@${ServerIP}" "cd $RemotePath && chmod +x remote_setup.sh"
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Permisos configurados" -ForegroundColor Green
}
Read-Host "`nPresiona Enter para continuar"

# Paso 4
Write-Host "`n[Paso 4/5] Ejecutar instalación" -ForegroundColor Green
Write-Host "Esto puede tomar varios minutos..." -ForegroundColor Yellow
ssh -t "${User}@${ServerIP}" "cd $RemotePath && ./remote_setup.sh"
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Instalación completada" -ForegroundColor Green
}
Read-Host "`nPresiona Enter para continuar"

# Paso 5
Write-Host "`n[Paso 5/5] Verificar servicio" -ForegroundColor Green
ssh "${User}@${ServerIP}" "sudo systemctl status farmacias --no-pager -l | head -20"

Write-Host "`n=== Instalación Completada ===" -ForegroundColor Cyan
Write-Host "Aplicación disponible en: http://${ServerIP}:5000`n" -ForegroundColor Green
