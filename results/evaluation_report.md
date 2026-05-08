# Geekom A9 — Modell-Evaluation

**Stand:** 2026-05-08 13:17  
**Modelle gesamt:** 28  
**Kontextgrössen:** 32768 / 65536  
**Mindest-TPS:** 5  
**Ausgeschlossen (< 5 TPS):** `gemma3:27b`, `mistral-small3.2:24b`, `qwen3:32b`, `qwen2.5-coder:32b`  

## Geschwindigkeitsklassen

| Klasse | TPS | Einsatz |
|---|---|---|
| Comfortable | 5-15 | Lange Texte, Batch |
| Fast | 15-30 | Interaktiver Chat |
| Snappy | 30-50 | Echtzeit |
| Ultra | > 50 | Kleinmodelle |

## Auswertungsmatrix

| Kategorie | Comfortable | Fast | Snappy | Ultra |
|---|---|---|---|---|
| Coding | **llama3.1:latest**<br/>13.2 TPS, HE=89%, MMLU=84%, Q=0.91 | **phi4-mini:latest**<br/>27.4 TPS, HE=82%, MMLU=84%, Q=0.73 | **llama3.2:latest**<br/>30.7 TPS, HE=55%, MMLU=58%, Q=0.82 | — |
| Allgemein | **llama3.1:latest**<br/>13.2 TPS, HE=89%, MMLU=84%, Q=0.91 | **phi4-mini:latest**<br/>27.4 TPS, HE=82%, MMLU=84%, Q=0.73 | **llama3.2:latest**<br/>30.7 TPS, HE=55%, MMLU=58%, Q=0.82 | — |
| Multilingual | **llama3.1:latest**<br/>13.2 TPS, HE=89%, MMLU=84%, Q=0.91 | **phi4-mini:latest**<br/>27.4 TPS, HE=82%, MMLU=84%, Q=0.73 | **gemma2:2b**<br/>41.2 TPS, HE=51%, MMLU=52%, Q=0.91 | — |
| Effizienz | **llama3.1:latest**<br/>13.2 TPS, HE=89%, MMLU=84%, Q=0.91 | **phi4-mini:latest**<br/>27.4 TPS, HE=82%, MMLU=84%, Q=0.73 | **gemma2:2b**<br/>41.2 TPS, HE=51%, MMLU=52%, Q=0.91 | — |

## Ranglisten je Kategorie

### Coding

| Rang | Modell | TPS | Klasse | Score | Qualität | HumanEval | MMLU | Multi | VRAM |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `llama3.1:latest` | 13.2 | Comfortable | 0.886 | 0.91 | 89% | 84% | — | 5 GB |
| 2 | `phi4-mini:latest` | 27.4 | Fast | 0.825 | 0.73 | 82% | 84% | ✓ | 2 GB |
| 3 | `nemotron-cascade-2:30b` | 23.6 | Fast | 0.792 | 0.91 | 88% | 82% | — | 21 GB |
| 4 | `gemma4:e4b` | 22.5 | Fast | 0.704 | 1.00 | 70% | 66% | ✓ | 5 GB |
| 5 | `llama3.2:latest` | 30.7 | Snappy | 0.582 | 0.82 | 55% | 58% | — | 2 GB |
| 6 | `gemma2:2b` | 41.2 | Snappy | 0.549 | 0.91 | 51% | 52% | ✓ | 2 GB |

### Allgemein

| Rang | Modell | TPS | Klasse | Score | Qualität | HumanEval | MMLU | Multi | VRAM |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `phi4-mini:latest` | 27.4 | Fast | 0.843 | 0.73 | 82% | 84% | ✓ | 2 GB |
| 2 | `llama3.1:latest` | 13.2 | Comfortable | 0.841 | 0.91 | 89% | 84% | — | 5 GB |
| 3 | `nemotron-cascade-2:30b` | 23.6 | Fast | 0.738 | 0.91 | 88% | 82% | — | 21 GB |
| 4 | `gemma4:e4b` | 22.5 | Fast | 0.668 | 1.00 | 70% | 66% | ✓ | 5 GB |
| 5 | `llama3.2:latest` | 30.7 | Snappy | 0.609 | 0.82 | 55% | 58% | — | 2 GB |
| 6 | `gemma2:2b` | 41.2 | Snappy | 0.558 | 0.91 | 51% | 52% | ✓ | 2 GB |

### Multilingual

| Rang | Modell | TPS | Klasse | Score | Qualität | HumanEval | MMLU | Multi | VRAM |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `phi4-mini:latest` | 27.4 | Fast | 0.857 | 0.73 | 82% | 84% | ✓ | 2 GB |
| 2 | `llama3.1:latest` | 13.2 | Comfortable | 0.756 | 0.91 | 89% | 84% | — | 5 GB |
| 3 | `gemma4:e4b` | 22.5 | Fast | 0.698 | 1.00 | 70% | 66% | ✓ | 5 GB |
| 4 | `nemotron-cascade-2:30b` | 23.6 | Fast | 0.697 | 0.91 | 88% | 82% | — | 21 GB |
| 5 | `gemma2:2b` | 41.2 | Snappy | 0.587 | 0.91 | 51% | 52% | ✓ | 2 GB |
| 6 | `llama3.2:latest` | 30.7 | Snappy | 0.537 | 0.82 | 55% | 58% | — | 2 GB |

### Effizienz

| Rang | Modell | TPS | Klasse | Score | Qualität | HumanEval | MMLU | Multi | VRAM |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `phi4-mini:latest` | 27.4 | Fast | 3.320 | 0.73 | 82% | 84% | ✓ | 2 GB |
| 2 | `gemma2:2b` | 41.2 | Snappy | 3.219 | 0.91 | 51% | 52% | ✓ | 2 GB |
| 3 | `llama3.2:latest` | 30.7 | Snappy | 2.691 | 0.82 | 55% | 58% | — | 2 GB |
| 4 | `llama3.1:latest` | 13.2 | Comfortable | 1.663 | 0.91 | 89% | 84% | — | 5 GB |
| 5 | `gemma4:e4b` | 22.5 | Fast | 1.308 | 1.00 | 70% | 66% | ✓ | 5 GB |
| 6 | `nemotron-cascade-2:30b` | 23.6 | Fast | 0.411 | 0.91 | 88% | 82% | — | 21 GB |

## Top-Empfehlungen

- **Coding:** `llama3.1:latest` — 13.2 TPS, Score=0.886, HumanEval=89%, MMLU=84%, Qualität=0.91
- **Allgemein:** `phi4-mini:latest` — 27.4 TPS, Score=0.843, HumanEval=82%, MMLU=84%, Qualität=0.73
- **Multilingual:** `phi4-mini:latest` — 27.4 TPS, Score=0.857, HumanEval=82%, MMLU=84%, Qualität=0.73
- **Effizienz:** `phi4-mini:latest` — 27.4 TPS, Score=3.320, HumanEval=82%, MMLU=84%, Qualität=0.73

## TPS nach Kontextgrösse

Grosse Kontextfenster verlangsamen manche Modelle stark — andere kaum.

| Modell | 2048 ctx | 8192 ctx | 16384 ctx | 32768 ctx | 65536 ctx | Abfall |
|---|---|---|---|---|---|---|
| `gemma2:2b` | — | — | — | 41.2 | 41.3 | -0.1 |
| `llama3.2:latest` | 34.2 | 17.3 | 34.1 | 33.7 | 34.1 | +0.2 |
| `phi4-mini:latest` | — | — | — | 27.4 | 27.4 | -0.1 |
| `nemotron-cascade-2:30b` | 21.3 | 23.6 | 22.8 | 25.2 | 25.2 | -3.9 |
| `gemma4:e4b` | — | — | — | 22.5 | 22.5 | +0.0 |
| `llama3.1:latest` | 13.6 | 16.1 | 7.6 | 14.9 | 14.0 | -0.4 |

## Qualitätstests

| Modell | Reasoning | Deutsch | Coding | Gesamt |
|---|---|---|---|---|
| `deepseek-r1:14b` | 4/5 | 2/3 | 2/3 | 8/11 |
| `gemma2:2b` | 5/5 | 3/3 | 2/3 | 10/11 |
| `gemma3:12b` | 0/5 | 0/3 | 0/3 | 0/11 |
| `gemma3:27b` | 5/5 | 3/3 | 3/3 | 11/11 |
| `gemma4:26b` | 5/5 | 3/3 | 3/3 | 11/11 |
| `gemma4:e4b` | 5/5 | 3/3 | 3/3 | 11/11 |
| `gemma4:latest` | 5/5 | 3/3 | 3/3 | 11/11 |
| `llama3.1:latest` | 4/5 | 3/3 | 3/3 | 10/11 |
| `llama3.2:1b` | 0/5 | 0/3 | 0/3 | 0/11 |
| `llama3.2:latest` | 4/5 | 3/3 | 2/3 | 9/11 |
| `mistral-small3.2:24b` | 5/5 | 3/3 | 3/3 | 11/11 |
| `nemotron-cascade-2:30b` | 5/5 | 3/3 | 2/3 | 10/11 |
| `nemotron3:33b` | 5/5 | 3/3 | 2/3 | 10/11 |
| `phi4-mini-reasoning:latest` | 4/5 | — | — | 4/5 |
| `phi4-mini:latest` | 4/5 | 2/3 | 2/3 | 8/11 |
| `phi4:latest` | 5/5 | 3/3 | 3/3 | 11/11 |
| `qwen2.5-coder:32b` | 0/5 | 0/3 | 0/3 | 0/11 |
| `qwen2.5:7b` | 5/5 | 3/3 | 3/3 | 11/11 |
| `qwen3-coder-next:latest` | 0/5 | 0/3 | 0/3 | 0/11 |
| `qwen3-coder:30b` | 0/5 | 0/3 | 0/3 | 0/11 |
| `qwen3.5:35b` | 0/5 | 0/3 | 0/3 | 0/11 |
| `qwen3:14b` | 5/5 | 3/3 | 3/3 | 11/11 |
| `qwen3:32b` | 5/5 | 3/3 | 2/3 | 10/11 |
| `qwen3:8b` | 5/5 | 3/3 | 2/3 | 10/11 |
| `richardyoung/olmocr2:7b-q8` | 0/5 | 0/3 | 0/3 | 0/11 |

## Löschvorschläge

| Modell | TPS | Dominiert durch |
|---|---|---|
| `gemma4:e4b` | 22.5 | nemotron-cascade-2:30b (TPS=23.62) |

```bash
ollama rm gemma4:e4b
```

## Download-Empfehlungen

Alle Kandidaten installiert.

## Vollständige Modellliste

| Modell | Status | TPS | Klasse | Params | Quant | VRAM | Qualität | Notes |
|---|---|---|---|---|---|---|---|---|
| `llama3.2:1b` ⛔ | excluded | 55.5 | Ultra | 1B | — | 1 GB | 0.00 | Dense 1B, Meta |
| `gemma2:2b` | quality_tested | 41.2 | Snappy | 3B | Q4_0 | 2 GB | 0.91 | Dense, Google |
| `llama3.2:latest` | quality_tested | 30.7 | Snappy | 3B | Q4_K_M | 2 GB | 0.82 | Dense 3B, Meta |
| `qwen3-coder:30b` ⛔ | excluded | 29.6 | Fast | — | — | — | 0.00 | — |
| `phi4-mini:latest` | quality_tested | 27.4 | Fast | 4B | Q4_K_M | 2 GB | 0.73 | Dense, Microsoft |
| `nemotron3:33b` ⛔ | excluded | 24.7 | Fast | — | — | — | 0.91 | — |
| `nemotron-cascade-2:30b` | quality_tested | 23.6 | Fast | 32B | Q4_K_M | 21 GB | 0.91 | MoE 3B aktiv, NVIDIA Hybrid-Mamba |
| `gemma4:e4b` | quality_tested | 22.5 | Fast | 8B | Q4_K_M | 5 GB | 1.00 | MoE Edge 4.5B aktiv, Vision+Audio, Google |
| `phi4-mini-reasoning:latest` ⛔ | excluded | 21.8 | Fast | 4B | Q4_K_M | 2 GB | — | Dense, Microsoft |
| `gemma4:latest` ⛔ | excluded | 20.4 | Fast | 4B | — | 3 GB | 1.00 | MoE Edge 4.5B aktiv, Vision+Audio, Google (=e4b) |
| `gemma4:26b` ⛔ | excluded | 20.1 | Fast | 26B | — | 17 GB | 1.00 | MoE 3.8B aktiv, Vision, 256K Kontext, Google |
| `qwen3.5:35b` ⛔ | excluded | 18.2 | Fast | — | — | — | 0.00 | — |
| `qwen2.5:7b` ⛔ | excluded | 16.4 | Fast | 7B | — | 5 GB | 1.00 | Dense, Alibaba |
| `deepseek-r1:8b` ⛔ | excluded | 14.4 | Comfortable | 8B | Q4_K_M | 5 GB | — | MoE Reasoning, DeepSeek |
| `llama3.1:latest` | quality_tested | 13.2 | Comfortable | 8B | Q4_K_M | 5 GB | 0.91 | Dense, Meta |
| `laguna-xs.2:latest` ⛔ | excluded | 12.9 | Comfortable | 33B | Q4_K_M | 22 GB | — | MoE 3B aktiv / 33B total, Poolside AI, SWE-bench 68% |
| `qwen3:8b` ⛔ | excluded | 11.6 | Comfortable | 8B | — | 5 GB | 0.91 | Dense, Alibaba |
| `qwen3-coder-next:latest` ⛔ | excluded | 8.2 | Comfortable | — | — | — | 0.00 | — |
| `gemma3:12b` ⛔ | excluded | 8.1 | Comfortable | 12B | — | 8 GB | 0.00 | Dense, Google |
| `deepseek-r1:14b` ⛔ | excluded | 7.3 | Comfortable | 7B | — | 5 GB | 0.73 | MoE Reasoning, DeepSeek |
| `phi4:latest` ⛔ | excluded | 6.6 | Comfortable | 14B | — | 9 GB | 1.00 | Dense, Microsoft |
| `richardyoung/olmocr2:7b-q8` ⛔ | excluded | 6.3 | Comfortable | — | — | — | 0.00 | — |
| `qwen3:14b` ⛔ | excluded | 5.7 | Comfortable | 14B | — | 9 GB | 1.00 | Dense, Alibaba |
| `devstral-small-2:24b` ⛔ | excluded | 5.3 | Comfortable | 24B | Q4_K_M | 16 GB | — | Dense Coding-Agent, Mistral AI, SWE-bench 58% |
| `mistral-small3.2:24b` ⛔ | excluded | 4.2 | Slow | 24B | — | 16 GB | 1.00 | Dense, Mistral AI |
| `gemma3:27b` ⛔ | excluded | 3.0 | Slow | 27B | — | 18 GB | 1.00 | Dense, Google |
| `qwen3:32b` ⛔ | excluded | 3.0 | Slow | 32B | — | 21 GB | 0.91 | Dense, Alibaba |
| `qwen2.5-coder:32b` ⛔ | excluded | 2.7 | Slow | 32B | — | 21 GB | 0.00 | Dense Coder, Alibaba |
