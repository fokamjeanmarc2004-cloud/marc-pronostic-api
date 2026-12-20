# Apercu du site LOCAL sur un vrai telephone Android (meme Wi-Fi que le PC). Rien n'est publie : le site est servi depuis ce PC.
# Usage : clic droit sur le fichier > "Executer avec PowerShell"
# Arret : fermer la fenetre (Ctrl+C). Windows peut demander d'autoriser Python sur le reseau prive : cliquer "Autoriser".
$ici  = Split-Path -Parent $MyInvocation.MyCommand.Path
$site = Join-Path $ici "..\..\site"
$port = 8080
$ips = Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notlike "127.*" -and $_.IPAddress -notlike "169.254.*" -and $_.PrefixOrigin -ne "WellKnown" -and $_.InterfaceAlias -notmatch "Nord|VPN|TAP|TUN|Tailscale|vEthernet|VMware|VirtualBox|Loopback" }
Write-Host ""
Write-Host "Sur le telephone (meme Wi-Fi), ouvrez Chrome et tapez UNE de ces adresses :" -ForegroundColor Green
foreach ($i in $ips) { Write-Host ("    http://{0}:{1}/index.html    ({2})" -f $i.IPAddress, $port, $i.InterfaceAlias) -ForegroundColor Yellow }
Write-Host ""
Write-Host "Si le PC utilise un VPN (NordVPN...), mettez-le en pause : il peut bloquer l'acces depuis le telephone."
Write-Host "Pages a tester : index, pronostics, vip, code-promo-1xbet, 1xbet-promo-code, appli, shop"
Write-Host "Fermez cette fenetre quand vous avez fini : le site n'est plus accessible ensuite."
python (Join-Path $ici "serve_lan.py") $site $port
