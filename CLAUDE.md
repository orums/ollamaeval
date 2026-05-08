# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**ollamawd** is a Python toolkit for benchmarking, evaluating, and chatting with local [Ollama](https://ollama.com/) LLM servers.

## Environment

- Python 3.13, managed with **uv** (see `pyproject.toml`)
- Virtual environment: `.venv/` (created by uv)
- Dependencies: `requests`, `psutil`

## Common Commands

```powershell
# Set up / sync dependencies
uv sync

# Full evaluation pipeline
uv run evaluator.py

# Or step by step
uv run evaluator.py benchmark
uv run evaluator.py quality
uv run evaluator.py report

# Interactive chat client
uv run run.py

# Legacy multi-server benchmark (CSV output)
uv run benchmark.py
```

## Architecture

### `evaluator.py` — Main Evaluation Engine (primary script)

Single entry point for all evaluation tasks. CLI subcommands: `enrich`, `benchmark`, `quality`, `evaluate`, `report`, `suggest`, `candidates`, `download`, `delete`, `list`, `exclude`, `import`. Stores all results in `results/ollamawd_data.json`, generates `results/evaluation_report.md`.

### `config.py` — Environment Detection

Auto-detects whether running on the Geekom A9 (Linux, hostname GKOM) or Windows desktop, and sets `LOCAL_OLLAMA`, `REMOTE_OLLAMA`, `TARGET_OLLAMA` accordingly. Also defines `CONTEXT_SIZES`, `BENCHMARK_TIMEOUT`, `RESULTS_DIR`.

### `run.py` — Interactive CLI Chat Client

Connects to `POST /api/generate` with streaming. Active model set via `DEFAULT_MODEL` at the top of the file.

### `run_all.py` — Convenience Wrapper

Imports `OllamaEvaluator` and calls `.run_all()` (enrich → benchmark → quality → report).

### `benchmark.py` — Legacy Multi-Server Benchmark

Thread-based concurrent benchmark across multiple servers. Configure targets in `SERVERS`. Outputs CSV to `results/`. Largely superseded by `evaluator.py`.

### PowerShell Scripts (Windows helpers)

- `syncgkom.ps1` — push Python files to Geekom A9 via SCP, pull results back
- `watch_benchmarks.ps1` — live color-coded benchmark dashboard (polls JSON every 30s)
- `updateollama.ps1` — pull latest version of all installed Ollama models
- `updateuv.ps1` — self-update uv and all uv-managed tools
