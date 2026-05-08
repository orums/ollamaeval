<#
.SYNOPSIS
    Code-Deploy und Ergebnis-Sync zwischen diesem Rechner und dem Geekom A9 (gkom).

.DESCRIPTION
    syncgkom.ps1 kopiert geänderte Python- und PowerShell-Skripte per SCP auf den
    Geekom A9 (gkom), und/oder holt die Benchmark- und Evaluationsergebnisse
    von dort zurück.

    Richtungen:
      Push  — lokale .py / .ps1 / pyproject.toml / uv.lock  →  gkom
      Pull  — gkom results/ollamawd_data.json + evaluation_report.md  →  lokal

    Ohne Flags wird beides ausgeführt (Push + Pull).

    Voraussetzung: SSH-Key-Authentifizierung für gfu@gkom muss eingerichtet sein,
    damit kein Passwort abgefragt wird.

.PARAMETER Push
    Nur Code auf den Geekom A9 deployen, keine Ergebnisse holen.

.PARAMETER Pull
    Nur Ergebnisse vom Geekom A9 holen, keinen Code deployen.

.PARAMETER Remote
    SSH-Ziel im Format user@host. Standard: gfu@gkom

.PARAMETER RemotePath
    Pfad zum Projektverzeichnis auf dem Geekom A9. Standard: ~/Projects/ollamawd

.EXAMPLE
    .\syncgkom.ps1
    Push und Pull in einem Schritt — der normale Workflow nach Codeänderungen.

.EXAMPLE
    .\syncgkom.ps1 -Push
    Nur Code deployen, z.B. bevor ein Benchmark-Lauf gestartet wird.

.EXAMPLE
    .\syncgkom.ps1 -Pull
    Nur Ergebnisse holen, z.B. nach einem abgeschlossenen Benchmark-Lauf.

.EXAMPLE
    .\syncgkom.ps1 -Remote gfu@192.168.1.15
    Verbindung über IP statt Hostname, falls DNS nicht auflöst.
#>
param(
    [switch]$Push,
    [switch]$Pull,
    [switch]$Help,
    [string]$Remote     = "gfu@gkom",
    [string]$RemotePath = "~/Projects/ollamawd"
)

if ($Help -or $Remote -in @("--help", "-h", "/?")) {
    Write-Host ""
    Write-Host "  syncgkom.ps1 — Code-Deploy und Ergebnis-Sync mit dem Geekom A9 (gkom)" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "  VERWENDUNG"
    Write-Host "    .\syncgkom.ps1 [-Push] [-Pull] [-Remote <user@host>] [-RemotePath <pfad>]"
    Write-Host ""
    Write-Host "  PARAMETER"
    Write-Host "    -Push          Lokale .py / .ps1 / pyproject.toml / uv.lock auf gkom deployen"
    Write-Host "    -Pull          results/ollamawd_data.json + evaluation_report.md von gkom holen"
    Write-Host "    (kein Flag)    Push und Pull in einem Schritt (Standard)"
    Write-Host "    -Remote        SSH-Ziel, Standard: gfu@gkom"
    Write-Host "    -RemotePath    Projektpfad auf gkom, Standard: ~/Projects/ollamawd"
    Write-Host ""
    Write-Host "  VORAUSSETZUNG"
    Write-Host "    SSH-Key-Auth fuer gfu@gkom muss eingerichtet sein (kein Passwort-Prompt)"
    Write-Host ""
    Write-Host "  BEISPIELE"
    Write-Host "    .\syncgkom.ps1                        Push + Pull (normaler Workflow)"
    Write-Host "    .\syncgkom.ps1 -Push                  nur Code deployen"
    Write-Host "    .\syncgkom.ps1 -Pull                  nur Ergebnisse holen"
    Write-Host "    .\syncgkom.ps1 -Remote gfu@192.168.1.15   per IP verbinden"
    Write-Host ""
    exit 0
}

# Ohne Flag: beides ausführen
if (-not $Push -and -not $Pull) { $Push = $true; $Pull = $true }

$local = $PSScriptRoot

# Alle .py-Dateien im Projektverzeichnis (nicht rekursiv — .venv wird ignoriert)
$pyFiles  = Get-ChildItem "$local\*.py"  -File | Select-Object -ExpandProperty Name

# Alle .ps1-Dateien ausser diesem Script selbst (syncgkom.ps1 gehört nur auf den Desktop)
$ps1Files = Get-ChildItem "$local\*.ps1" -File | Select-Object -ExpandProperty Name |
            Where-Object { $_ -ne "syncgkom.ps1" }

function Write-Step([string]$msg) {
    Write-Host ""
    Write-Host "  $msg" -ForegroundColor Cyan
}

function Invoke-Scp([string]$src, [string]$dst) {
    scp -q $src $dst
    if ($LASTEXITCODE -ne 0) {
        Write-Host "    FEHLER: scp $src -> $dst" -ForegroundColor Red
    }
}

# ---------------------------------------------------------------------------
# Push: Code → gkom
# Kopiert alle Python- und PowerShell-Skripte sowie die uv-Projektdateien.
# Das Zielverzeichnis wird bei Bedarf angelegt.
# ---------------------------------------------------------------------------
if ($Push) {
    Write-Step "Push: Code → ${Remote}:${RemotePath}"

    # Zielverzeichnis auf gkom anlegen falls nicht vorhanden
    ssh -q $Remote "mkdir -p $RemotePath"

    foreach ($f in $pyFiles) {
        Write-Host "    $f" -ForegroundColor DarkGray
        Invoke-Scp "$local\$f" "${Remote}:${RemotePath}/$f"
    }
    foreach ($f in $ps1Files) {
        Write-Host "    $f" -ForegroundColor DarkGray
        Invoke-Scp "$local\$f" "${Remote}:${RemotePath}/$f"
    }

    # Abhängigkeitsdefinition und Lock-Datei für uv sync auf gkom
    foreach ($f in @("pyproject.toml", "uv.lock")) {
        if (Test-Path "$local\$f") {
            Write-Host "    $f" -ForegroundColor DarkGray
            Invoke-Scp "$local\$f" "${Remote}:${RemotePath}/$f"
        }
    }

    Write-Host "  Push fertig." -ForegroundColor Green
}

# ---------------------------------------------------------------------------
# Pull: Results ← gkom
# Holt die JSON-Datenbank und den Markdown-Bericht aus dem results/-Ordner.
# Lokales results/-Verzeichnis wird bei Bedarf angelegt.
# ---------------------------------------------------------------------------
if ($Pull) {
    Write-Step "Pull: Results ← ${Remote}:${RemotePath}/results"

    $localResults = "$local\results"
    if (-not (Test-Path $localResults)) { New-Item -ItemType Directory $localResults | Out-Null }

    foreach ($f in @("ollamawd_data.json", "evaluation_report.md")) {
        Write-Host "    results/$f" -ForegroundColor DarkGray
        Invoke-Scp "${Remote}:${RemotePath}/results/$f" "$localResults\$f"
    }

    Write-Host "  Pull fertig." -ForegroundColor Green
}

Write-Host ""
