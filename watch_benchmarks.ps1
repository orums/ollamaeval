param([int]$IntervalSec = 30)

$remote = "gfu@gkom:~/Projects/ollamawd/results/ollamawd_data.json"
$local  = "$env:TEMP\ollamawd_data_live.json"

function Format-Ctx([int]$ctx) {
    if ($ctx -ge 1024) { "$([int]($ctx / 1024))K" } else { "$ctx" }
}

function Get-TpsClass([double]$tps) {
    if     ($tps -ge 50) { "Ultra" }
    elseif ($tps -ge 30) { "Snappy" }
    elseif ($tps -ge 15) { "Fast" }
    elseif ($tps -ge  5) { "Comfortable" }
    else                 { "Slow" }
}

function Get-TpsColor([double]$tps) {
    if     ($tps -ge 50) { "Magenta" }
    elseif ($tps -ge 30) { "Green" }
    elseif ($tps -ge 15) { "Cyan" }
    elseif ($tps -ge  5) { "Yellow" }
    else                 { "Red" }
}

function Write-Row($cols, $widths, $colors) {
    for ($i = 0; $i -lt $cols.Count; $i++) {
        $val = $cols[$i].PadRight($widths[$i]).Substring(0, $widths[$i])
        $fg  = if ($colors -and $colors[$i]) { $colors[$i] } else { "White" }
        Write-Host " $val " -NoNewline -ForegroundColor $fg
    }
    Write-Host ""
}

function Write-Separator($widths) {
    $line = ($widths | ForEach-Object { "-" * ($_ + 2) }) -join "+"
    Write-Host "+$line+" -ForegroundColor DarkGray
}

while ($true) {
    Clear-Host
    scp -q $remote $local 2>$null

    if (-not (Test-Path $local)) {
        Write-Host "Kann JSON nicht laden." -ForegroundColor Red
    } else {
        $db         = Get-Content $local -Raw | ConvertFrom-Json
        $modelCount = $db.models.PSObject.Properties.Name.Count
        $bmCount    = $db.benchmarks.Count
        $updated    = $db.meta.updated

        Write-Host ""
        Write-Host "  ollamawd — Geekom A9   Stand: $updated   Modelle: $modelCount   Benchmarks: $bmCount" -ForegroundColor Cyan
        Write-Host ""

        # --- Fortschrittsübersicht ---
        # Nur Kontextgrössen des aktuellen Hosts (höchste zwei = Geekom-Run)
        $allCtx      = $db.benchmarks | ForEach-Object { $_.context } | Sort-Object -Unique
        $ctxSizes    = if ($allCtx.Count -gt 2) { $allCtx | Select-Object -Last 2 } else { $allCtx }
        $ctxLabels   = $ctxSizes | ForEach-Object { Format-Ctx $_ }
        $doneMap     = @{}
        $db.benchmarks | ForEach-Object { $doneMap["$($_.model)|$($_.context)"] = $true }

        # Aktuell laufendes Modell = neuester Benchmark-Eintrag dessen Modell noch nicht alle Ctx hat
        $latestModel = ($db.benchmarks | Sort-Object timestamp -Descending | Select-Object -First 1).model
        $latestDone  = ($ctxSizes | ForEach-Object { $doneMap["$latestModel|$_"] }) -notcontains $false
        $runningModel = if (-not $latestDone) { $latestModel } else { $null }

        $modelEntries = $db.models.PSObject.Properties | Sort-Object Name
        $progWidths   = @(26) + (@(5) * $ctxSizes.Count) + @(8)
        $progHeaders  = @("Modell") + $ctxLabels + @("Status")
        Write-Separator $progWidths
        Write-Row $progHeaders $progWidths $null
        Write-Separator $progWidths

        foreach ($entry in $modelEntries) {
            $m          = $entry.Name
            $excluded   = $entry.Value.status -eq "excluded"
            $isRunning  = $m -eq $runningModel

            $checks  = $ctxSizes | ForEach-Object { if ($doneMap["$m|$_"]) { "OK" } else { "..." } }
            $allDone = ($checks | Where-Object { $_ -ne "OK" }).Count -eq 0

            if ($excluded) {
                $summary    = "excl."
                $rowColor   = "DarkGray"
                $checkColors = $ctxSizes | ForEach-Object { "DarkGray" }
                $statColor  = "DarkGray"
            } elseif ($isRunning) {
                $summary    = ">> lauft"
                $rowColor   = "White"
                $checkColors = $checks | ForEach-Object { if ($_ -eq "OK") { "Green" } else { "Cyan" } }
                $statColor  = "Cyan"
            } else {
                $summary    = if ($allDone) { "fertig" } else { "lauft" }
                $rowColor   = if ($allDone) { "White" } else { "White" }
                $checkColors = $checks | ForEach-Object { if ($_ -eq "OK") { "Green" } else { "DarkGray" } }
                $statColor  = if ($allDone) { "Green" } else { "Yellow" }
            }

            $cols   = @($m) + $checks + @($summary)
            $colors = @($rowColor) + $checkColors + @($statColor)
            Write-Row $cols $progWidths $colors
        }
        Write-Separator $progWidths

        Write-Host ""

        # --- Benchmark-Log (neueste zuerst) ---
        $logHeaders = @("Datum/Zeit",  "Modell",               "Ctx",  "TPS",  "Klasse",     "Load",  "Gen",    "Tok",  "St")
        $logWidths  = @( 19,            24,                     5,      6,      13,            6,       7,        5,      2)

        Write-Separator $logWidths
        Write-Row $logHeaders $logWidths $null
        Write-Separator $logWidths

        $db.benchmarks |
            Sort-Object timestamp -Descending |
            Select-Object -First 40 |
            ForEach-Object {
                $tps     = [math]::Round($_.tps, 1)
                $class   = Get-TpsClass $tps
                $color   = Get-TpsColor $tps
                $stColor = if ($_.status -eq "ok") { "Green" } else { "Red" }
                $cols = @(
                    $_.timestamp,
                    $_.model,
                    (Format-Ctx $_.context),
                    "$tps",
                    $class,
                    "$([math]::Round($_.load_time_sec, 1))s",
                    "$([math]::Round($_.generation_time_sec, 1))s",
                    "$($_.tokens_generated)",
                    $_.status
                )
                $colors = @("DarkGray", "White", "DarkGray", $color, $color, "DarkGray", "DarkGray", "DarkGray", $stColor)
                Write-Row $cols $logWidths $colors
            }

        Write-Separator $logWidths
    }

    Write-Host ""
    Write-Host "  Aktualisierung in $IntervalSec s — Ctrl+C zum Beenden" -ForegroundColor DarkGray
    Start-Sleep $IntervalSec
}
