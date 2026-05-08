# ollamawd

A Python toolkit for benchmarking, evaluating, and chatting with local [Ollama](https://ollama.com/) LLM servers.

## Features

- **Benchmark** — measures tokens/second across multiple context sizes
- **Quality tests** — automated pass/fail scoring for reasoning, German language, and coding tasks
- **Evaluation report** — ranked model matrix with Pareto-based deletion suggestions
- **Interactive chat** — streaming CLI client (`run.py`)
- **Live monitoring** — real-time benchmark dashboard via PowerShell (`watch_benchmarks.ps1`)
- **Multi-machine** — automatic environment detection (Linux/Windows), sync script for remote hosts

## Requirements

- [Ollama](https://ollama.com/) running locally (default: `http://localhost:11434`)
- Python 3.13
- [uv](https://docs.astral.sh/uv/) (package manager)

## Quick Start

```powershell
# Install dependencies
uv sync

# Run full evaluation (benchmark + quality tests + report)
uv run evaluator.py

# Interactive chat
uv run run.py
```

## CLI Reference — `evaluator.py`

| Command | Description |
| --- | --- |
| *(no args)* | Full pipeline: enrich → benchmark → quality → report |
| `enrich` | Fetch metadata for all installed models |
| `benchmark` | Benchmark models with missing results |
| `quality` | Run quality tests (reasoning / German / coding) |
| `evaluate` | Score models and build ranking matrix |
| `report` | Generate `results/evaluation_report.md` |
| `list` | Show installed models and their status |
| `candidates` | Show recommended models not yet installed |
| `download` | Interactively select and pull candidate models |
| `suggest` | Suggest models to delete (Pareto-dominated) |
| `exclude MODEL "reason"` | Mark a model as excluded |
| `delete MODEL [...]` | Remove model from Ollama and database |
| `import FILE.csv` | Import legacy benchmark results from CSV |

## Architecture

| File | Purpose |
| --- | --- |
| `evaluator.py` | Main evaluation engine — benchmark, quality tests, scoring, reports |
| `run.py` | Streaming CLI chat client |
| `run_all.py` | Convenience wrapper: runs the full evaluation pipeline |
| `benchmark.py` | Legacy multi-server benchmark (CSV output, multi-threaded) |
| `config.py` | Auto-detects environment (Linux/Windows) and sets Ollama URLs |
| `syncgkom.ps1` | Push code to remote host, pull results back via SCP |
| `watch_benchmarks.ps1` | Live color-coded benchmark progress dashboard |
| `updateollama.ps1` | Pull latest version of all installed Ollama models |
| `dl-models.ps1` | Initial model download list for RTX 2000 Ada + 64 GB RAM |
| `updateuv.ps1` | Self-update uv and all uv-managed tools |

## Output

- `results/evaluation_report.md` — ranked model matrix, quality scores, deletion suggestions
- `results/ollamawd_data.json` — full benchmark and quality test database (JSON)

## Ollama API

Scripts communicate directly with the Ollama REST API — no Ollama SDK required.

| Endpoint | Usage |
| --- | --- |
| `POST /api/generate` | Generate a completion (streaming or non-streaming) |
| `GET /api/tags` | List installed models |

Default endpoint: `http://localhost:11434`

## Hardware

Developed and tested on a **Geekom A9** (AMD Ryzen AI 9 HX 370, 30 GB RAM + 32 GB integrated VRAM, ROCm). Works on any machine running Ollama.

## License

MIT
