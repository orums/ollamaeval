echo Starte update alle ollama modelle
$models = ollama list | Select-Object -Skip 1 | ForEach-Object { ($_ -split '\s+')[0] }; foreach ($model in $models) { Write-Output "Updating model: $model"; ollama pull $model; Write-Output "--" }
echo Update completed
