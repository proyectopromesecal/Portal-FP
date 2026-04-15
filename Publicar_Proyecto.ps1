# Script de Publicacion - Version Final sin Errores
$IP = "10.70.69.37"
$User = "mesahector"
$Pass = "Farmacia123"
$Path = "/var/www/portal-farmacias"

Write-Host "🚀 INICIANDO PUBLICACION"

# 1. Comprimir
Write-Host "[1/4] Comprimiendo..."
if (Test-Path proyecto_final.zip) { Remove-Item proyecto_final.zip -Force }
Compress-Archive -Path backend, frontend, deployment, database, README.md, requirements.txt, .env.example -DestinationPath proyecto_final.zip -Force

# 2. Subir
Write-Host "[2/4] Subiendo..."
$target = $User + "@" + $IP + ":/home/" + $User + "/"
scp proyecto_final.zip deployment/remote_setup.sh $target

# 3. Instalar
Write-Host "[3/4] Instalando..."
# Usamos comillas simples para la cadena de comandos remotos para evitar que PowerShell interprete && o :
$remote_install = 'echo "' + $Pass + '" | sudo -S mkdir -p ' + $Path + '; ' +
'echo "' + $Pass + '" | sudo -S chown ' + ${User} + ':' + ${User} + ' ' + ${Path} + '; ' +
'mv /home/' + ${User} + '/proyecto_final.zip ' + ${Path} + '/; ' +
'mv /home/' + ${User} + '/remote_setup.sh ' + ${Path} + '/; ' +
'cd ' + ${Path} + ' && unzip -o proyecto_final.zip && chmod +x remote_setup.sh && echo "' + $Pass + '" | sudo -S ./remote_setup.sh'

$ssh_host = $User + "@" + $IP
ssh -t $ssh_host $remote_install

# 4. Verificar
Write-Host "[4/4] Verificando..."
ssh $ssh_host "sudo systemctl status farmacias --no-pager"

Write-Host "✨ PROCESO FINALIZADO"
Write-Host ("App en: http://" + $IP + ":5000")

if (Test-Path proyecto_final.zip) { Remove-Item proyecto_final.zip -Force }
