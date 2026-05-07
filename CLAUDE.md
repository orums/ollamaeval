# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**ollamawd** is a Python toolkit for interacting with and benchmarking local [Ollama](https://ollama.com/) LLM servers. It includes a CLI chat client, a multi-server benchmark suite, and PowerShell/shell helper scripts for managing Ollama installations and models.

## Environment

- Python 3.13, managed with **uv** (see `pyproject.toml`)
- Virtual environment: `.venv/` (created by uv)
- Dependencies: `requests`, `psutil`

## Common Commands

```powershell
# Set up / sync dependencies
uv sync

# Run the chat client (connects to local Ollama at localhost:11434)
uv run run.py

# Run the benchmark suite (edits SERVERS list in benchmark.py first)
uv run benchmark.py

# Update all installed Ollama models (PowerShell)
.\updateollama.ps1

# Update uv itself and all uv-managed tools
.\updateuv.ps1

# Download a recommended model set for RTX 2000 Ada / 64 GB RAM
.\dl-models.ps1
```

## Architecture

### `run.py` — Interactive CLI Chat Client
Connects to the Ollama `/api/generate` endpoint with streaming enabled. The active model is set via `DEFAULT_MODEL` at the top of the file (currently `qwen3-coder`). The main loop reads from stdin and streams token-by-token output back to the terminal.

### `benchmark.py` — Multi-Server Benchmark Suite
Runs every installed model on each configured server across multiple context sizes (`CONTEXT_SIZES`), records tokens/second, load time, and generation time, and appends results to a per-server CSV file (e.g. `HOSTNAME.csv`). Each server is benchmarked concurrently in its own thread. Configure target servers in the `SERVERS` list at the top of the file. The benchmark prompt is a fixed German technical question (`TEST_PROMPT`).

### PowerShell / Shell Scripts
- `updateollama.ps1` / `updateollama.sh` — pull the latest version of every locally installed Ollama model.
- `dl-models.ps1` — initial model download list tuned for an RTX 2000 Ada GPU with 64 GB system RAM.
- `runqwen2.5.ps1` — launch `qwen2.5-coder:14b` with a 32 k context window.
- `updateuv.ps1` — self-update uv and all uv-managed Python tools.

## Ollama API Basics

All scripts talk directly to the Ollama REST API:
- `POST /api/generate` — generate a completion (streaming or non-streaming)
- `GET /api/tags` — list installed models

Default local endpoint: `http://localhost:11434`. The benchmark suite also targets `http://192.168.1.15:11434` (network host) and `http://127.0.0.1:11435` (second local instance) — adjust `SERVERS` as needed.
