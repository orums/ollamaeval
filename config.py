"""
config.py — Zentrale Konfiguration für alle Evaluations-Skripte.

Erkennt automatisch ob das Skript auf dem Desktop (Windows) oder
dem Geekom A9 (Ubuntu/Linux) läuft und setzt die URLs entsprechend.
"""

import os
import socket
import sys

_hostname = socket.gethostname().upper()
_is_linux = sys.platform.startswith("linux") or _hostname == "GKOM"

if _is_linux:
    # Geekom A9: Ollama läuft lokal auf Standard-Port
    LOCAL_OLLAMA  = "http://127.0.0.1:11434"
    REMOTE_OLLAMA = "http://127.0.0.1:11434"   # identisch — kein separater Remote
    TARGET_OLLAMA = "http://127.0.0.1:11434"   # Ziel für Benchmarks + Downloads
    CSV_PREFIX    = _hostname  # benchmark.py verwendet Hostname → GKOM
else:
    # Desktop (Windows): lokales Ollama auf 11435, Geekom A9 auf 192.168.1.15:11434
    LOCAL_OLLAMA  = "http://127.0.0.1:11435"
    REMOTE_OLLAMA = "http://192.168.1.15:11434"
    TARGET_OLLAMA = "http://192.168.1.15:11434"
    CSV_PREFIX    = "192-168-1-15"

RESULTS_DIR  = "results"

CSV_MAIN     = os.path.join(RESULTS_DIR, f"{CSV_PREFIX}.csv")
CSV_ENRICHED = os.path.join(RESULTS_DIR, f"{CSV_PREFIX}_enriched.csv")

CONTEXT_SIZES     = [32768, 65536]
BENCHMARK_TIMEOUT = 240
API_TIMEOUT       = 240
