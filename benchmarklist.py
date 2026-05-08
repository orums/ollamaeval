"""
benchmarklist.py — Einfacher Einzel-Server-Benchmark (Legacy).

Misst TPS für eine feste Modellliste auf einem konfigurierten Ollama-Server
und schreibt Ergebnisse in eine CSV-Datei.

Für den vollständigen Multi-Modell-Benchmark: uv run evaluator.py benchmark
"""

import requests
import json
import csv
import time
import os

# --- KONFIGURATION ---
localhost = "192.168.1.15"
OLLAMA_URL = f"http://{localhost}:11434/api/generate"
CSV_FILE = "ollama_benchmark_results.csv"
MODELS_TO_TEST = ["gemma3:12b", "llama3.2:latest", "qwen2.5-coder:32b"]
MODELS_TO_TEST = ["gemma4:267b", "nemotron-cascade-2:30b", "gemma4:31b"]
CONTEXT_SIZES = [2048, 4096, 8192] # Verschiedene Kontext-Fenster zum Testen
TEST_PROMPT = "Erkläre kurz die Vorteile der Strix Point Architektur für KI-Berechnungen."

def run_benchmark(model, context_size):
    payload = {
        "model": model,
        "prompt": TEST_PROMPT,
        "stream": False,
        "options": {
            "num_ctx": context_size,
            "temperature": 0.7
        }
    }

    print(f"Teste Modell: {model} | Kontext: {context_size}...", end="\r")
    
    try:
        start_time = time.time()
        response = requests.post(OLLAMA_URL, json=payload)
        end_time = time.time()
        
        if response.status_code == 200:
            data = response.json()
            
            # Ollama gibt Zeiten in Nanosekunden aus
            eval_count = data.get("eval_count", 0)
            eval_duration = data.get("eval_duration", 1) / 1e9 # in Sekunden
            tps = eval_count / eval_duration if eval_duration > 0 else 0
            
            return {
                "Timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "Model": model,
                "Context": context_size,
                "Tokens_Output": eval_count,
                "Duration_Sec": round(eval_duration, 2),
                "Tokens_per_Sec": round(tps, 2),
                "Total_Duration_Sec": round(end_time - start_time, 2)
            }
    except Exception as e:
        print(f"\nFehler bei {model}: {e}")
    return None

# --- MAIN ---
file_exists = os.path.isfile(CSV_FILE)

with open(CSV_FILE, mode='a', newline='', encoding='utf-8') as f:
    fieldnames = ["Timestamp", "Model", "Context", "Tokens_Output", "Duration_Sec", "Tokens_per_Sec", "Total_Duration_Sec"]
    writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=';')
    
    if not file_exists:
        writer.writeheader()

    for model in MODELS_TO_TEST:
        for ctx in CONTEXT_SIZES:
            result = run_benchmark(model, ctx)
            if result:
                writer.writerow(result)
                f.flush() # Sofort schreiben

print("\nBenchmark abgeschlossen! Ergebnisse in", CSV_FILE)
