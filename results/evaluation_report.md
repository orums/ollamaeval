# Geekom A9 — Modell-Evaluation

**Stand:** 2026-05-08 09:52  
**Modelle gesamt:** 23  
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
| Coding | **llama3.1:latest**<br/>13.2 TPS, HE=89%, MMLU=84%, Q=0.91 | **gemma4:latest**<br/>20.4 TPS, HE=85%, MMLU=76%, Q=1.00 | **llama3.2:latest**<br/>30.7 TPS, HE=55%, MMLU=58%, Q=0.82 | **llama3.2:1b**<br/>55.5 TPS, HE=45%, MMLU=50%, Q=0.00 |
| Allgemein | **phi4:latest**<br/>6.6 TPS, HE=82%, MMLU=84%, Q=1.00 | **phi4-mini:latest**<br/>27.4 TPS, HE=82%, MMLU=84%, Q=0.73 | **llama3.2:latest**<br/>30.7 TPS, HE=55%, MMLU=58%, Q=0.82 | **llama3.2:1b**<br/>55.5 TPS, HE=45%, MMLU=50%, Q=0.00 |
| Multilingual | **phi4:latest**<br/>6.6 TPS, HE=82%, MMLU=84%, Q=1.00 | **phi4-mini:latest**<br/>27.4 TPS, HE=82%, MMLU=84%, Q=0.73 | **gemma2:2b**<br/>41.2 TPS, HE=51%, MMLU=52%, Q=0.91 | **llama3.2:1b**<br/>55.5 TPS, HE=45%, MMLU=50%, Q=0.00 |
| Effizienz | **llama3.1:latest**<br/>13.2 TPS, HE=89%, MMLU=84%, Q=0.91 | **phi4-mini:latest**<br/>27.4 TPS, HE=82%, MMLU=84%, Q=0.73 | **gemma2:2b**<br/>41.2 TPS, HE=51%, MMLU=52%, Q=0.91 | **llama3.2:1b**<br/>55.5 TPS, HE=45%, MMLU=50%, Q=0.00 |

## Ranglisten je Kategorie

### Coding

| Rang | Modell | TPS | Klasse | Score | Qualität | HumanEval | MMLU | Multi | VRAM |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `llama3.1:latest` | 13.2 | Comfortable | 0.889 | 0.91 | 89% | 84% | — | 5 GB |
| 2 | `deepseek-r1:14b` | 7.3 | Comfortable | 0.862 | 0.73 | 87% | 79% | ✓ | 10 GB |
| 3 | `qwen3:14b` | 5.7 | Comfortable | 0.861 | 1.00 | 87% | 80% | ✓ | 10 GB |
| 4 | `gemma4:latest` | 20.4 | Fast | 0.839 | 1.00 | 85% | 76% | ✓ | 5 GB |
| 5 | `phi4:latest` | 6.6 | Comfortable | 0.828 | 1.00 | 82% | 84% | ✓ | 10 GB |
| 6 | `phi4-mini:latest` | 27.4 | Fast | 0.827 | 0.73 | 82% | 84% | ✓ | 2 GB |
| 7 | `qwen3:8b` | 11.6 | Comfortable | 0.821 | 0.91 | 82% | 77% | ✓ | 5 GB |
| 8 | `nemotron-cascade-2:30b` | 23.6 | Fast | 0.812 | 0.91 | 88% | 82% | — | 21 GB |
| 9 | `gemma4:26b` | 20.1 | Fast | 0.810 | 1.00 | 85% | 76% | ✓ | 17 GB |
| 10 | `qwen2.5:7b` | 16.4 | Fast | 0.810 | 1.00 | 80% | 79% | ✓ | 5 GB |
| 11 | `gemma3:12b` | 8.1 | Comfortable | 0.756 | 0.00 | 75% | 70% | ✓ | 8 GB |
| 12 | `llama3.2:latest` | 30.7 | Snappy | 0.585 | 0.82 | 55% | 58% | — | 2 GB |
| 13 | `gemma2:2b` | 41.2 | Snappy | 0.551 | 0.91 | 51% | 52% | ✓ | 2 GB |
| 14 | `llama3.2:1b` | 55.5 | Ultra | 0.496 | 0.00 | 45% | 50% | — | 1 GB |
| 15 | `richardyoung/olmocr2:7b-q8` | 6.3 | Comfortable | 0.083 | 0.00 | — | — | — | — |
| 16 | `qwen3-coder:30b` | 29.6 | Fast | 0.074 | 0.00 | — | — | — | — |
| 17 | `qwen3.5:35b` | 18.2 | Fast | 0.056 | 0.00 | — | — | — | — |
| 18 | `nemotron3:33b` | 24.7 | Fast | 0.046 | 0.91 | — | — | — | 22 GB |
| 19 | `qwen3-coder-next:latest` | 8.2 | Comfortable | 0.000 | 0.00 | — | — | — | — |

### Allgemein

| Rang | Modell | TPS | Klasse | Score | Qualität | HumanEval | MMLU | Multi | VRAM |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `phi4:latest` | 6.6 | Comfortable | 0.846 | 1.00 | 82% | 84% | ✓ | 10 GB |
| 2 | `phi4-mini:latest` | 27.4 | Fast | 0.845 | 0.73 | 82% | 84% | ✓ | 2 GB |
| 3 | `llama3.1:latest` | 13.2 | Comfortable | 0.844 | 0.91 | 89% | 84% | — | 5 GB |
| 4 | `qwen2.5:7b` | 16.4 | Fast | 0.801 | 1.00 | 80% | 79% | ✓ | 5 GB |
| 5 | `qwen3:14b` | 5.7 | Comfortable | 0.798 | 1.00 | 87% | 80% | ✓ | 10 GB |
| 6 | `deepseek-r1:14b` | 7.3 | Comfortable | 0.790 | 0.73 | 87% | 79% | ✓ | 10 GB |
| 7 | `qwen3:8b` | 11.6 | Comfortable | 0.775 | 0.91 | 82% | 77% | ✓ | 5 GB |
| 8 | `nemotron-cascade-2:30b` | 23.6 | Fast | 0.758 | 0.91 | 88% | 82% | — | 21 GB |
| 9 | `gemma4:latest` | 20.4 | Fast | 0.758 | 1.00 | 85% | 76% | ✓ | 5 GB |
| 10 | `gemma4:26b` | 20.1 | Fast | 0.729 | 1.00 | 85% | 76% | ✓ | 17 GB |
| 11 | `gemma3:12b` | 8.1 | Comfortable | 0.712 | 0.00 | 75% | 70% | ✓ | 8 GB |
| 12 | `llama3.2:latest` | 30.7 | Snappy | 0.612 | 0.82 | 55% | 58% | — | 2 GB |
| 13 | `gemma2:2b` | 41.2 | Snappy | 0.560 | 0.91 | 51% | 52% | ✓ | 2 GB |
| 14 | `llama3.2:1b` | 55.5 | Ultra | 0.541 | 0.00 | 45% | 50% | — | 1 GB |
| 15 | `richardyoung/olmocr2:7b-q8` | 6.3 | Comfortable | 0.083 | 0.00 | — | — | — | — |
| 16 | `qwen3-coder:30b` | 29.6 | Fast | 0.074 | 0.00 | — | — | — | — |
| 17 | `qwen3.5:35b` | 18.2 | Fast | 0.056 | 0.00 | — | — | — | — |
| 18 | `nemotron3:33b` | 24.7 | Fast | 0.046 | 0.91 | — | — | — | 22 GB |
| 19 | `qwen3-coder-next:latest` | 8.2 | Comfortable | 0.000 | 0.00 | — | — | — | — |

### Multilingual

| Rang | Modell | TPS | Klasse | Score | Qualität | HumanEval | MMLU | Multi | VRAM |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `phi4:latest` | 6.6 | Comfortable | 0.859 | 1.00 | 82% | 84% | ✓ | 10 GB |
| 2 | `phi4-mini:latest` | 27.4 | Fast | 0.859 | 0.73 | 82% | 84% | ✓ | 2 GB |
| 3 | `qwen3:14b` | 5.7 | Comfortable | 0.819 | 1.00 | 87% | 80% | ✓ | 10 GB |
| 4 | `qwen2.5:7b` | 16.4 | Fast | 0.817 | 1.00 | 80% | 79% | ✓ | 5 GB |
| 5 | `deepseek-r1:14b` | 7.3 | Comfortable | 0.811 | 0.73 | 87% | 79% | ✓ | 10 GB |
| 6 | `qwen3:8b` | 11.6 | Comfortable | 0.796 | 0.91 | 82% | 77% | ✓ | 5 GB |
| 7 | `gemma4:latest` | 20.4 | Fast | 0.783 | 1.00 | 85% | 76% | ✓ | 5 GB |
| 8 | `gemma4:26b` | 20.1 | Fast | 0.769 | 1.00 | 85% | 76% | ✓ | 17 GB |
| 9 | `llama3.1:latest` | 13.2 | Comfortable | 0.758 | 0.91 | 89% | 84% | — | 5 GB |
| 10 | `gemma3:12b` | 8.1 | Comfortable | 0.736 | 0.00 | 75% | 70% | ✓ | 8 GB |
| 11 | `nemotron-cascade-2:30b` | 23.6 | Fast | 0.707 | 0.91 | 88% | 82% | — | 21 GB |
| 12 | `gemma2:2b` | 41.2 | Snappy | 0.588 | 0.91 | 51% | 52% | ✓ | 2 GB |
| 13 | `llama3.2:latest` | 30.7 | Snappy | 0.538 | 0.82 | 55% | 58% | — | 2 GB |
| 14 | `llama3.2:1b` | 55.5 | Ultra | 0.471 | 0.00 | 45% | 50% | — | 1 GB |
| 15 | `richardyoung/olmocr2:7b-q8` | 6.3 | Comfortable | 0.041 | 0.00 | — | — | — | — |
| 16 | `qwen3-coder:30b` | 29.6 | Fast | 0.037 | 0.00 | — | — | — | — |
| 17 | `qwen3.5:35b` | 18.2 | Fast | 0.028 | 0.00 | — | — | — | — |
| 18 | `nemotron3:33b` | 24.7 | Fast | 0.023 | 0.91 | — | — | — | 22 GB |
| 19 | `qwen3-coder-next:latest` | 8.2 | Comfortable | 0.000 | 0.00 | — | — | — | — |

### Effizienz

| Rang | Modell | TPS | Klasse | Score | Qualität | HumanEval | MMLU | Multi | VRAM |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `llama3.2:1b` | 55.5 | Ultra | 6.786 | 0.00 | 45% | 50% | — | 1 GB |
| 2 | `phi4-mini:latest` | 27.4 | Fast | 3.320 | 0.73 | 82% | 84% | ✓ | 2 GB |
| 3 | `gemma2:2b` | 41.2 | Snappy | 3.219 | 0.91 | 51% | 52% | ✓ | 2 GB |
| 4 | `llama3.2:latest` | 30.7 | Snappy | 2.691 | 0.82 | 55% | 58% | — | 2 GB |
| 5 | `llama3.1:latest` | 13.2 | Comfortable | 1.663 | 0.91 | 89% | 84% | — | 5 GB |
| 6 | `qwen2.5:7b` | 16.4 | Fast | 1.590 | 1.00 | 80% | 79% | ✓ | 5 GB |
| 7 | `gemma4:latest` | 20.4 | Fast | 1.548 | 1.00 | 85% | 76% | ✓ | 5 GB |
| 8 | `qwen3:8b` | 11.6 | Comfortable | 1.472 | 0.91 | 82% | 77% | ✓ | 5 GB |
| 9 | `gemma3:12b` | 8.1 | Comfortable | 0.918 | 0.00 | 75% | 70% | ✓ | 8 GB |
| 10 | `phi4:latest` | 6.6 | Comfortable | 0.865 | 1.00 | 82% | 84% | ✓ | 10 GB |
| 11 | `qwen3:14b` | 5.7 | Comfortable | 0.861 | 1.00 | 87% | 80% | ✓ | 10 GB |
| 12 | `deepseek-r1:14b` | 7.3 | Comfortable | 0.856 | 0.73 | 87% | 79% | ✓ | 10 GB |
| 13 | `gemma4:26b` | 20.1 | Fast | 0.476 | 1.00 | 85% | 76% | ✓ | 17 GB |
| 14 | `nemotron-cascade-2:30b` | 23.6 | Fast | 0.411 | 0.91 | 88% | 82% | — | 21 GB |
| 15 | `qwen3-coder-next:latest` | 8.2 | Comfortable | 0.000 | 0.00 | — | — | — | — |
| 16 | `qwen3-coder:30b` | 29.6 | Fast | 0.000 | 0.00 | — | — | — | — |
| 17 | `qwen3.5:35b` | 18.2 | Fast | 0.000 | 0.00 | — | — | — | — |
| 18 | `richardyoung/olmocr2:7b-q8` | 6.3 | Comfortable | 0.000 | 0.00 | — | — | — | — |
| 19 | `nemotron3:33b` | 24.7 | Fast | 0.000 | 0.91 | — | — | — | 22 GB |

## Top-Empfehlungen

- **Coding:** `llama3.1:latest` — 13.2 TPS, Score=0.889, HumanEval=89%, MMLU=84%, Qualität=0.91
- **Allgemein:** `phi4:latest` — 6.6 TPS, Score=0.846, HumanEval=82%, MMLU=84%, Qualität=1.00
- **Multilingual:** `phi4:latest` — 6.6 TPS, Score=0.859, HumanEval=82%, MMLU=84%, Qualität=1.00
- **Effizienz:** `llama3.2:1b` — 55.5 TPS, Score=6.786, HumanEval=45%, MMLU=50%, Qualität=0.00

## TPS nach Kontextgrösse

Grosse Kontextfenster verlangsamen manche Modelle stark — andere kaum.

| Modell | 2048 ctx | 8192 ctx | 16384 ctx | 32768 ctx | 65536 ctx | Abfall |
|---|---|---|---|---|---|---|
| `llama3.2:1b` | 55.9 | 55.9 | 54.8 | — | — | +1.1 |
| `gemma2:2b` | — | — | — | 41.2 | 41.3 | -0.1 |
| `llama3.2:latest` | 34.2 | 17.3 | 34.1 | 33.7 | 34.1 | +0.2 |
| `qwen3-coder:30b` | 29.6 | 29.6 | 29.6 | — | — | +0.0 |
| `phi4-mini:latest` | — | — | — | 27.4 | 27.4 | -0.1 |
| `nemotron3:33b` | — | — | — | 24.7 | 24.7 | -0.0 |
| `nemotron-cascade-2:30b` | 21.3 | 23.6 | 22.8 | 25.2 | 25.2 | -3.9 |
| `gemma4:latest` | 21.9 | 15.7 | 19.6 | 22.5 | 22.4 | -0.5 |
| `gemma4:26b` | 11.9 | 21.9 | 22.5 | 22.2 | 22.2 | -10.3 |
| `qwen3.5:35b` | 17.9 | 18.3 | 18.3 | — | — | -0.4 |
| `qwen2.5:7b` | — | — | — | 16.4 | 16.4 | -0.0 |
| `llama3.1:latest` | 13.6 | 16.1 | 7.6 | 14.9 | 14.0 | -0.4 |
| `qwen3:8b` | 10.0 | 10.4 | 10.4 | 14.8 | 12.5 | -2.6 |
| `qwen3-coder-next:latest` | 7.8 | 8.4 | 8.4 | — | — | -0.6 |
| `gemma3:12b` | 9.7 | 6.3 | 8.2 | — | — | +1.6 |
| `deepseek-r1:14b` | 8.4 | 8.0 | 4.0 | 8.3 | 7.6 | +0.9 |
| `phi4:latest` | 7.0 | 5.6 | 7.3 | — | — | -0.3 |
| `richardyoung/olmocr2:7b-q8` | 6.2 | 6.3 | 6.4 | — | — | -0.2 |
| `qwen3:14b` | 5.6 | 6.1 | 5.5 | — | — | +0.0 |
| `mistral-small3.2:24b` | 3.6 | 4.4 | 3.5 | 5.3 | 4.4 | -0.8 |
| `gemma3:27b` | 3.0 | 3.2 | 2.9 | — | — | +0.1 |
| `qwen3:32b` | 3.0 | — | 3.0 | — | — | +0.0 |
| `qwen2.5-coder:32b` | 3.2 | 1.8 | 3.2 | — | — | -0.0 |

## Qualitätstests

| Modell | Reasoning | Deutsch | Coding | Gesamt |
|---|---|---|---|---|
| `deepseek-r1:14b` | 4/5 | 2/3 | 2/3 | 8/11 |
| `gemma2:2b` | 5/5 | 3/3 | 2/3 | 10/11 |
| `gemma3:12b` | 0/5 | 0/3 | 0/3 | 0/11 |
| `gemma3:27b` | 5/5 | 3/3 | 3/3 | 11/11 |
| `gemma4:26b` | 5/5 | 3/3 | 3/3 | 11/11 |
| `gemma4:latest` | 5/5 | 3/3 | 3/3 | 11/11 |
| `llama3.1:latest` | 4/5 | 3/3 | 3/3 | 10/11 |
| `llama3.2:1b` | 0/5 | 0/3 | 0/3 | 0/11 |
| `llama3.2:latest` | 4/5 | 3/3 | 2/3 | 9/11 |
| `mistral-small3.2:24b` | 5/5 | 3/3 | 3/3 | 11/11 |
| `nemotron-cascade-2:30b` | 5/5 | 3/3 | 2/3 | 10/11 |
| `nemotron3:33b` | 5/5 | 3/3 | 2/3 | 10/11 |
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
| `deepseek-r1:14b` | 7.2 | nemotron-cascade-2:30b (TPS=23.62) |
| `gemma3:27b` | 3.0 | deepseek-r1:14b (TPS=7.25) |
| `gemma4:latest` | 20.4 | nemotron-cascade-2:30b (TPS=23.62) |
| `mistral-small3.2:24b` | 4.2 | deepseek-r1:14b (TPS=7.25) |
| `qwen3:14b` | 5.7 | nemotron-cascade-2:30b (TPS=23.62) |
| `qwen3:8b` | 11.6 | gemma4:latest (TPS=20.43) |
| `phi4:latest` | 6.6 | deepseek-r1:14b (TPS=7.25) |
| `gemma3:12b` | 8.1 | gemma4:latest (TPS=20.43) |
| `gemma4:26b` | 20.1 | gemma4:latest (TPS=20.43) |
| `qwen2.5-coder:32b` | 2.7 | qwen3:32b (TPS=2.99) |
| `qwen3-coder-next:latest` | 8.2 | gemma4:latest (TPS=20.43) |
| `qwen3-coder:30b` | 29.6 | llama3.2:1b (TPS=55.51) |
| `qwen3.5:35b` | 18.1 | gemma4:latest (TPS=20.43) |
| `richardyoung/olmocr2:7b-q8` | 6.3 | deepseek-r1:14b (TPS=7.25) |
| `nemotron3:33b` | 24.7 | llama3.2:1b (TPS=55.51) |
| `qwen2.5:7b` | 16.4 | gemma4:latest (TPS=20.43) |
| `qwen3:32b` | 3.0 | — (unter Mindest-TPS 5) |

```bash
ollama rm deepseek-r1:14b
ollama rm gemma3:27b
ollama rm gemma4:latest
ollama rm mistral-small3.2:24b
ollama rm qwen3:14b
ollama rm qwen3:8b
ollama rm phi4:latest
ollama rm gemma3:12b
ollama rm gemma4:26b
ollama rm qwen2.5-coder:32b
ollama rm qwen3-coder-next:latest
ollama rm qwen3-coder:30b
ollama rm qwen3.5:35b
ollama rm richardyoung/olmocr2:7b-q8
ollama rm nemotron3:33b
ollama rm qwen2.5:7b
ollama rm qwen3:32b
```

## Download-Empfehlungen

| Modell | Erw. Klasse | Kategorien | Begründung |
|---|---|---|---|
| `llama3.3:70b` | Comfortable oder Slow | Allgemein, Coding | Stärkste Llama-Generation — nur sinnvoll wenn VRAM reicht |

```bash
uv run evaluator.py download
```

## Vollständige Modellliste

| Modell | Status | TPS | Klasse | Params | Quant | VRAM | Qualität | Notes |
|---|---|---|---|---|---|---|---|---|
| `llama3.2:1b` | quality_tested | 55.5 | Ultra | 1B | — | 1 GB | 0.00 | Dense 1B, Meta |
| `gemma2:2b` | quality_tested | 41.2 | Snappy | 3B | Q4_0 | 2 GB | 0.91 | Dense, Google |
| `llama3.2:latest` | quality_tested | 30.7 | Snappy | 3B | Q4_K_M | 2 GB | 0.82 | Dense 3B, Meta |
| `qwen3-coder:30b` | quality_tested | 29.6 | Fast | — | — | — | 0.00 | — |
| `phi4-mini:latest` | quality_tested | 27.4 | Fast | 4B | Q4_K_M | 2 GB | 0.73 | Dense, Microsoft |
| `nemotron3:33b` | quality_tested | 24.7 | Fast | 33B | Q4_K_M | 22 GB | 0.91 | — |
| `nemotron-cascade-2:30b` | quality_tested | 23.6 | Fast | 32B | Q4_K_M | 21 GB | 0.91 | MoE 3B aktiv, NVIDIA Hybrid-Mamba |
| `gemma4:latest` | quality_tested | 20.4 | Fast | 8B | Q4_K_M | 5 GB | 1.00 | MoE 4B aktiv, Google |
| `gemma4:26b` | quality_tested | 20.1 | Fast | 26B | Q4_K_M | 17 GB | 1.00 | MoE 4B aktiv, Google |
| `qwen3.5:35b` | quality_tested | 18.2 | Fast | — | — | — | 0.00 | — |
| `qwen2.5:7b` | quality_tested | 16.4 | Fast | 8B | Q4_K_M | 5 GB | 1.00 | Dense, Alibaba |
| `llama3.1:latest` | quality_tested | 13.2 | Comfortable | 8B | Q4_K_M | 5 GB | 0.91 | Dense, Meta |
| `qwen3:8b` | quality_tested | 11.6 | Comfortable | 8B | Q4_K_M | 5 GB | 0.91 | Dense, Alibaba |
| `qwen3-coder-next:latest` | quality_tested | 8.2 | Comfortable | — | — | — | 0.00 | — |
| `gemma3:12b` | quality_tested | 8.1 | Comfortable | 12B | — | 8 GB | 0.00 | Dense, Google |
| `deepseek-r1:14b` | quality_tested | 7.3 | Comfortable | 15B | Q4_K_M | 10 GB | 0.73 | MoE Reasoning, DeepSeek |
| `phi4:latest` | quality_tested | 6.6 | Comfortable | 15B | Q4_K_M | 10 GB | 1.00 | Dense, Microsoft |
| `richardyoung/olmocr2:7b-q8` | quality_tested | 6.3 | Comfortable | — | — | — | 0.00 | — |
| `qwen3:14b` | quality_tested | 5.7 | Comfortable | 15B | Q4_K_M | 10 GB | 1.00 | Dense, Alibaba |
| `mistral-small3.2:24b` | quality_tested | 4.2 | Slow | 24B | Q4_K_M | 16 GB | 1.00 | Dense, Mistral AI |
| `gemma3:27b` | quality_tested | 3.0 | Slow | 27B | Q4_K_M | 18 GB | 1.00 | Dense, Google |
| `qwen3:32b` | quality_tested | 3.0 | Slow | 33B | F16 | 75 GB | 0.91 | Dense, Alibaba |
| `qwen2.5-coder:32b` | quality_tested | 2.7 | Slow | 32B | — | 21 GB | 0.00 | Dense Coder, Alibaba |
