# ollamawd — Anleitung

## Übersicht

Dieses Toolkit bewertet lokal installierte Ollama-Modelle auf dem **Geekom A9** (Ubuntu, `192.168.1.15`, Hostname `gkom`) und erstellt einen Bericht mit den besten Modellen je Kategorie und Geschwindigkeitsklasse.

**Zwei Betriebsmodi:**
- **Vom Desktop (Windows)** — steuert den Geekom A9 remote über die Ollama-API
- **Direkt auf dem Geekom A9 (Ubuntu)** — läuft lokal, empfohlen für Benchmarks

`config.py` erkennt den Rechner automatisch anhand des Hostnamens (`GKOM` → lokal, sonst Desktop).

**Hardware Geekom A9:**
- AMD Ryzen AI 9 HX 370, 24 Kerne
- 64 GB RAM gesamt, davon 16 GB System-RAM + 48 GB VRAM (Radeon 890M, integriert)
- Ollama läuft mit **GPU-Beschleunigung** (ROCm, `gfx1101`)

---

## Dateistruktur

| Datei | Rolle |
| --- | --- |
| `evaluator.py` | Zentrale Klasse `OllamaEvaluator` — alle Funktionen |
| `run_all.py` | Einstiegspunkt für den vollständigen Durchlauf |
| `config.py` | Automatische Host-Erkennung, URLs, Kontextgrössen |
| `ollamawd_data.json` | Zentrale Datenbank (JSON, nicht im Git) |
| `evaluation_report.md` | Bericht (wird automatisch erzeugt) |

---

## Schnellstart

### Auf dem Geekom A9 (Ubuntu) — empfohlen

```bash
ssh gfu@gkom
cd ~/Projects/ollamawd

# Kompletter Durchlauf im Hintergrund (Terminal kann danach geschlossen werden)
nohup ~/.local/bin/uv run run_all.py > run_all.log 2>&1 &

# Log verfolgen
tail -f ~/Projects/ollamawd/run_all.log
```

### Vom Desktop (Windows)

```powershell
cd c:\Users\annet\Dokumente\GitHub\ollamawd

# Kompletter Durchlauf
uv run run_all.py

# Nur Bericht neu erstellen
uv run evaluator.py report
```

---

## Log verfolgen

```bash
ssh gfu@gkom

# run_all.py Log live verfolgen (Ctrl+C beendet nur tail, Prozess läuft weiter)
tail -f ~/Projects/ollamawd/run_all.log

# Prüfen ob ein Prozess noch läuft
ps aux | grep -E 'run_all|evaluator'

# GPU-Auslastung und geladene Modelle prüfen
ollama ps
cat /sys/class/drm/card0/device/mem_info_vram_used
```

---

## Einzelne Schritte aufrufen

```bash
# Metadaten aus Ollama-API + Lookup ergänzen
uv run evaluator.py enrich

# Fehlende Benchmarks nachholen
uv run evaluator.py benchmark

# Qualitätstests (Reasoning, Deutsch, Coding)
uv run evaluator.py quality

# Scoring + Auswertungsmatrix
uv run evaluator.py evaluate

# Bericht erzeugen (evaluation_report.md)
uv run evaluator.py report

# Löschvorschläge ausgeben
uv run evaluator.py suggest

# Neue Kandidaten anzeigen
uv run evaluator.py candidates

# Neue Modelle herunterladen (Prio 1+2)
uv run evaluator.py download

# Modell dauerhaft ausschliessen (wird nicht mehr vorgeschlagen)
uv run evaluator.py exclude MODELLNAME "Begründung"

# CSV-Datei importieren (Migration)
uv run evaluator.py import DATEI.csv
```

---

## Ablauf von `run_all.py`

| Schritt | Was passiert | Dauer (GPU) |
|---|---|---|
| 1 | CSV-Migration (nur beim ersten Start) | < 1 Min. |
| 2 | Metadaten ergänzen | ~ 1 Min. |
| 3 | Fehlende Benchmarks nachholen | ~ 2–8 Min. pro Modell |
| 4 | Scoring + Auswertungsmatrix | < 1 Min. |
| 5 | Löschvorschläge ausgeben | < 1 Min. |
| 6 | Neue Kandidaten suchen | < 1 Min. |
| 7 | Neue Modelle herunterladen (Prio 1+2) | 30–120 Min. je nach Netz |
| 8 | Neue Modelle benchmarken | ~ 2–8 Min. pro Modell |
| 9 | Qualitätstests (Reasoning, Deutsch, Coding) | ~ 5 Min. pro Modell |
| 10 | Abschlussbericht schreiben | < 1 Min. |

**Gesamtdauer mit GPU:** 1–4 Stunden.

---

## Datenbank (`ollamawd_data.json`)

Die JSON-Datenbank speichert alle Messwerte und Modell-Metadaten persistent. Modelle behalten ihren Status auch wenn sie gelöscht werden — ausgeschlossene Modelle werden nie wieder vorgeschlagen.

### Modell-Lifecycle

```
untested → smoke_test → benchmarked → quality_tested → active / excluded
```

| Status | Bedeutung |
|---|---|
| `untested` | Neu installiert, noch nichts geprüft |
| `smoke_test` | Kurzer Lauftest bestanden |
| `benchmarked` | TPS-Messungen für alle Kontextgrössen abgeschlossen |
| `quality_tested` | Qualitätstests (Deutsch, Reasoning, Coding) abgeschlossen |
| `active` | Vollständig bewertet, produktiv nutzbar |
| `excluded` | Dauerhaft ausgeschlossen, wird nie wieder vorgeschlagen |

### Modell dauerhaft ausschliessen

```bash
uv run evaluator.py exclude gemma3:27b "dominiert durch gemma4"
```

---

## Auswertung

### Geschwindigkeitsklassen

| Klasse | TPS | Einsatz |
|---|---|---|
| Comfortable | 5–15 | Lange Texte, Batch |
| Fast | 15–30 | Interaktiver Chat |
| Snappy | 30–50 | Echtzeit, kurze Abfragen |
| Ultra | > 50 | Kleinmodelle |

Modelle unter 5 TPS werden vom Scoring ausgeschlossen.

### Kategorien

| Kategorie | Metrik |
|---|---|
| Coding | HumanEval (%) |
| Allgemein / Chat | MMLU (%) |
| Multilingual | MMLU (%) + Multilingual-Bonus |
| Effizienz | Score / VRAM_GB |

### Score-Formel

```text
Score = 0.90 × Qualität + 0.10 × (1 - Ladezeit_norm)
```

Kontextgrössen: `[32768, 65536]`  
Benchmark-Timeout: 240s pro Messung

---

## Qualitätstests

Pro Modell werden 11 Tests in drei Kategorien ausgeführt:

| Kategorie | Tests | Prüfung |
|---|---|---|
| Reasoning (5) | Mathe, Logik, Schlussfolgerung | Antwort enthält korrekte Zahl/Wort |
| Deutsch (3) | Grammatik, Zusammenfassung, Sprachkenntnis | Schlüsselwort vorhanden / Mindestlänge |
| Coding (3) | Funktionsschreiben, Python-Output | Code/Ergebnis korrekt |

Score pro Modell: `bestandene_Tests / 11` → 0.0–1.0

---

## Auswertungsbericht lesen (`evaluation_report.md`)

1. **Zusammenfassung** — Modellanzahl, Kontextgrössen, Ausschlüsse
2. **Geschwindigkeitsklassen** — Übersichtstabelle
3. **Auswertungsmatrix** — bestes Modell je Kategorie × TPS-Klasse
4. **Ranglisten** — alle Modelle sortiert nach Score, je Kategorie
5. **Top-Empfehlungen** — bestes Modell je Kategorie über alle Klassen
6. **TPS nach Kontextgrösse** — wie stark bricht TPS bei grossem Kontext ein
7. **Qualitätstests** — Reasoning / Deutsch / Coding Ergebnisse
8. **Löschvorschläge** — dominierte Modelle mit `ollama rm`-Befehlen
9. **Download-Empfehlungen** — neue Kandidaten mit Begründung
10. **Vollständige Modellliste** — TPS, Klasse, VRAM, Params, Quantisierung

---

## Konfiguration (`config.py`)

| Einstellung | Desktop (Windows) | Geekom A9 (Ubuntu/gkom) |
|---|---|---|
| `LOCAL_OLLAMA` | `127.0.0.1:11435` | `127.0.0.1:11434` |
| `TARGET_OLLAMA` | `192.168.1.15:11434` | `127.0.0.1:11434` |
| `CONTEXT_SIZES` | `[32768, 65536]` | `[32768, 65536]` |
| `BENCHMARK_TIMEOUT` | 240s | 240s |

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

## Lookup-Tabelle erweitern (`evaluator.py`)

Wenn ein neues Modell im Bericht `Score = 0.000` oder `—` zeigt, fehlt es in der `MODEL_META`-Tabelle in `evaluator.py`. Eintrag hinzufügen:

```python
"meinmodell:7b": {
    "params_b": 7,
    "context_max": 128000,
    "human_eval": 80,
    "mmlu": 75,
    "multilingual": True,
    "notes": "Dense, Hersteller"
},
```

Benchmark-Scores finden auf:
- https://ollama.com/library/MODELLNAME
- https://huggingface.co/MODELLNAME
- https://openllm-leaderboard.hf.space

---

## Neue Kandidaten verwalten (`evaluator.py`)

Die `CANDIDATES`-Liste in `evaluator.py` enthält Modelle die beim nächsten Durchlauf heruntergeladen werden sollen (Prio 1+2). Neuen Eintrag hinzufügen:

```python
{"tag": "modellname:tag", "priority": 1,
 "expected_class": "Fast (15-30 TPS)",
 "categories": ["Coding", "Allgemein"],
 "reason": "Warum dieses Modell interessant ist"},
```

Prioritäten: 1 = Hoch (wird geladen), 2 = Mittel (wird geladen), 3 = Optional (nur angezeigt).

---

## Ergebnisse vom Geekom A9 auf den Desktop kopieren

```powershell
scp gfu@gkom:~/Projects/ollamawd/evaluation_report.md "c:\Users\annet\Dokumente\GitHub\ollamawd\"
scp gfu@gkom:~/Projects/ollamawd/ollamawd_data.json "c:\Users\annet\Dokumente\GitHub\ollamawd\"
```

---

## Benchmark-Fortschritt live beobachten (`watch_benchmarks.ps1`)

Zeigt den aktuellen Stand der `ollamawd_data.json` vom Geekom A9 in einer farbigen Tabelle an — Fortschrittsübersicht pro Modell/Kontext und Log der letzten 40 Benchmarks. Aktualisiert sich alle 30 Sekunden automatisch.

```powershell
# Standard: alle 30 Sekunden
.\watch_benchmarks.ps1

# Kürzeres Intervall (z. B. 10 Sekunden)
.\watch_benchmarks.ps1 -IntervalSec 10
```

Das Skript holt die JSON via `scp` vom Geekom A9 (`gfu@gkom`) in eine temporäre lokale Datei und zeigt:

- **Fortschrittsübersicht** — welche Modelle welche Kontextgrössen abgeschlossen haben (`OK` / `...`), aktuell laufendes Modell markiert mit `>> lauft`
- **Benchmark-Log** — Timestamp, Modell, Kontext, TPS, Geschwindigkeitsklasse, Ladezeit, Generierungszeit, Token-Anzahl, Status

TPS-Farbcodes: Magenta ≥ 50, Grün ≥ 30, Cyan ≥ 15, Gelb ≥ 5, Rot < 5.

Mit `Ctrl+C` beenden.

---

## Chat mit qwen2.5-coder:14b starten (`runqwen2.5.ps1`)

Startet `qwen2.5-coder:14b` direkt mit einem 32 K Kontextfenster in der interaktiven Ollama-Shell:

```powershell
.\runqwen2.5.ps1
```

Entspricht manuell:
```powershell
"/set parameter num_ctx 32000" | ollama run qwen2.5-coder:14b
```

---

## Modelle manuell löschen

```bash
# Auf dem Geekom A9:
ssh gfu@gkom
ollama rm modellname:tag

# Danach ausschliessen damit das Modell nicht wieder vorgeschlagen wird:
~/.local/bin/uv run evaluator.py exclude modellname:tag "Begründung"
```

Oder remote vom Desktop via Ollama API:
```powershell
Invoke-RestMethod -Method Delete -Uri "http://192.168.1.15:11434/api/delete" -Body '{"name":"modellname:tag"}' -ContentType "application/json"
```
