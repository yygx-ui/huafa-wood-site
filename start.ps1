$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $project

$lanIp = Get-NetIPAddress -AddressFamily IPv4 |
    Where-Object {
        $_.IPAddress -notlike "127.*" -and
        $_.IPAddress -notlike "169.254.*" -and
        $_.InterfaceAlias -notlike "vEthernet*"
    } |
    Select-Object -First 1 -ExpandProperty IPAddress

if ($lanIp) {
    Write-Host "Computer:  http://127.0.0.1:8000/zh/" -ForegroundColor Cyan
    Write-Host "Mobile:    http://${lanIp}:8000/zh/" -ForegroundColor Green
    Write-Host "Keep this window open while using the site." -ForegroundColor Yellow
}

& ".\.venv\Scripts\python.exe" -c "from waitress import serve; from app import app; serve(app, host='0.0.0.0', port=8000, threads=8)"
