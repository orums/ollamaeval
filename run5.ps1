$port = 8080
$file = "run5.html"
$dir = $PSScriptRoot

$inUse = netstat -an | Select-String ":$port "
if (-not $inUse) {
    Start-Process python -ArgumentList "-m", "http.server", $port, "--directory", $dir -NoNewWindow
    Start-Sleep -Seconds 1
}

Start-Process "http://localhost:$port/$file"
