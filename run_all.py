"""
run_all.py — Startet den vollständigen OllamaEvaluator-Durchlauf.

Kurzform für: uv run evaluator.py

Verwendung:
    uv run run_all.py
"""

from evaluator import OllamaEvaluator

ev = OllamaEvaluator()
ev.run_all()
