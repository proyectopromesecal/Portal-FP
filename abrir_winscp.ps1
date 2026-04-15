# Script para abrir WinSCP con la sesión configurada
# Este script abre WinSCP y se conecta automáticamente al servidor

$ServerIP = "10.70.69.37"
$User = "mesahector"
$Password = "Farmacia123"

Write-Host "`n=== Abriendo WinSCP ===" -ForegroundColor Cyan

# Buscar WinSCP
$WinSCPPath = "C:\Program Files (x86)\WinSCP\WinSCP.exe"
$AlternativePaths = @(
    "C:\Program Files\WinSCP\WinSCP.exe",
    "$env:ProgramFiles\WinSCP\WinSCP.exe",
    "${env:ProgramFiles(x86)}\WinSCP\WinSCP.exe"
)

if (-not (Test-Path $WinSCPPath)) {
    foreach ($path in $AlternativePaths) {
        if (Test-Path $path) {
            $WinSCPPath = $path
            break
        }
    }
}

if (-not (Test-Path $WinSCPPath)) {
    Write-Host "`nWinSCP no esta instalado." -ForegroundColor Red
    Write-Host "`nOpciones:" -ForegroundColor Yellow
    Write-Host "1. Descarga WinSCP desde: https://winscp.net/eng/download.php" -ForegroundColor Cyan
    Write-Host "2. Instala y vuelve a ejecutar este script`n" -ForegroundColor Cyan
    
    # Preguntar si quiere abrir el navegador
    $response = Read-Host "Quieres abrir la pagina de descarga ahora? (S/N)"
    if ($response -eq "S" -or $response -eq "s") {
        Start-Process "https://winscp.net/eng/download.php"
    }
    exit 1
}

Write-Host "[OK] WinSCP encontrado: $WinSCPPath" -ForegroundColor Green

# Crear sesión temporal de WinSCP
Write-Host "`nAbriendo WinSCP con la configuracion del servidor..." -ForegroundColor Yellow
Write-Host "`nDatos de conexion:" -ForegroundColor Cyan
Write-Host "  Protocolo: SFTP"
Write-Host "  Host:      $ServerIP"
Write-Host "  Usuario:   $User"
Write-Host "  Password:  $Password"
Write-Host "`nDirectorio local:  C:\Temp\Mapa-Farmacias"
Write-Host "Directorio remoto: /home/$User/mapa-farmacias`n"

# Abrir WinSCP con la URL de sesión
$SessionURL = "sftp://${User}:${Password}@${ServerIP}"
Start-Process $WinSCPPath -ArgumentList $SessionURL

Write-Host "[OK] WinSCP abierto!" -ForegroundColor Green
Write-Host "`nInstrucciones rapidas:" -ForegroundColor Yellow
Write-Host "1. Panel IZQUIERDO = Tu PC (navega a C:\Temp\Mapa-Farmacias)"
Write-Host "2. Panel DERECHO = Servidor (navega a /home/mesahector/mapa-farmacias)"
Write-Host "3. ARRASTRA archivos del izquierdo al derecho para subirlos"
Write-Host "4. Presiona Ctrl+T para abrir terminal SSH"
Write-Host "`nPara mas detalles, lee: GUIA_WINSCP_MANUAL.md`n"
