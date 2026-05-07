# ollamawd — Anleitung

## Übersicht

Dieses Toolkit bewertet lokal installierte Ollama-Modelle auf dem **Geekom A9** (Ubuntu, `192.168.1.15`, Hostname `gkom`) und erstellt einen Bericht mit den besten Modellen je Kategorie und Geschwindigkeitsklasse.

**Zwei Betriebsmodi:**
- **Vom Desktop (Windows)** — steuert den Geekom A9 remote über die Ollama-API
- **Direkt auf dem Geekom A9 (Ubuntu)** — läuft lokal, empfohlen für Benchmarks

`config.py` erkennt den Rechner automatisch anhand des Hostnamens (`GKOM` → lokal, sonst Desktop).

**Hardware Geekom A9:**
- AMD Ryzen AI 9 HX 370, 24 Kerne
- 30 GB RAM, 32 GB VRAM (Radeon 890M, integriert)
- Ollama läuft mit **GPU-Beschleunigung** (ROCm, `gfx1101`)

---

## Schnellstart

### Vom Desktop (Windows)

```powershell
cd c:\Users\annet\Dokumente\GitHub\ollamawd

# Nur Auswertung der vorhandenen CSV (~1 Min.)
uv run enrich_models.py
uv run evaluate_models.py
uv run report.py

# Kompletter Durchlauf (stundenlang, alle Schritte automatisch)
uv run run_all.py
```

### Auf dem Geekom A9 (Ubuntu)

```bash
ssh gfu@192.168.1.15
cd ~/Projects/ollamawd

# Nur Auswertung
~/.local/bin/uv run report.py

# Kompletter Durchlauf im Hintergrund (Terminal kann geschlossen werden)
nohup ~/.local/bin/uv run run_all.py > run_all.log 2>&1 &
```

---

## Log verfolgen

```bash
ssh gfu@192.168.1.15

# run_all.py Log live verfolgen (Ctrl+C beendet nur tail, Prozess läuft weiter)
tail -f ~/Projects/ollamawd/run_all.log

# Benchmark-Log verfolgen
tail -f ~/Projects/ollamawd/benchmark_gpu.log

# Prüfen ob ein Prozess noch läuft
ps aux | grep -E 'run_all|benchmark'

# GPU-Auslastung und geladene Modelle prüfen
ollama ps
cat /sys/class/drm/card0/device/mem_info_vram_used
```

---

## CSV-Dateien

| Datei | Erstellt von | Inhalt |
|---|---|---|
| `192-168-1-15.csv` | Desktop → benchmark.py | Messwerte vom Desktop aus |
| `GKOM.csv` | Geekom A9 → benchmark.py | Messwerte lokal auf dem A9 (GPU) |
| `192-168-1-15_enriched.csv` oder `GKOM_enriched.csv` | enrich_models.py | Angereicherte CSV mit Metadaten |

Der Dateiname richtet sich nach dem Hostnamen des aufrufenden Rechners. Auf dem Geekom A9 heisst die CSV `GKOM.csv`.

---

## Ablauf von `run_all.py`

| Schritt | Was passiert | Dauer (GPU) |
|---|---|---|
| 1 | Metadaten ergänzen (`enrich_models.py`) | ~1 Min. |
| 2 | Fehlende Benchmarks nachholen | ~2–5 Min. pro Modell |
| 3 | Auswertung + Scoring (`evaluate_models.py`) | <1 Min. |
| 4 | Löschvorschläge ausgeben (`suggest_deletions.py`) | <1 Min. |
| 5 | Neue Modelle suchen (`find_new_models.py`) | ~1 Min. |
| 6 | Neue Modelle herunterladen (`download_models.py`) | 30–120 Min. je nach Netz |
| 7 | Neue Modelle benchmarken | ~2–5 Min. pro Modell |
| 8 | Finale Auswertung + Bericht (`report.py`) | <1 Min. |

**Gesamtdauer mit GPU:** 1–3 Stunden (vorher ohne GPU: 3–8 Stunden).

---

## Einzelne Skripte

### `enrich_models.py` — Metadaten ergänzen

Liest die Benchmark-CSV und ergänzt HumanEval, MMLU, VRAM-Schätzung, Quantisierung etc.

```bash
uv run enrich_models.py
# Ausgabe: GKOM_enriched.csv (auf A9) / 192-168-1-15_enriched.csv (Desktop)
```

Quellen:
- Lokales Ollama (`/api/show`) — Quantisierung, Parameterzahl
- Remote Ollama auf Geekom A9 — installierte Modellliste (nur vom Desktop)
- Eingebettete Lookup-Tabelle — HumanEval, MMLU, Multilingual-Flag

### `evaluate_models.py` — Scoring und Auswertungsmatrix

Berechnet Score je Modell und erstellt die Matrix **Kategorie × TPS-Klasse**.

```bash
uv run evaluate_models.py
# Ausgabe: evaluation_results.json + Konsolenausgabe
```

**Kategorien:** Coding, Allgemein, Multilingual, Effizienz

**Geschwindigkeitsklassen:**

| Klasse | TPS | Einsatz |
|---|---|---|
| Comfortable | 5–15 | Lange Texte, Batch |
| Fast | 15–30 | Interaktiver Chat |
| Snappy | 30–50 | Echtzeit, kurze Abfragen |
| Ultra | > 50 | Kleinmodelle |

**Score-Formel:**
```
Score = 0.90 × Qualität + 0.10 × (1 - Ladezeit_norm)
```
Qualität = HumanEval (Coding) oder MMLU (Allgemein/Multilingual), normiert 0–1.
Modelle unter 5 TPS werden ausgeschlossen.

### `suggest_deletions.py` — Löschvorschläge

Findet Modelle die von einem anderen in **beiden** Dimensionen (TPS und Qualität) übertroffen werden (Pareto-Dominanz). Löscht nichts automatisch.

```bash
uv run suggest_deletions.py
# Gibt ollama rm-Befehle zur manuellen Ausführung aus
```

### `find_new_models.py` — Neue Kandidaten suchen

Vergleicht installierte Modelle mit einer Kandidatenliste und zeigt was noch fehlt.

```bash
uv run find_new_models.py
```

**Kandidatenliste** (eingebettet in `find_new_models.py`, bei Bedarf erweiterbar):

| Modell | Prio | Erw. Klasse | Stärke |
|---|---|---|---|
| `qwen3:32b` | Hoch | Comfortable | Coding + Multilingual |
| `qwen3:14b` | Hoch | Fast | Allrounder |
| `phi4:latest` | Hoch | Fast | Effizient, Multilingual |
| `mistral-small3.2:24b` | Hoch | Fast | Deutsch/Multilingual |
| `gemma3:27b` | Mittel | Comfortable | Allgemein |
| `qwen3:8b` | Mittel | Snappy | Schnell + solide |
| `deepseek-r1:14b` | Mittel | Fast | Reasoning/Coding |
| `llama3.3:70b` | Optional | Comfortable/Slow | Stärkste Llama-Gen |

Neuen Kandidaten hinzufügen: `CANDIDATES`-Liste in `find_new_models.py` ergänzen.

### `download_models.py` — Modelle herunterladen

Lädt alle Kandidaten mit Priorität 1 und 2 automatisch auf den Ziel-Ollama-Server.

```bash
uv run download_models.py
# Prio 1+2 werden geladen, Prio 3 nur geloggt
```

### `report.py` — Abschlussbericht erstellen

```bash
uv run report.py
# Ausgabe: evaluation_report.md
```

---

## Auswertungsbericht lesen (`evaluation_report.md`)

1. **Zusammenfassung** — Modellanzahl, Kontextgrößen, Ausschlüsse
2. **Auswertungsmatrix** — bestes Modell je Kategorie × TPS-Klasse
3. **Ranglisten** — alle Modelle sortiert nach Score, je Kategorie
4. **Top-Empfehlungen** — bestes Modell je Kategorie über alle Klassen
5. **TPS nach Kontextgrösse** — wie stark bricht TPS bei großem Kontext ein
6. **Löschvorschläge** — dominierte Modelle mit `ollama rm`-Befehlen
7. **Download-Empfehlungen** — neue Kandidaten mit Begründung
8. **Vollständige Modellliste** — TPS, Klasse, VRAM, Params, Quantisierung

---

## Konfiguration (`config.py`)

Wird automatisch je nach Rechner gesetzt:

| Einstellung | Desktop (Windows) | Geekom A9 (Ubuntu/gkom) |
|---|---|---|
| `LOCAL_OLLAMA` | `127.0.0.1:11435` | `127.0.0.1:11434` |
| `TARGET_OLLAMA` | `192.168.1.15:11434` | `127.0.0.1:11434` |
| `CSV_PREFIX` | `192-168-1-15` | `GKOM` |
| `CONTEXT_SIZES` | `[2048, 8192, 16384]` | `[2048, 8192, 16384]` |
| `BENCHMARK_TIMEOUT` | 300s | 300s |

Kontextgrößen anpassen für schnelleren Durchlauf:
```python
# config.py
CONTEXT_SIZES = [2048, 8192]
```

---

## GPU-Konfiguration (Geekom A9)

Die Radeon 890M läuft mit ROCm-Beschleunigung. Konfiguration in:
```
/etc/systemd/system/ollama.service.d/override.conf
```

Aktueller Inhalt:
```ini
[Service]
Environment="HSA_OVERRIDE_GFX_VERSION=11.0.1"
Environment="OLLAMA_LLM_LIBRARY=rocm"
Environment="OLLAMA_HOST=0.0.0.0"
Environment="OLLAMA_KEEP_ALIVE=-1"
Environment="OLLAMA_MAX_LOADED_MODELS=3"
Environment="OLLAMA_NUM_PARALLEL=2"
```

| Einstellung | Bedeutung |
|---|---|
| `HSA_OVERRIDE_GFX_VERSION=11.0.1` | Radeon 890M als gfx1101 erkennbar machen |
| `OLLAMA_KEEP_ALIVE=-1` | Modelle bleiben dauerhaft im VRAM geladen |
| `OLLAMA_MAX_LOADED_MODELS=3` | Bis zu 3 Modelle gleichzeitig im VRAM |
| `OLLAMA_NUM_PARALLEL=2` | 2 parallele Anfragen pro Modell |

GPU-Status prüfen:
```bash
ollama ps                   # zeigt PROCESSOR=100% GPU wenn aktiv
cat /sys/class/drm/card0/device/mem_info_vram_used   # VRAM-Nutzung in Bytes
```

Änderungen anwenden:
```bash
sudo systemctl daemon-reload && sudo systemctl restart ollama
```

---

## Lookup-Tabelle erweitern (`enrich_models.py`)

Wenn ein neues Modell im Bericht `Score = 0.000` zeigt, fehlt es in der `MODEL_META`-Tabelle. Eintrag hinzufügen:

```python
"meinmodell:7b": {
    "Params_B": 7,
    "Context_Max": 128000,
    "HumanEval": 80,
    "MMLU": 75,
    "Multilingual": True,
    "Notes": "Dense, Hersteller"
},
```

Benchmark-Scores finden auf:
- https://ollama.com/library/MODELLNAME
- https://huggingface.co/MODELLNAME
- https://openllm-leaderboard.hf.space

---

## Ergebnisse vom Geekom A9 auf den Desktop kopieren

```powershell
scp gfu@192.168.1.15:~/Projects/ollamawd/evaluation_report.md "c:\Users\annet\Dokumente\GitHub\ollamawd\"
scp gfu@192.168.1.15:~/Projects/ollamawd/GKOM.csv "c:\Users\annet\Dokumente\GitHub\ollamawd\"
scp gfu@192.168.1.15:~/Projects/ollamawd/GKOM_enriched.csv "c:\Users\annet\Dokumente\GitHub\ollamawd\"
```

---

## Modelle manuell löschen

```bash
# Auf dem Geekom A9:
ssh gfu@192.168.1.15
ollama rm modellname:tag
```

Oder remote vom Desktop via Ollama API:
```powershell
Invoke-RestMethod -Method Delete -Uri "http://192.168.1.15:11434/api/delete" -Body '{"name":"modellname:tag"}' -ContentType "application/json"
```
