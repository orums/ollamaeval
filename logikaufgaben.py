"""
logikaufgaben.py — Benchmark für Logik- und Reasoning-Aufgaben via OpenAI-API.

Schickt eine Liste von Aufgaben (verschiedene Schwierigkeitsstufen) an ein
GPT-Modell und speichert die Antworten in benchmark_results.json.

Hinweis: Verwendet die OpenAI-API, nicht Ollama. API-Key in der Datei eintragen.

Verwendung:
    uv run logikaufgaben.py
"""

import openai
import json

# Deine API-Konfiguration
client = openai.OpenAI(api_key="DEIN_API_KEY")

# Das JSON mit den Aufgaben (hier gekürzt, verwende deine vollständige Liste)
tasks = [
    {"difficulty": 1, "aufgabe": "Alice hat 3 Brüder und 2 Schwestern. Wie viele Schwestern hat jeder ihrer Brüder?", "antwort": "3"},
    {"difficulty": 5, "aufgabe": "Ein Schläger und ein Ball kosten 1,10 Euro. Der Schläger kostet 1 Euro mehr. Preis Ball?", "antwort": "0,05 Euro"}
]

def run_benchmark(task_list):
    results = []
    for t in task_list:
        print(f"Teste Schwierigkeit {t['difficulty']}: {t['aufgabe'][:50]}...")
        
        response = client.chat.completions.create(
            model="gpt-4o", # oder "gpt-3.5-turbo"
            messages=[
                {"role": "system", "content": "Antworte extrem kurz und präzise."},
                {"role": "user", "content": t['aufgabe']}
            ]
        )
        
        model_answer = response.choices[0].message.content
        results.append({
            "difficulty": t['difficulty'],
            "aufgabe": t['aufgabe'],
            "erwartet": t['antwort'],
            "modell_antwort": model_answer
        })

    return results

# Benchmark starten und speichern
benchmark_results = run_benchmark(tasks)
with open("benchmark_results.json", "w", encoding="utf-8") as f:
    json.dump(benchmark_results, f, indent=2, ensure_ascii=False)

print("Benchmark abgeschlossen. Ergebnisse in benchmark_results.json gespeichert.")
