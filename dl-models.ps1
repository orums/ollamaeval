# Ollama Modell-Installer für RTX 2000 Ada Setup

# 1. Die Performance-Könige (Laufen komplett im 16GB VRAM)
Write-Host "Lade Performance-Modelle herunter..." -ForegroundColor Cyan
ollama pull llama3.1:8b
ollama pull mistral-small

# 2. Die Intelligenz-Monster (Nutzen deine 64GB RAM mit)
Write-Host "Lade große Modelle herunter (Hybrid-Modus)..." -ForegroundColor Magenta
ollama pull command-r
ollama pull llama3.1:70b

# 3. Spezialisten (Reasoning & Coding)
Write-Host "Lade Spezialisten herunter..." -ForegroundColor Yellow
ollama pull deepseek-r1:32b
ollama pull qwen2.5-coder:14b

Write-Host "Alle Downloads abgeschlossen!" -ForegroundColor Green
pause
