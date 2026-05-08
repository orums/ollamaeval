"""
evaluator.py — OllamaEvaluator

Zentrale Klasse für Benchmark, Metadaten, Qualitätstests, Auswertung und Bericht.
Datenspeicher: ollamawd_data.json

Verwendung:
  uv run evaluator.py                    # vollständiger Durchlauf
  uv run evaluator.py enrich             # nur Metadaten
  uv run evaluator.py benchmark          # nur Benchmarks für fehlende Modelle
  uv run evaluator.py quality            # nur Qualitätstests
  uv run evaluator.py evaluate           # nur Scoring + Matrix
  uv run evaluator.py report             # nur Bericht
  uv run evaluator.py exclude MODEL "GRUND"
  uv run evaluator.py download            # neue Kandidaten interaktiv auswählen und herunterladen
  uv run evaluator.py delete MODEL [MODEL ...]  # Modell löschen + DB-Eintrag
  uv run evaluator.py list               # installierte Modelle anzeigen
  uv run evaluator.py candidates          # noch nicht installierte Kandidaten anzeigen
  uv run evaluator.py suggest             # Löschvorschläge für schwache/dominierte Modelle
  uv run evaluator.py import DATEI.csv   # Benchmark-Ergebnisse aus CSV importieren
"""

import csv
import json
import os
import re
import sys
import time
from collections import defaultdict
from datetime import datetime, date

import requests
from config import (
    LOCAL_OLLAMA, REMOTE_OLLAMA, TARGET_OLLAMA,
    CONTEXT_SIZES, BENCHMARK_TIMEOUT, API_TIMEOUT, RESULTS_DIR,
)

DB_FILE     = os.path.join(RESULTS_DIR, "ollamawd_data.json")


def normalize_hf_tag(tag):
    """Normalisiert huggingface.co-URLs auf hf.co/owner/repo[:quant]-Format."""
    tag = tag.strip()
    for prefix in ("https://huggingface.co/", "http://huggingface.co/", "huggingface.co/"):
        if tag.startswith(prefix):
            return "hf.co/" + tag[len(prefix):]
    return tag
REPORT_FILE = os.path.join(RESULTS_DIR, "evaluation_report.md")
TEST_PROMPT = "Schreibe eine technische Analyse über die Vorteile von Shared Memory Architekturen in modernen APUs."

TPS_CLASSES = [
    ("Comfortable",  5,  15),
    ("Fast",        15,  30),
    ("Snappy",      30,  50),
    ("Ultra",       50, 9999),
]
CATEGORIES = ["Coding", "Allgemein", "Multilingual", "Effizienz"]

# ---------------------------------------------------------------------------
# Lookup-Tabelle: bekannte Benchmark-Scores und Eigenschaften
# ---------------------------------------------------------------------------
MODEL_META = {
    "command-r":          {"params_b": 35,  "context_max": 131072, "human_eval": 70, "mmlu": 78, "multilingual": True,  "notes": "Dense, Cohere"},
    "gemma3:1b":          {"params_b": 1,   "context_max": 128000, "human_eval": 40, "mmlu": 45, "multilingual": True,  "notes": "Dense, Google"},
    "gemma3:4b":          {"params_b": 4,   "context_max": 128000, "human_eval": 58, "mmlu": 59, "multilingual": True,  "notes": "Dense, Google"},
    "gemma3:12b":         {"params_b": 12,  "context_max": 128000, "human_eval": 75, "mmlu": 70, "multilingual": True,  "notes": "Dense, Google"},
    "gemma3:27b":         {"params_b": 27,  "context_max": 128000, "human_eval": 82, "mmlu": 74, "multilingual": True,  "notes": "Dense, Google"},
    "gemma4:e2b":         {"params_b": 2.3, "context_max": 128000, "human_eval": 62, "mmlu": 60, "multilingual": True,  "notes": "MoE Edge 2.3B aktiv, Vision+Audio, Google"},
    "gemma4:e4b":         {"params_b": 4.5, "context_max": 128000, "human_eval": 70, "mmlu": 66, "multilingual": True,  "notes": "MoE Edge 4.5B aktiv, Vision+Audio, Google"},
    "gemma4:26b":         {"params_b": 26,  "context_max": 256000, "human_eval": 85, "mmlu": 76, "multilingual": True,  "notes": "MoE 3.8B aktiv, Vision, 256K Kontext, Google"},
    "gemma4:31b":         {"params_b": 31,  "context_max": 256000, "human_eval": 88, "mmlu": 79, "multilingual": True,  "notes": "Dense 31B, Vision, 256K Kontext, Google"},
    "gemma4":             {"params_b": 4.5, "context_max": 128000, "human_eval": 70, "mmlu": 66, "multilingual": True,  "notes": "MoE Edge 4.5B aktiv, Vision+Audio, Google (=e4b)"},
    "llama3.1":           {"params_b": 8,   "context_max": 128000, "human_eval": 89, "mmlu": 84, "multilingual": False, "notes": "Dense, Meta"},
    "llama3.2:1b":        {"params_b": 1,   "context_max": 128000, "human_eval": 45, "mmlu": 50, "multilingual": False, "notes": "Dense 1B, Meta"},
    "llama3.2:3b":        {"params_b": 3,   "context_max": 128000, "human_eval": 55, "mmlu": 58, "multilingual": False, "notes": "Dense 3B, Meta"},
    "llama3.2":           {"params_b": 3,   "context_max": 128000, "human_eval": 55, "mmlu": 58, "multilingual": False, "notes": "Dense 3B, Meta"},
    "llama3.3":           {"params_b": 70,  "context_max": 128000, "human_eval": 88, "mmlu": 86, "multilingual": True,  "notes": "Dense 70B, Meta"},
    "nemotron-cascade-2": {"params_b": 30,  "context_max": 128000, "human_eval": 88, "mmlu": 82, "multilingual": False, "notes": "MoE 3B aktiv, NVIDIA Hybrid-Mamba"},
    "qwen2.5-coder:32b":  {"params_b": 32,  "context_max": 128000, "human_eval": 93, "mmlu": 80, "multilingual": True,  "notes": "Dense Coder, Alibaba"},
    "qwen2.5-coder:14b":  {"params_b": 14,  "context_max": 128000, "human_eval": 88, "mmlu": 75, "multilingual": True,  "notes": "Dense Coder, Alibaba"},
    "qwen2.5-coder:7b":   {"params_b": 7,   "context_max": 128000, "human_eval": 84, "mmlu": 72, "multilingual": True,  "notes": "Dense Coder, Alibaba"},
    "qwen2.5":            {"params_b": 7,   "context_max": 128000, "human_eval": 80, "mmlu": 79, "multilingual": True,  "notes": "Dense, Alibaba"},
    "qwen3:0.6b":         {"params_b": 0.6, "context_max": 128000, "human_eval": 50, "mmlu": 55, "multilingual": True,  "notes": "Dense, Alibaba"},
    "qwen3:1.7b":         {"params_b": 1.7, "context_max": 128000, "human_eval": 60, "mmlu": 62, "multilingual": True,  "notes": "Dense, Alibaba"},
    "qwen3:4b":           {"params_b": 4,   "context_max": 128000, "human_eval": 72, "mmlu": 70, "multilingual": True,  "notes": "Dense, Alibaba"},
    "qwen3:8b":           {"params_b": 8,   "context_max": 128000, "human_eval": 82, "mmlu": 77, "multilingual": True,  "notes": "Dense, Alibaba"},
    "qwen3:14b":          {"params_b": 14,  "context_max": 128000, "human_eval": 87, "mmlu": 80, "multilingual": True,  "notes": "Dense, Alibaba"},
    "qwen3:32b":          {"params_b": 32,  "context_max": 128000, "human_eval": 92, "mmlu": 83, "multilingual": True,  "notes": "Dense, Alibaba"},
    "phi4":               {"params_b": 14,  "context_max": 16000,  "human_eval": 82, "mmlu": 84, "multilingual": True,  "notes": "Dense, Microsoft"},
    "phi4-mini":          {"params_b": 3.8, "context_max": 128000, "human_eval": 70, "mmlu": 72, "multilingual": True,  "notes": "Dense, Microsoft"},
    "gemma2:2b":          {"params_b": 2,   "context_max": 8192,   "human_eval": 51, "mmlu": 52, "multilingual": True,  "notes": "Dense, Google"},
    "qwen2.5:7b":         {"params_b": 7,   "context_max": 128000, "human_eval": 80, "mmlu": 79, "multilingual": True,  "notes": "Dense, Alibaba"},
    "phi3.5":             {"params_b": 3.8, "context_max": 128000, "human_eval": 70, "mmlu": 69, "multilingual": True,  "notes": "Dense, Microsoft"},
    "mistral-small3.2":   {"params_b": 24,  "context_max": 128000, "human_eval": 81, "mmlu": 81, "multilingual": True,  "notes": "Dense, Mistral AI"},
    "mistral":            {"params_b": 7,   "context_max": 32000,  "human_eval": 73, "mmlu": 60, "multilingual": False, "notes": "Dense, Mistral AI"},
    "deepseek-r1":        {"params_b": 7,   "context_max": 128000, "human_eval": 87, "mmlu": 79, "multilingual": True,  "notes": "MoE Reasoning, DeepSeek"},
    "deepseek-coder-v2":  {"params_b": 16,  "context_max": 128000, "human_eval": 90, "mmlu": 78, "multilingual": True,  "notes": "MoE Coder, DeepSeek"},
    "laguna-xs.2":        {"params_b": 3,   "context_max": 128000, "human_eval": 90, "mmlu": 80, "multilingual": False, "notes": "MoE 3B aktiv / 33B total, Poolside AI, SWE-bench 68%"},
    "phi4-reasoning":     {"params_b": 14,  "context_max": 16000,  "human_eval": 85, "mmlu": 84, "multilingual": True,  "notes": "Dense Reasoning, Microsoft, MATH-500 ~90%"},
    "phi4-mini-reasoning":{"params_b": 3.8, "context_max": 128000, "human_eval": 75, "mmlu": 74, "multilingual": True,  "notes": "Dense Reasoning 3.8B, Microsoft, schnelles CoT"},
    "aya-expanse":        {"params_b": 32,  "context_max": 128000, "human_eval": 75, "mmlu": 76, "multilingual": True,  "notes": "Dense, Cohere, 23 Sprachen inkl. Deutsch, Multilingual-Champion"},
    "devstral-small-2":   {"params_b": 24,  "context_max": 256000, "human_eval": 82, "mmlu": 78, "multilingual": False, "notes": "Dense Coding-Agent, Mistral AI, SWE-bench 58%"},
}

QUANT_BYTES = {
    "Q2_K": 0.31, "Q3_K_S": 0.41, "Q3_K_M": 0.44, "Q3_K_L": 0.47,
    "Q4_0": 0.55, "Q4_K_S": 0.55, "Q4_K_M": 0.57, "Q4_K_L": 0.60,
    "Q5_0": 0.69, "Q5_K_S": 0.69, "Q5_K_M": 0.71,
    "Q6_K": 0.80, "Q8_0": 1.06, "F16": 2.0, "BF16": 2.0, "F32": 4.0,
}

CANDIDATES = [
    # --- bereits getestet / installiert (als Referenz) ---
    {"tag": "qwen3:32b",            "priority": 1, "expected_class": "Comfortable (5-15 TPS)",  "categories": ["Coding", "Allgemein", "Multilingual"], "reason": "Neueste Qwen-Generation, sehr stark in Coding + Multilingual"},
    {"tag": "qwen3:14b",            "priority": 1, "expected_class": "Fast (15-30 TPS)",         "categories": ["Coding", "Allgemein", "Multilingual"], "reason": "Schnellere Qwen3-Variante, guter Allrounder"},
    {"tag": "phi4:latest",          "priority": 1, "expected_class": "Fast (15-30 TPS)",         "categories": ["Allgemein", "Multilingual"],            "reason": "Microsoft Phi-4: sehr effizient für 14B, stark multilingual"},
    {"tag": "mistral-small3.2:24b", "priority": 1, "expected_class": "Fast (15-30 TPS)",         "categories": ["Allgemein", "Multilingual"],            "reason": "Mistral: besonders stark in Deutsch und europäischen Sprachen"},
    {"tag": "gemma3:27b",           "priority": 2, "expected_class": "Comfortable (5-15 TPS)",   "categories": ["Allgemein", "Multilingual"],            "reason": "Größeres Gemma3, stärker als 12b bei ähnlichem Stil"},
    {"tag": "qwen3:8b",             "priority": 2, "expected_class": "Snappy (30-50 TPS)",        "categories": ["Coding", "Allgemein", "Multilingual"], "reason": "Qwen3 8B: schnell und trotzdem solide Qualität"},
    {"tag": "deepseek-r1:14b",      "priority": 2, "expected_class": "Fast (15-30 TPS)",         "categories": ["Coding", "Allgemein"],                 "reason": "DeepSeek R1: starkes Reasoning-Modell"},
    {"tag": "phi4-mini",            "priority": 1, "expected_class": "Fast (15-30 TPS)",         "categories": ["Coding", "Multilingual"],              "reason": "Microsoft Phi-4-mini: 3.8B, stark in Coding+Multilingual trotz kleiner Größe"},
    {"tag": "gemma2:2b",            "priority": 1, "expected_class": "Snappy (30-50 TPS)",        "categories": ["Effizienz"],                           "reason": "Google Gemma 2 2B: Baseline-Effizienz, sehr niedriger RAM-Bedarf"},
    {"tag": "qwen2.5:7b",           "priority": 1, "expected_class": "Comfortable (5-15 TPS)",   "categories": ["Coding", "Allgemein"],                 "reason": "Alibaba Qwen2.5 7B: gutes Coding+Reasoning, 128K Kontext"},
    # --- neue Kandidaten 2026 ---
    {"tag": "gemma4:e4b",           "priority": 1, "expected_class": "Snappy (30-50 TPS)",        "categories": ["Allgemein", "Multilingual", "Effizienz"], "reason": "Gemma4 Edge 4.5B aktiv, Vision+Audio, 128K Kontext — effizienteste Gemma4-Variante"},
    {"tag": "gemma4:26b",           "priority": 2, "expected_class": "Comfortable (5-15 TPS)",   "categories": ["Allgemein", "Multilingual"],            "reason": "Gemma4 MoE 26B/3.8B aktiv, Vision, 256K Kontext — beste Qualität bei Gemma4, passt ins VRAM"},
    {"tag": "gemma4:31b",           "priority": 3, "expected_class": "Comfortable (5-15 TPS)",   "categories": ["Allgemein", "Multilingual"],            "reason": "Gemma4 Dense 31B, Vision, 256K Kontext — maximale Qualität, knapp 20GB VRAM nötig"},
    {"tag": "laguna-xs.2",          "priority": 1, "expected_class": "Fast (15-30 TPS)",         "categories": ["Coding", "Allgemein"],                 "reason": "Poolside MoE 33B/3B aktiv: SWE-bench 68%, CPU-Geschwindigkeit wie 3B, Coding-Champion 2026"},
    {"tag": "phi4-reasoning",       "priority": 1, "expected_class": "Comfortable (5-15 TPS)",   "categories": ["Coding", "Allgemein"],                 "reason": "Microsoft Phi-4 14B Reasoning: MATH-500 ~90%, schlägt DeepSeek-R1-Distill 70B auf Math"},
    {"tag": "phi4-mini-reasoning",  "priority": 1, "expected_class": "Snappy (30-50 TPS)",        "categories": ["Coding", "Effizienz"],                 "reason": "Phi-4-Mini 3.8B Reasoning: schnellstes CoT-Modell, konkurriert mit o1-mini auf MATH-500"},
    {"tag": "deepseek-r1:8b",       "priority": 1, "expected_class": "Comfortable (5-15 TPS)",   "categories": ["Coding", "Allgemein"],                 "reason": "DeepSeek R1 8B Distill: schneller als 14b, gutes Reasoning, LiveCodeBench stark"},
    {"tag": "aya-expanse:32b",      "priority": 2, "expected_class": "Comfortable (5-15 TPS)",   "categories": ["Multilingual", "Allgemein"],            "reason": "Cohere Aya Expanse 32B: bestes Multilingual-Modell lokal, 23 Sprachen inkl. Deutsch"},
    {"tag": "devstral-small-2:24b", "priority": 2, "expected_class": "Comfortable (5-15 TPS)",   "categories": ["Coding"],                              "reason": "Mistral Devstral Small 2: SWE-bench 58%, 256K Kontext, Coding-Agent-Spezialist"},
    {"tag": "llama3.3:70b",         "priority": 3, "expected_class": "Slow (< 5 TPS)",           "categories": ["Allgemein", "Coding"],                 "reason": "Llama 3.3 70B: MMLU 79%, maximale Qualität — nur für Batch/Offline, ~2 TPS auf CPU"},
]

# Qualitätstests — feste Fragen mit automatisch prüfbaren Antworten
QUALITY_TESTS = [
    # Reasoning
    {"category": "reasoning", "prompt": "Was ist 17 multipliziert mit 24? Antworte nur mit der Zahl.", "expected": "408", "check": "contains"},
    {"category": "reasoning", "prompt": "Was ist die Wurzel von 144? Antworte nur mit der Zahl.", "expected": "12", "check": "contains"},
    {"category": "reasoning", "prompt": "Wenn ein Zug 120 km/h fährt und 2.5 Stunden unterwegs ist, wie weit kommt er? Antworte nur mit der Zahl in km.", "expected": "300", "check": "contains"},
    {"category": "reasoning", "prompt": "Wenn alle Vögel fliegen können, und ein Adler ein Vogel ist, kann ein Adler fliegen? Antworte nur mit Ja oder Nein.", "expected": "ja", "check": "contains_lower"},
    {"category": "reasoning", "prompt": "Was kommt nach Montag, Dienstag, Mittwoch? Antworte nur mit dem Wochentag.", "expected": "donnerstag", "check": "contains_lower"},
    # Deutsch
    {"category": "deutsch", "prompt": "Korrigiere diesen Satz und gib nur den korrekten Satz zurück: 'Ich hat gestern ein Buch gelesen.'", "expected": "ich habe", "check": "contains_lower"},
    {"category": "deutsch", "prompt": "Fasse in einem Satz zusammen: 'Der Hund bellte laut. Die Katze erschrak. Sie sprang vom Sofa. Der Hund hörte auf zu bellen.'", "expected_min_len": 20, "check": "min_length"},
    {"category": "deutsch", "prompt": "Welche Sprache wird in Deutschland gesprochen? Antworte mit einem Wort.", "expected": "deutsch", "check": "contains_lower"},
    # Coding
    {"category": "coding", "prompt": "Schreibe eine Python-Funktion ist_prim(n) die True zurückgibt wenn n eine Primzahl ist, sonst False. Nur den Code, keine Erklärung.", "expected": "def ist_prim", "check": "contains_lower"},
    {"category": "coding", "prompt": "Was ist der Output von: print(2 ** 10)? Antworte nur mit der Zahl.", "expected": "1024", "check": "contains"},
    {"category": "coding", "prompt": "Schreibe eine Python-Funktion die eine Liste von Zahlen sortiert und zurückgibt. Nur den Code.", "expected": "def ", "check": "contains_lower"},
]


class OllamaEvaluator:

    def __init__(self, db_file=DB_FILE):
        self.db_file = db_file
        os.makedirs(RESULTS_DIR, exist_ok=True)
        self.db = self.load()

    # -----------------------------------------------------------------------
    # Datenzugriff
    # -----------------------------------------------------------------------

    def load(self):
        if os.path.exists(self.db_file):
            with open(self.db_file, encoding="utf-8") as f:
                return json.load(f)
        import socket
        return {
            "meta": {
                "created": datetime.now().isoformat(timespec="seconds"),
                "updated": datetime.now().isoformat(timespec="seconds"),
                "host": socket.gethostname(),
            },
            "models": {},
            "benchmarks": [],
            "quality_tests": [],
        }

    def save(self):
        self.db["meta"]["updated"] = datetime.now().isoformat(timespec="seconds")
        tmp = self.db_file + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.db, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.db_file)

    def import_csv(self, csv_path):
        """Importiert bestehende CSV-Datei in die JSON-Datenbank."""
        if not os.path.exists(csv_path):
            return 0
        count = 0
        existing = {(b["model"], b["context"]) for b in self.db["benchmarks"]}
        with open(csv_path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter=";"):
                key = (row["Model"], int(row["Context"]))
                if key not in existing:
                    self.db["benchmarks"].append({
                        "timestamp": row["Timestamp"],
                        "model":     row["Model"],
                        "context":   int(row["Context"]),
                        "tps":       float(row["TPS"]),
                        "load_time_sec":       float(row["Load_Time_Sec"]),
                        "generation_time_sec": float(row["Generation_Time_Sec"]),
                        "total_wait_time_sec": float(row["Total_Wait_Time_Sec"]),
                        "tokens_generated":    int(row["Tokens_Generated"]),
                        "status": "ok",
                    })
                    existing.add(key)
                    count += 1
                model = row["Model"]
                if model not in self.db["models"]:
                    self.db["models"][model] = {"status": "benchmarked"}
        if count:
            self.save()
            print(f"  CSV importiert: {count} neue Messungen aus {csv_path}")
        return count

    def _set_model(self, model, **fields):
        if model not in self.db["models"]:
            self.db["models"][model] = {"status": "untested"}
        self.db["models"][model].update(fields)

    def _get_model_status(self, model):
        return self.db["models"].get(model, {}).get("status", "untested")

    def exclude(self, model, reason):
        self._set_model(model,
                        status="excluded",
                        excluded_reason=reason,
                        excluded_date=date.today().isoformat())
        self.save()
        print(f"  Ausgeschlossen: {model} — {reason}")

    def is_excluded(self, model):
        return self._get_model_status(model) == "excluded"

    # -----------------------------------------------------------------------
    # Ollama-API Hilfsfunktionen
    # -----------------------------------------------------------------------

    def _get(self, url, **kw):
        try:
            return requests.get(url, timeout=API_TIMEOUT, **kw)
        except Exception:
            return None

    def _post(self, url, **kw):
        try:
            return requests.post(url, timeout=API_TIMEOUT, **kw)
        except Exception:
            return None

    def _installed_models(self):
        r = self._get(f"{TARGET_OLLAMA}/api/tags")
        if r and r.status_code == 200:
            return [m["name"] for m in r.json().get("models", [])]
        return []

    def _model_info(self, model):
        for base in [REMOTE_OLLAMA, LOCAL_OLLAMA]:
            r = self._post(f"{base}/api/show", json={"name": model})
            if r and r.status_code == 200:
                return r.json()
        return {}

    def _generate(self, model, prompt, context):
        payload = {
            "model": model, "prompt": prompt, "stream": False,
            "options": {"num_ctx": context, "temperature": 0.0},
        }
        try:
            return requests.post(f"{TARGET_OLLAMA}/api/generate",
                                 json=payload, timeout=BENCHMARK_TIMEOUT)
        except requests.exceptions.Timeout:
            return "timeout"
        except Exception:
            return None

    # -----------------------------------------------------------------------
    # Modell-Lifecycle
    # -----------------------------------------------------------------------

    def smoke_test(self, model, idx=None, total=None):
        """Prüft ob das Modell antwortet. Setzt status=smoke_test."""
        prefix = f"[{idx}/{total}]" if idx is not None else "[ - ]"
        print(f"{prefix} Smoke-Test:  {model}  → {TARGET_OLLAMA}", flush=True)
        r = self._generate(model, "Antworte mit einem Wort: Hallo", 512)
        if r == "timeout":
            self.exclude(model, "Timeout beim Smoke-Test")
            return False
        if r and r.status_code == 200 and r.json().get("response"):
            self._set_model(model, status="smoke_test", smoke_test="pass")
            self.save()
            print(f"         OK", flush=True)
            return True
        self._set_model(model, status="smoke_test", smoke_test="fail")
        self.save()
        print(f"         FEHLER (HTTP {r.status_code if r else 'keine Antwort'})", flush=True)
        return False

    def benchmark(self, model, context, idx=None, total=None):
        """TPS-Messung für ein Modell bei einer Kontextgrösse."""
        existing = any(
            b["model"] == model and b["context"] == context
            for b in self.db["benchmarks"]
        )
        if existing:
            return None

        prefix = f"[{idx}/{total}]" if idx is not None else "[ - ]"
        print(f"{prefix} Benchmark:   {model}  ctx={context}  server={TARGET_OLLAMA}", flush=True)
        start = time.time()
        r = self._generate(model, TEST_PROMPT, context)
        elapsed = time.time() - start

        if r == "timeout":
            self.exclude(model, f"Timeout beim Benchmark (ctx={context})")
            return "timeout"
        if not r or r.status_code != 200:
            print(f"         FEHLER (HTTP {r.status_code if r else 'keine Antwort'})", flush=True)
            return None

        d = r.json()
        eval_count    = d.get("eval_count", 0)
        eval_duration = d.get("eval_duration", 1) / 1e9
        load_duration = d.get("load_duration", 1) / 1e9
        tps = eval_count / eval_duration if eval_duration > 0 else 0

        entry = {
            "timestamp":           time.strftime("%Y-%m-%d %H:%M:%S"),
            "model":               model,
            "context":             context,
            "tps":                 round(tps, 2),
            "load_time_sec":       round(load_duration, 2),
            "generation_time_sec": round(eval_duration, 2),
            "total_wait_time_sec": round(elapsed, 2),
            "tokens_generated":    eval_count,
            "status":              "ok",
        }
        self.db["benchmarks"].append(entry)
        self._set_model(model, status="benchmarked")
        self.save()
        print(f"         {tps:.1f} TPS  load={load_duration:.1f}s  gen={eval_duration:.1f}s  tokens={eval_count}", flush=True)
        return entry

    def benchmark_missing(self):
        """Benchmarkt alle installierten Modelle für fehlende Kontextgrössen."""
        installed = self._installed_models()
        total = len(installed)
        print(f"Benchmark fehlende Messungen ({total} Modelle x {len(CONTEXT_SIZES)} Kontexte) ...", flush=True)
        for idx, model in enumerate(installed, 1):
            if self.is_excluded(model):
                continue
            if self._get_model_status(model) == "untested":
                if not self.smoke_test(model, idx, total):
                    continue
            for ctx in CONTEXT_SIZES:
                if self.is_excluded(model):
                    break
                self.benchmark(model, ctx, idx, total)

    def quality_test(self, model, context=None):
        """Führt Qualitätstests (Deutsch, Reasoning, Coding) durch.

        Bereits abgeschlossene Einzelfragen werden übersprungen (Resume nach Abbruch).
        Bei Timeout wird das Modell sofort als excluded markiert.
        """
        if context is None:
            context = CONTEXT_SIZES[0]

        if self.is_excluded(model):
            return None

        done_prompts = {
            q["prompt"]
            for q in self.db["quality_tests"]
            if q["model"] == model and q["context"] == context
        }
        remaining = [t for t in QUALITY_TESTS if t["prompt"] not in done_prompts]

        if not remaining:
            return None

        print(f"  Qualitätstest: {model}  ctx={context}  ({len(done_prompts)} bereits erledigt, {len(remaining)} offen)", flush=True)

        for test in remaining:
            if self.is_excluded(model):
                break
            r = self._generate(model, test["prompt"], context)
            if r == "timeout":
                self.exclude(model, f"Timeout beim Qualitätstest (ctx={context})")
                return None
            if not r or r.status_code != 200:
                passed = False
                response = ""
            else:
                response = r.json().get("response", "").strip()
                check = test["check"]
                if check == "contains":
                    passed = test["expected"] in response
                elif check == "contains_lower":
                    passed = test["expected"].lower() in response.lower()
                elif check == "min_length":
                    passed = len(response) >= test.get("expected_min_len", 10)
                else:
                    passed = False

            self.db["quality_tests"].append({
                "timestamp": datetime.now().isoformat(timespec="seconds"),
                "model":     model,
                "context":   context,
                "category":  test["category"],
                "prompt":    test["prompt"],
                "response":  response[:300],
                "passed":    passed,
                "score":     1.0 if passed else 0.0,
            })
            self.save()

        if self.is_excluded(model):
            return None

        all_results = [
            q for q in self.db["quality_tests"]
            if q["model"] == model and q["context"] == context
        ]
        passed_count = sum(q["passed"] for q in all_results)
        score = round(passed_count / len(all_results), 2)

        cat_summary = {}
        for q in all_results:
            s = cat_summary.setdefault(q["category"], {"passed": 0, "total": 0})
            s["total"] += 1
            if q["passed"]:
                s["passed"] += 1

        self._set_model(model,
                        status="quality_tested",
                        quality_score=score,
                        quality_tested_at=datetime.now().isoformat(timespec="seconds"),
                        quality_results=cat_summary)
        self.save()
        print(f"    {passed_count}/{len(all_results)} bestanden  Score={score:.2f}", flush=True)
        return score

    def quality_all(self):
        """Führt Qualitätstests für alle benchmarkten Modelle durch."""
        eligible = [m for m, info in self.db["models"].items()
                    if info.get("status") in ("benchmarked", "quality_tested", "active")
                    and not self.is_excluded(m)]
        print(f"Qualitätstests ({len(eligible)} Modelle) ...", flush=True)
        for idx, model in enumerate(eligible, 1):
            print(f"[{idx}/{len(eligible)}] Qualitätstest: {model}", flush=True)
            self.quality_test(model, CONTEXT_SIZES[0])

    # -----------------------------------------------------------------------
    # Metadaten
    # -----------------------------------------------------------------------

    def _lookup_meta(self, model_name):
        tag  = model_name.lower()
        name = tag.split(":")[0]
        for key, meta in MODEL_META.items():
            if tag.startswith(key.lower()):
                return meta
        for key, meta in MODEL_META.items():
            if ":" not in key and name.startswith(key.lower()):
                return meta
        return {}

    def _parse_quant(self, name, info):
        modelfile = info.get("modelfile", "")
        m = re.search(r"(Q[2-8]_[K0-9_A-Z]+|F16|BF16|F32)", modelfile, re.IGNORECASE)
        if m:
            return m.group(1).upper()
        ql = info.get("details", {}).get("quantization_level", "")
        if ql:
            return ql
        m = re.search(r"(Q[2-8]_[K0-9_A-Z]+|F16|BF16|F32)", name, re.IGNORECASE)
        return m.group(1).upper() if m else ""

    def _parse_params(self, info):
        mi = info.get("model_info", {})
        for key in ("general.parameter_count", "llm.parameter_count"):
            val = mi.get(key)
            if val:
                return round(val / 1e9, 1)
        ps = info.get("details", {}).get("parameter_size", "")
        m = re.search(r"([\d.]+)\s*([BbMm])", ps)
        if m:
            num, unit = float(m.group(1)), m.group(2).upper()
            return num if unit == "B" else round(num / 1000, 2)
        return None

    def _parse_context_max(self, info):
        for key, val in info.get("model_info", {}).items():
            if key.endswith(".context_length") and isinstance(val, int):
                return val
        return None

    def _estimate_vram(self, params_b, quant):
        if not params_b:
            return None
        bpp = QUANT_BYTES.get(quant.upper() if quant else "", 0.57)
        return round(params_b * 1e9 * bpp / 1e9 * 1.15, 1)

    def enrich_metadata(self):
        """Holt Metadaten für alle Modelle aus Ollama-API + Lookup-Tabelle."""
        models = {b["model"] for b in self.db["benchmarks"]}
        print(f"Metadaten für {len(models)} Modelle ...")
        for model in models:
            info = self._model_info(model)
            meta = self._lookup_meta(model)
            quant    = self._parse_quant(model, info)
            params_b = self._parse_params(info) or meta.get("params_b")
            ctx_max  = self._parse_context_max(info) or meta.get("context_max")
            vram     = self._estimate_vram(params_b, quant)
            self._set_model(model,
                params_b    = params_b,
                quant       = quant,
                vram_gb_est = vram,
                context_max = ctx_max,
                human_eval  = meta.get("human_eval"),
                mmlu        = meta.get("mmlu"),
                multilingual= meta.get("multilingual", False),
                notes       = meta.get("notes", ""),
            )
        self.save()
        print(f"  Metadaten gespeichert.")

    # -----------------------------------------------------------------------
    # Auswertung
    # -----------------------------------------------------------------------

    def _aggregated_models(self):
        """Mittelt TPS und Ladezeit pro Modell über alle Kontextgrössen."""
        buckets = defaultdict(list)
        for b in self.db["benchmarks"]:
            buckets[b["model"]].append(b)

        result = {}
        for model, entries in buckets.items():
            tps_vals  = [e["tps"]           for e in entries]
            load_vals = [e["load_time_sec"]  for e in entries]
            info      = self.db["models"].get(model, {})
            result[model] = {
                "model":       model,
                "mean_tps":    sum(tps_vals)  / len(tps_vals)  if tps_vals  else 0,
                "mean_load":   sum(load_vals) / len(load_vals) if load_vals else 0,
                "params_b":    info.get("params_b"),
                "vram_gb_est": info.get("vram_gb_est"),
                "human_eval":  info.get("human_eval"),
                "mmlu":        info.get("mmlu"),
                "multilingual":info.get("multilingual", False),
                "notes":       info.get("notes", ""),
                "quant":       info.get("quant", ""),
                "context_max": info.get("context_max"),
                "quality_score": info.get("quality_score"),
            }
        return result

    def _tps_class(self, tps):
        if tps < 5:
            return "Slow"
        for name, lo, hi in TPS_CLASSES:
            if lo <= tps < hi:
                return name
        return "Ultra"

    def evaluate(self):
        """Scoring + Matrix Kategorie × TPS-Klasse."""
        models = self._aggregated_models()
        valid  = {k: v for k, v in models.items() if v["mean_tps"] >= 5 and not self.is_excluded(k)}
        slow   = {k: v for k, v in models.items() if v["mean_tps"] < 5}

        if slow:
            print(f"Ausgeschlossen (< 5 TPS): {', '.join(slow.keys())}")

        max_load = max((m["mean_load"] for m in valid.values()), default=1)

        def score_coding(m):
            he = m["human_eval"] or 0
            return round(0.90 * (he / 100) + 0.10 * (1 - m["mean_load"] / max_load), 4)

        def score_allgemein(m):
            mm = m["mmlu"] or 0
            return round(0.90 * (mm / 100) + 0.10 * (1 - m["mean_load"] / max_load), 4)

        def score_multilingual(m):
            mm = m["mmlu"] or 0
            bonus = 0.10 if m["multilingual"] else 0
            return round(0.85 * (mm / 100) + bonus + 0.05 * (1 - m["mean_load"] / max_load), 4)

        def score_effizienz(m):
            vram = m["vram_gb_est"] or 32
            mm = m["mmlu"] or 0
            he = m["human_eval"] or 0
            return round(((mm + he) / 200) / vram * 10, 4)

        score_fns = {
            "Coding": score_coding, "Allgemein": score_allgemein,
            "Multilingual": score_multilingual, "Effizienz": score_effizienz,
        }

        results = {}
        for cat, fn in score_fns.items():
            ranked = [{**m, "score": fn(m), "tps_class": self._tps_class(m["mean_tps"])}
                      for m in valid.values()]
            ranked.sort(key=lambda x: x["score"], reverse=True)
            results[cat] = ranked

        matrix = {}
        for cat, ranked in results.items():
            matrix[cat] = {}
            for cls_name, lo, hi in TPS_CLASSES:
                in_class = [m for m in ranked if lo <= m["mean_tps"] < hi]
                matrix[cat][cls_name] = in_class[0] if in_class else None

        return results, matrix, slow, models

    def suggest_deletions(self):
        """Pareto-Dominanz-Analyse — schlägt Löschkandidaten vor."""
        models = self._aggregated_models()
        dominated = []
        installed = {m.lower() for m in self._installed_models()}
        mlist = [v for v in models.values()
                 if not self.is_excluded(v["model"])
                 and not self.is_deleted(v["model"])
                 and v["model"].lower() in installed]

        for m in mlist:
            qual_m = ((m["human_eval"] or 0) + (m["mmlu"] or 0)) / 2
            for other in mlist:
                if other["model"] == m["model"]:
                    continue
                qual_o = ((other["human_eval"] or 0) + (other["mmlu"] or 0)) / 2
                if (other["mean_tps"] >= m["mean_tps"] and qual_o >= qual_m
                        and (other["mean_tps"] > m["mean_tps"] or qual_o > qual_m)):
                    dominated.append({
                        "model": m["model"], "mean_tps": round(m["mean_tps"], 2),
                        "qual": round(qual_m, 1), "better_by": other["model"],
                        "better_tps": round(other["mean_tps"], 2), "better_qual": round(qual_o, 1),
                    })
                    break

        slow = [v for v in mlist if v["mean_tps"] < 5
                and not any(d["model"] == v["model"] for d in dominated)]
        for m in slow:
            dominated.append({"model": m["model"], "mean_tps": round(m["mean_tps"], 2),
                               "qual": 0, "better_by": "— (unter Mindest-TPS 5)",
                               "better_tps": None, "better_qual": None})

        if not dominated:
            print("Keine dominierten Modelle gefunden.")
            return []

        print(f"\n=== Löschvorschläge ({len(dominated)}) ===")
        for d in dominated:
            bt = f"{d['better_by']} (TPS={d['better_tps']}, Qual={d['better_qual']})" if d["better_tps"] else d["better_by"]
            print(f"  {d['model']:<35} {d['mean_tps']:>6.1f} TPS  dominiert durch: {bt}")
        print("\nBefehle:")
        for d in dominated:
            print(f"  ollama rm {d['model']}")
        return dominated

    def is_deleted(self, model):
        return self.db["models"].get(model, {}).get("status") == "deleted"

    def find_candidates(self):
        """Neue Modell-Kandidaten die noch nicht installiert sind."""
        installed = {m.lower().replace(":latest", "") for m in self._installed_models()}
        missing = [c for c in CANDIDATES
                   if c["tag"].lower().replace(":latest", "") not in installed
                   and not self.is_excluded(c["tag"])
                   and not self.is_deleted(c["tag"])]

        if not missing:
            print("Alle Kandidaten bereits installiert.")
            return []

        print(f"\n=== {len(missing)} neue Kandidaten ===")
        for p in sorted({c["priority"] for c in missing}):
            label = {1: "Hoch", 2: "Mittel", 3: "Optional"}.get(p, str(p))
            print(f"  --- Priorität {label} ---")
            for c in missing:
                if c["priority"] == p:
                    print(f"  {c['tag']:<30}  [{c['expected_class']}]  {c['reason']}")
        return missing

    def download(self, model):
        """Lädt ein Modell remote auf den Ziel-Ollama-Server."""
        model = normalize_hf_tag(model)
        print(f"  Download: {model} ...")
        try:
            r = requests.post(f"{TARGET_OLLAMA}/api/pull",
                              json={"name": model, "stream": True},
                              stream=True, timeout=API_TIMEOUT)
            r.raise_for_status()
            last_status = ""
            for line in r.iter_lines():
                if not line:
                    continue
                data = json.loads(line)
                status = data.get("status", "")
                if status != last_status:
                    print(f"    {status}")
                    last_status = status
                total = data.get("total", 0)
                completed = data.get("completed", 0)
                if total and completed:
                    pct = completed / total * 100
                    bar = int(pct / 5)
                    sys.stdout.write(f"\r    [{'█'*bar}{'░'*(20-bar)}] {pct:5.1f}%  {completed/1e9:.2f}/{total/1e9:.2f} GB    ")
                    sys.stdout.flush()
                if status == "success":
                    print(f"\n    OK")
                    return True
            print(f"\n    OK")
            return True
        except Exception as e:
            print(f"    FEHLER: {e}")
            return False

    def download_candidates(self, candidates=None, interactive=False):
        """Lädt Kandidaten herunter. Mit interactive=True: Auswahl per Tastatur."""
        if candidates is None:
            candidates = self.find_candidates()
        if not candidates:
            return []

        if interactive:
            print("\nWelche Modelle herunterladen? (Nummern kommagetrennt, z.B. 1,3,5 — oder 'alle')")
            print(f"  {'Nr':<4} {'Prio':<6} {'Tag':<32} {'Klasse':<26} Grund")
            print(f"  {'-'*4} {'-'*6} {'-'*32} {'-'*26} {'-'*30}")
            for i, c in enumerate(candidates, 1):
                prio_label = {1: "Hoch", 2: "Mittel", 3: "Optional"}.get(c["priority"], str(c["priority"]))
                print(f"  {i:<4} {prio_label:<6} {c['tag']:<32} {c['expected_class']:<26} {c['reason']}")
            raw = input("\nAuswahl: ").strip()
            if not raw:
                print("Abgebrochen.")
                return []
            if raw.lower() == "alle":
                to_pull = candidates
            else:
                try:
                    indices = [int(x.strip()) - 1 for x in raw.split(",")]
                    to_pull = [candidates[i] for i in indices if 0 <= i < len(candidates)]
                except (ValueError, IndexError):
                    print("Ungültige Eingabe.")
                    return []
        else:
            to_pull = [c for c in candidates if c["priority"] <= 2]
            skipped = [c for c in candidates if c["priority"] > 2]
            if skipped:
                print(f"Übersprungen (Optional): {', '.join(c['tag'] for c in skipped)}")

        results = []
        for c in to_pull:
            ok = self.download(c["tag"])
            results.append({"tag": c["tag"], "ok": ok})
            time.sleep(2)
        return results

    def delete_model(self, tag):
        """Löscht ein Modell vom Ollama-Server und markiert es in der DB als deleted."""
        tag = normalize_hf_tag(tag)
        try:
            r = requests.delete(f"{TARGET_OLLAMA}/api/delete",
                                json={"name": tag}, timeout=API_TIMEOUT)
            if r.status_code == 200:
                print(f"  Gelöscht: {tag}")
                self._set_model(tag,
                                status="deleted",
                                deleted_date=date.today().isoformat())
                self.save()
                return True
            else:
                print(f"  FEHLER {r.status_code}: {tag}")
                return False
        except Exception as e:
            print(f"  FEHLER: {tag} — {e}")
            return False

    def list_models(self):
        """Zeigt alle installierten Modelle auf dem Ziel-Server."""
        installed = sorted(self._installed_models())
        if not installed:
            print("Keine Modelle installiert.")
            return
        print(f"Installierte Modelle auf {TARGET_OLLAMA} ({len(installed)}):")
        for m in installed:
            print(f"  {m}")

    # -----------------------------------------------------------------------
    # Bericht
    # -----------------------------------------------------------------------

    def report(self):
        """Schreibt evaluation_report.md."""
        results, matrix, slow, all_models = self.evaluate()
        dominated = self.suggest_deletions()
        candidates = self.find_candidates()

        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        ctx_str = " / ".join(str(c) for c in CONTEXT_SIZES)
        lines = []
        a = lines.append

        a(f"# Geekom A9 — Modell-Evaluation")
        a(f"")
        a(f"**Stand:** {ts}  ")
        a(f"**Modelle gesamt:** {len(all_models)}  ")
        a(f"**Kontextgrössen:** {ctx_str}  ")
        a(f"**Mindest-TPS:** 5  ")
        if slow:
            a(f"**Ausgeschlossen (< 5 TPS):** {', '.join(f'`{m}`' for m in slow)}  ")
        a(f"")

        a(f"## Geschwindigkeitsklassen")
        a(f"")
        a(f"| Klasse | TPS | Einsatz |")
        a(f"|---|---|---|")
        a(f"| Comfortable | 5-15 | Lange Texte, Batch |")
        a(f"| Fast | 15-30 | Interaktiver Chat |")
        a(f"| Snappy | 30-50 | Echtzeit |")
        a(f"| Ultra | > 50 | Kleinmodelle |")
        a(f"")

        # Matrix
        a(f"## Auswertungsmatrix")
        a(f"")
        cls_names = [c[0] for c in TPS_CLASSES]
        a("| Kategorie | " + " | ".join(cls_names) + " |")
        a("|---|" + "---|" * len(cls_names))
        for cat in CATEGORIES:
            cells = []
            for cls_name in cls_names:
                m = matrix[cat].get(cls_name)
                if m:
                    he   = f"HE={m['human_eval']:.0f}%" if m["human_eval"] else ""
                    mmlu = f"MMLU={m['mmlu']:.0f}%" if m["mmlu"] else ""
                    qs   = f"Q={m['quality_score']:.2f}" if m.get("quality_score") is not None else ""
                    detail = ", ".join(x for x in [f"{m['mean_tps']:.1f} TPS", he, mmlu, qs] if x)
                    cells.append(f"**{m['model']}**<br/>{detail}")
                else:
                    cells.append("—")
            a(f"| {cat} | " + " | ".join(cells) + " |")
        a(f"")

        # Ranglisten
        a(f"## Ranglisten je Kategorie")
        a(f"")
        for cat in CATEGORIES:
            a(f"### {cat}")
            a(f"")
            a(f"| Rang | Modell | TPS | Klasse | Score | Qualität | HumanEval | MMLU | Multi | VRAM |")
            a(f"|---|---|---|---|---|---|---|---|---|---|")
            for i, m in enumerate(results[cat], 1):
                he    = f"{m['human_eval']:.0f}%" if m["human_eval"] else "—"
                mmlu  = f"{m['mmlu']:.0f}%" if m["mmlu"] else "—"
                multi = "✓" if m["multilingual"] else "—"
                vram  = f"{m['vram_gb_est']:.0f} GB" if m["vram_gb_est"] else "—"
                qs    = f"{m['quality_score']:.2f}" if m.get("quality_score") is not None else "—"
                a(f"| {i} | `{m['model']}` | {m['mean_tps']:.1f} | {m['tps_class']} | {m['score']:.3f} | {qs} | {he} | {mmlu} | {multi} | {vram} |")
            a(f"")

        # Top-Empfehlungen
        a(f"## Top-Empfehlungen")
        a(f"")
        for cat in CATEGORIES:
            if results[cat]:
                best = results[cat][0]
                he   = f"HumanEval={best['human_eval']:.0f}%" if best["human_eval"] else ""
                mmlu = f"MMLU={best['mmlu']:.0f}%" if best["mmlu"] else ""
                qs   = f"Qualität={best['quality_score']:.2f}" if best.get("quality_score") is not None else ""
                detail = ", ".join(x for x in [f"{best['mean_tps']:.1f} TPS", f"Score={best['score']:.3f}", he, mmlu, qs] if x)
                a(f"- **{cat}:** `{best['model']}` — {detail}")
        a(f"")

        # TPS nach Kontext
        a(f"## TPS nach Kontextgrösse")
        a(f"")
        a(f"Grosse Kontextfenster verlangsamen manche Modelle stark — andere kaum.")
        a(f"")
        ctx_buckets = defaultdict(dict)
        for b in self.db["benchmarks"]:
            ctx_buckets[b["model"]][str(b["context"])] = b["tps"]
        ctx_sizes_sorted = sorted({str(b["context"]) for b in self.db["benchmarks"]}, key=int)
        a("| Modell | " + " | ".join(f"{c} ctx" for c in ctx_sizes_sorted) + " | Abfall |")
        a("|---|" + "---|" * (len(ctx_sizes_sorted) + 1))
        for m in sorted(all_models.values(), key=lambda x: x["mean_tps"], reverse=True):
            if self.is_excluded(m["model"]):
                continue
            vals = [ctx_buckets[m["model"]].get(c) for c in ctx_sizes_sorted]
            cells_ctx = [f"{v:.1f}" if v is not None else "—" for v in vals]
            first = next((v for v in vals if v is not None), None)
            last  = next((v for v in reversed(vals) if v is not None), None)
            abfall = f"{first - last:+.1f}" if first and last else "—"
            a(f"| `{m['model']}` | " + " | ".join(cells_ctx) + f" | {abfall} |")
        a(f"")

        # Qualitätstests
        qt = self.db.get("quality_tests", [])
        if qt:
            a(f"## Qualitätstests")
            a(f"")
            scores_by_model = defaultdict(lambda: defaultdict(list))
            for t in qt:
                scores_by_model[t["model"]][t["category"]].append(t["passed"])
            a("| Modell | Reasoning | Deutsch | Coding | Gesamt |")
            a("|---|---|---|---|---|")
            for model, cats in sorted(scores_by_model.items()):
                def fmt(cat):
                    v = cats.get(cat, [])
                    return f"{sum(v)}/{len(v)}" if v else "—"
                total = [t["passed"] for t in qt if t["model"] == model]
                gs = f"{sum(total)}/{len(total)}" if total else "—"
                a(f"| `{model}` | {fmt('reasoning')} | {fmt('deutsch')} | {fmt('coding')} | {gs} |")
            a(f"")

        # Löschvorschläge
        a(f"## Löschvorschläge")
        a(f"")
        if dominated:
            a(f"| Modell | TPS | Dominiert durch |")
            a(f"|---|---|---|")
            for d in dominated:
                bt = f"{d['better_by']} (TPS={d['better_tps']})" if d["better_tps"] else d["better_by"]
                a(f"| `{d['model']}` | {d['mean_tps']:.1f} | {bt} |")
            a(f"")
            a(f"```bash")
            for d in dominated:
                a(f"ollama rm {d['model']}")
            a(f"```")
        else:
            a(f"Keine dominierten Modelle.")
        a(f"")

        # Download-Empfehlungen
        a(f"## Download-Empfehlungen")
        a(f"")
        if candidates:
            a(f"| Modell | Erw. Klasse | Kategorien | Begründung |")
            a(f"|---|---|---|---|")
            for c in candidates:
                a(f"| `{c['tag']}` | {c['expected_class']} | {', '.join(c['categories'])} | {c['reason']} |")
            a(f"")
            a(f"```bash")
            a(f"uv run evaluator.py download")
            a(f"```")
        else:
            a(f"Alle Kandidaten installiert.")
        a(f"")

        # Vollständige Modellliste
        a(f"## Vollständige Modellliste")
        a(f"")
        a(f"| Modell | Status | TPS | Klasse | Params | Quant | VRAM | Qualität | Notes |")
        a(f"|---|---|---|---|---|---|---|---|---|")
        for m in sorted(all_models.values(), key=lambda x: x["mean_tps"], reverse=True):
            cls   = self._tps_class(m["mean_tps"])
            par   = f"{m['params_b']:.0f}B" if m["params_b"] else "—"
            quant = m["quant"] or "—"
            vram  = f"{m['vram_gb_est']:.0f} GB" if m["vram_gb_est"] else "—"
            notes = m["notes"] or "—"
            status = self.db["models"].get(m["model"], {}).get("status", "—")
            qs    = f"{m['quality_score']:.2f}" if m.get("quality_score") is not None else "—"
            excl  = " ⛔" if self.is_excluded(m["model"]) else ""
            a(f"| `{m['model']}`{excl} | {status} | {m['mean_tps']:.1f} | {cls} | {par} | {quant} | {vram} | {qs} | {notes} |")
        a(f"")

        with open(REPORT_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"Bericht gespeichert: {REPORT_FILE}")

    # -----------------------------------------------------------------------
    # Vollständiger Durchlauf
    # -----------------------------------------------------------------------

    def run_all(self):
        """Vollautomatischer Gesamtdurchlauf."""
        start = time.time()
        print(f"=== OllamaEvaluator — Gesamtdurchlauf {datetime.now().isoformat(timespec='seconds')} ===", flush=True)
        print(f"    Server: {TARGET_OLLAMA}  Kontexte: {CONTEXT_SIZES}", flush=True)

        # CSV-Migration beim ersten Start
        import socket
        host = socket.gethostname().upper()
        for csv_path in [
            os.path.join(RESULTS_DIR, f"{host}.csv"), f"{host}.csv",
            os.path.join(RESULTS_DIR, "GKOM.csv"), "GKOM.csv",
            os.path.join(RESULTS_DIR, "192-168-1-15.csv"), "192-168-1-15.csv",
        ]:
            if os.path.exists(csv_path):
                self.import_csv(csv_path)

        self.enrich_metadata()
        self.benchmark_missing()
        self.enrich_metadata()
        self.evaluate()
        self.suggest_deletions()

        candidates = self.find_candidates()
        downloaded = self.download_candidates(candidates)

        if downloaded and any(d["ok"] for d in downloaded):
            print("Neue Modelle heruntergeladen — benchmarke ...")
            self.benchmark_missing()
            self.enrich_metadata()

        self.quality_all()
        self.report()

        elapsed = time.time() - start
        h, r = divmod(int(elapsed), 3600)
        m, s = divmod(r, 60)
        print(f"=== Fertig {datetime.now().isoformat(timespec='seconds')}  Laufzeit {h:02d}:{m:02d}:{s:02d} ===", flush=True)
        print(f"Bericht: {REPORT_FILE}", flush=True)
        print(f"Daten:   {self.db_file}", flush=True)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    ev = OllamaEvaluator()
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"

    if cmd == "enrich":
        ev.enrich_metadata()
    elif cmd == "benchmark":
        ev.benchmark_missing()
    elif cmd == "quality":
        ev.quality_all()
    elif cmd == "evaluate":
        results, matrix, slow, _ = ev.evaluate()
        col_w = 26
        print(f"\n{'':20} | " + " | ".join(f"{c[0]:<{col_w}}" for c in TPS_CLASSES))
        print("-" * 20 + "-+-" + "-+-".join("-" * col_w for _ in TPS_CLASSES))
        for cat in CATEGORIES:
            cells = [f"{matrix[cat][c[0]]['model'][:col_w-1]:<{col_w}}" if matrix[cat].get(c[0]) else f"{'-':<{col_w}}" for c in TPS_CLASSES]
            print(f"{cat:<20} | " + " | ".join(cells))
    elif cmd == "report":
        ev.report()
    elif cmd == "suggest":
        ev.suggest_deletions()
    elif cmd == "candidates":
        ev.find_candidates()
    elif cmd == "download":
        ev.download_candidates(interactive=True)
    elif cmd == "delete":
        tags = sys.argv[2:]
        if not tags:
            print("Verwendung: uv run evaluator.py delete MODEL [MODEL ...]")
        else:
            for tag in tags:
                ev.delete_model(tag)
    elif cmd == "list":
        ev.list_models()
    elif cmd == "exclude":
        if len(sys.argv) < 4:
            print("Verwendung: uv run evaluator.py exclude MODEL 'GRUND'")
        else:
            ev.exclude(sys.argv[2], sys.argv[3])
    elif cmd == "import":
        if len(sys.argv) < 3:
            print("Verwendung: uv run evaluator.py import DATEI.csv")
        else:
            ev.import_csv(sys.argv[2])
    else:
        ev.run_all()
