"""
benchmark.py — Multi-Server-Benchmark-Suite für Ollama.

Testet alle installierten Modelle auf jedem konfigurierten Server über mehrere
Kontextgrößen (CONTEXT_SIZES), misst Tokens/s, Ladezeit und Generierungszeit
und schreibt die Ergebnisse in eine serverbezogene CSV-Datei.

Verwendung:
    uv run benchmark.py

Server-Liste in der Konstante SERVERS am Anfang der Datei anpassen.
"""

import requests
import csv
import time
import os
import socket
import threading
from urllib.parse import urlparse
from config import BENCHMARK_TIMEOUT, RESULTS_DIR

# --- KONFIGURATION ---
SERVERS = [
    "http://192.168.1.15:11434",
    # "http://127.0.0.1:11435",
]

CONTEXT_SIZES = [2048, 8192, 16384]

TEST_PROMPT = "Schreibe eine technische Analyse über die Vorteile von Shared Memory Architekturen in modernen APUs."

print_lock = threading.Lock()


def get_hostname(base_url):
    """Ermittelt den Hostnamen der Ziel-IP via Reverse-DNS."""
    ip = urlparse(base_url).hostname
    try:
        name = socket.gethostbyaddr(ip)[0]
        return name.split(".")[0].upper()
    except socket.herror:
        return ip.replace(".", "-")


def get_installed_models(base_url):
    """Ruft die Liste der installierten Modelle vom Ollama-Server ab."""
    try:
        response = requests.get(f"{base_url}/api/tags", timeout=10)
        response.raise_for_status()
        models = [m["name"] for m in response.json().get("models", [])]
        return sorted(models)
    except requests.exceptions.ConnectionError:
        return None
    except Exception:
        return None


def run_benchmark(base_url, label, model, context_size, run_nr, total_runs):
    """Führt einen Benchmark-Lauf durch und gibt das Ergebnis zurück."""
    payload = {
        "model": model,
        "prompt": TEST_PROMPT,
        "stream": False,
        "options": {
            "num_ctx": context_size,
            "temperature": 0.0
        }
    }

    prefix = f"[{label:<14}]  {run_nr:>3}/{total_runs}  {model:<30}  {context_size:>6}"

    with print_lock:
        print(f"{prefix}  läuft ...")

    try:
        start_wall = time.time()
        response = requests.post(f"{base_url}/api/generate", json=payload, timeout=BENCHMARK_TIMEOUT)
        end_wall = time.time()

        if response.status_code == 200:
            data = response.json()
            eval_count    = data.get("eval_count", 0)
            eval_duration = data.get("eval_duration", 1) / 1e9
            load_duration = data.get("load_duration", 1) / 1e9
            tps = eval_count / eval_duration if eval_duration > 0 else 0

            with print_lock:
                print(f"{prefix}  {tps:>8.2f} T/s  {eval_count:>6} Tok  "
                      f"Laden: {load_duration:>5.1f}s  Gen: {eval_duration:>6.1f}s")

            return {
                "Timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "Model": model,
                "Context": context_size,
                "TPS": round(tps, 2),
                "Load_Time_Sec": round(load_duration, 2),
                "Generation_Time_Sec": round(eval_duration, 2),
                "Total_Wait_Time_Sec": round(end_wall - start_wall, 2),
                "Tokens_Generated": eval_count
            }
        else:
            with print_lock:
                print(f"{prefix}  FEHLER (HTTP {response.status_code})")
    except requests.exceptions.Timeout:
        with print_lock:
            print(f"{prefix}  FEHLER (Timeout nach 900s)")
    except Exception as e:
        with print_lock:
            print(f"{prefix}  FEHLER ({e})")

    return None


def benchmark_server(base_url):
    """Vollständiger Benchmark-Lauf für einen Server."""
    label = get_hostname(base_url)
    os.makedirs(RESULTS_DIR, exist_ok=True)
    csv_file = os.path.join(RESULTS_DIR, f"{label}.csv")

    with print_lock:
        print(f"\n[{label}] Verbinde mit {base_url} ...")

    models = get_installed_models(base_url)

    if models is None:
        with print_lock:
            print(f"[{label}] FEHLER: Keine Verbindung möglich — Server wird übersprungen.")
        return

    total_runs = len(models) * len(CONTEXT_SIZES)

    with print_lock:
        print(f"[{label}] {len(models)} Modelle  |  "
              f"{len(CONTEXT_SIZES)} Kontextgrößen  |  "
              f"{total_runs} Läufe  →  {csv_file}")

    results = []
    run_nr = 0

    file_exists = os.path.isfile(csv_file)
    with open(csv_file, mode='a', newline='', encoding='utf-8') as f:
        fieldnames = [
            "Timestamp", "Model", "Context", "TPS",
            "Load_Time_Sec", "Generation_Time_Sec",
            "Total_Wait_Time_Sec", "Tokens_Generated"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=';')
        if not file_exists:
            writer.writeheader()

        for model in models:
            for ctx in CONTEXT_SIZES:
                run_nr += 1
                result = run_benchmark(base_url, label, model, ctx, run_nr, total_runs)
                if result:
                    results.append(result)
                    writer.writerow(result)
                    f.flush()

    failed = total_runs - len(results)
    with print_lock:
        print(f"\n[{label}] === Zusammenfassung ===")
        if results:
            best  = max(results, key=lambda r: r["TPS"])
            worst = min(results, key=lambda r: r["TPS"])
            print(f"[{label}] Schnellstes:  {best['Model']:<30} @ {best['Context']:>6} CTX  →  {best['TPS']:>8.2f} Tok/s")
            print(f"[{label}] Langsamtes:   {worst['Model']:<30} @ {worst['Context']:>6} CTX  →  {worst['TPS']:>8.2f} Tok/s")
            print(f"[{label}] Fehlgeschlagen: {failed} von {total_runs} Läufen")
        else:
            print(f"[{label}] Keine erfolgreichen Läufe.")
        print(f"[{label}] Ergebnisse gespeichert in: {csv_file}")


def main():
    print("--- Ollama Benchmark-Suite ---")
    print(f"Server: {', '.join(SERVERS)}")

    threads = [threading.Thread(target=benchmark_server, args=(url,), daemon=True)
               for url in SERVERS]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print("\n--- Alle Server abgeschlossen ---")


if __name__ == "__main__":
    main()
    print('fertig')
