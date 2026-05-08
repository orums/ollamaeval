# Geekom A9 — Modell-Evaluation

**Stand:** 2026-05-02 16:59  
**Getestete Modelle:** 15  
**Kontextgrößen:** 16384 / 2048 / 8192  
**Mindest-TPS:** 5  
**Ausgeschlossen (< 5 TPS):** 1 Modell(e): `qwen2.5-coder:32b`  

## Geschwindigkeitsklassen

| Klasse | TPS-Bereich | Typischer Einsatz |
|---|---|---|
| Comfortable | 5–15 TPS | Lange Texte, Batch-Aufgaben |
| Fast | 15–30 TPS | Interaktiver Chat |
| Snappy | 30–50 TPS | Echtzeit, kurze Abfragen |
| Ultra | > 50 TPS | Kleinmodelle, sehr schnelle Antworten |

## Auswertungsmatrix: Bestes Modell je Kategorie × Geschwindigkeitsklasse

| Kategorie | Comfortable | Fast | Snappy | Ultra |
|---|---|---|---|---|
| Coding | **llama3.1:latest**<br/>11.0 TPS, Score=0.899, HE=89% | **nemotron-cascade-2:30b**<br/>17.3 TPS, Score=0.884, HE=88% | — | **llama3.2:1b**<br/>51.8 TPS, Score=0.504, HE=45% |
| Allgemein | **llama3.1:latest**<br/>11.0 TPS, Score=0.855, MMLU=84% | **nemotron-cascade-2:30b**<br/>17.3 TPS, Score=0.830, MMLU=82% | — | **llama3.2:1b**<br/>51.8 TPS, Score=0.549, MMLU=50% |
| Multilingual | **phi4:latest**<br/>7.9 TPS, Score=0.847, MMLU=84% | **gemma4:latest**<br/>20.0 TPS, Score=0.795, MMLU=76% | — | **llama3.2:1b**<br/>51.8 TPS, Score=0.474, MMLU=50% |
| Effizienz | **llama3.1:latest**<br/>11.0 TPS, Score=1.663, VRAM=5GB | **llama3.2:latest**<br/>27.8 TPS, Score=2.691, VRAM=2GB | — | **llama3.2:1b**<br/>51.8 TPS, Score=3.167, VRAM=2GB |

## Ranglisten je Kategorie

### Coding

| Rang | Modell | Mittl. TPS | Klasse | Score | HumanEval | MMLU | Multilingual | VRAM (est.) |
|---|---|---|---|---|---|---|---|---|
| 1 | `llama3.1:latest` | 11.0 | Comfortable | 0.899 | 89% | 84% | — | 5 GB |
| 2 | `nemotron-cascade-2:30b` | 17.3 | Fast | 0.884 | 88% | 82% | — | 21 GB |
| 3 | `deepseek-r1:14b` | 7.4 | Comfortable | 0.881 | 87% | 79% | ✓ | 10 GB |
| 4 | `gemma4:latest` | 20.0 | Fast | 0.862 | 85% | 76% | ✓ | 5 GB |
| 5 | `gemma4:26b` | 18.8 | Fast | 0.858 | 85% | 76% | ✓ | 17 GB |
| 6 | `phi4:latest` | 7.9 | Comfortable | 0.803 | 82% | 84% | ✓ | 10 GB |
| 7 | `gemma3:12b` | 8.1 | Comfortable | 0.773 | 75% | 70% | ✓ | 8 GB |
| 8 | `mistral-small3.2:24b` | 5.6 | Comfortable | 0.729 | 81% | 81% | ✓ | 16 GB |
| 9 | `llama3.2:latest` | 27.8 | Fast | 0.594 | 55% | 58% | — | 2 GB |
| 10 | `llama3.2:1b` | 51.8 | Ultra | 0.504 | 45% | 50% | — | 2 GB |
| 11 | `richardyoung/olmocr2:7b-q8` | 6.3 | Comfortable | 0.098 | — | — | — | 9 GB |
| 12 | `qwen3-coder:30b` | 29.6 | Fast | 0.097 | — | — | — | 20 GB |
| 13 | `qwen3.5:35b` | 18.2 | Fast | 0.095 | — | — | — | 24 GB |
| 14 | `qwen3-coder-next:latest` | 8.2 | Comfortable | 0.089 | — | — | — | 52 GB |

### Allgemein

| Rang | Modell | Mittl. TPS | Klasse | Score | HumanEval | MMLU | Multilingual | VRAM (est.) |
|---|---|---|---|---|---|---|---|---|
| 1 | `llama3.1:latest` | 11.0 | Comfortable | 0.855 | 89% | 84% | — | 5 GB |
| 2 | `nemotron-cascade-2:30b` | 17.3 | Fast | 0.830 | 88% | 82% | — | 21 GB |
| 3 | `phi4:latest` | 7.9 | Comfortable | 0.822 | 82% | 84% | ✓ | 10 GB |
| 4 | `deepseek-r1:14b` | 7.4 | Comfortable | 0.809 | 87% | 79% | ✓ | 10 GB |
| 5 | `gemma4:latest` | 20.0 | Fast | 0.781 | 85% | 76% | ✓ | 5 GB |
| 6 | `gemma4:26b` | 18.8 | Fast | 0.777 | 85% | 76% | ✓ | 17 GB |
| 7 | `mistral-small3.2:24b` | 5.6 | Comfortable | 0.729 | 81% | 81% | ✓ | 16 GB |
| 8 | `gemma3:12b` | 8.1 | Comfortable | 0.728 | 75% | 70% | ✓ | 8 GB |
| 9 | `llama3.2:latest` | 27.8 | Fast | 0.621 | 55% | 58% | — | 2 GB |
| 10 | `llama3.2:1b` | 51.8 | Ultra | 0.549 | 45% | 50% | — | 2 GB |
| 11 | `richardyoung/olmocr2:7b-q8` | 6.3 | Comfortable | 0.098 | — | — | — | 9 GB |
| 12 | `qwen3-coder:30b` | 29.6 | Fast | 0.097 | — | — | — | 20 GB |
| 13 | `qwen3.5:35b` | 18.2 | Fast | 0.095 | — | — | — | 24 GB |
| 14 | `qwen3-coder-next:latest` | 8.2 | Comfortable | 0.089 | — | — | — | 52 GB |

### Multilingual

| Rang | Modell | Mittl. TPS | Klasse | Score | HumanEval | MMLU | Multilingual | VRAM (est.) |
|---|---|---|---|---|---|---|---|---|
| 1 | `phi4:latest` | 7.9 | Comfortable | 0.847 | 82% | 84% | ✓ | 10 GB |
| 2 | `deepseek-r1:14b` | 7.4 | Comfortable | 0.821 | 87% | 79% | ✓ | 10 GB |
| 3 | `gemma4:latest` | 20.0 | Fast | 0.795 | 85% | 76% | ✓ | 5 GB |
| 4 | `gemma4:26b` | 18.8 | Fast | 0.793 | 85% | 76% | ✓ | 17 GB |
| 5 | `mistral-small3.2:24b` | 5.6 | Comfortable | 0.788 | 81% | 81% | ✓ | 16 GB |
| 6 | `llama3.1:latest` | 11.0 | Comfortable | 0.763 | 89% | 84% | — | 5 GB |
| 7 | `gemma3:12b` | 8.1 | Comfortable | 0.744 | 75% | 70% | ✓ | 8 GB |
| 8 | `nemotron-cascade-2:30b` | 17.3 | Fast | 0.743 | 88% | 82% | — | 21 GB |
| 9 | `llama3.2:latest` | 27.8 | Fast | 0.543 | 55% | 58% | — | 2 GB |
| 10 | `llama3.2:1b` | 51.8 | Ultra | 0.474 | 45% | 50% | — | 2 GB |
| 11 | `richardyoung/olmocr2:7b-q8` | 6.3 | Comfortable | 0.049 | — | — | — | 9 GB |
| 12 | `qwen3-coder:30b` | 29.6 | Fast | 0.049 | — | — | — | 20 GB |
| 13 | `qwen3.5:35b` | 18.2 | Fast | 0.048 | — | — | — | 24 GB |
| 14 | `qwen3-coder-next:latest` | 8.2 | Comfortable | 0.045 | — | — | — | 52 GB |

### Effizienz

| Rang | Modell | Mittl. TPS | Klasse | Score | HumanEval | MMLU | Multilingual | VRAM (est.) |
|---|---|---|---|---|---|---|---|---|
| 1 | `llama3.2:1b` | 51.8 | Ultra | 3.167 | 45% | 50% | — | 2 GB |
| 2 | `llama3.2:latest` | 27.8 | Fast | 2.691 | 55% | 58% | — | 2 GB |
| 3 | `llama3.1:latest` | 11.0 | Comfortable | 1.663 | 89% | 84% | — | 5 GB |
| 4 | `gemma4:latest` | 20.0 | Fast | 1.548 | 85% | 76% | ✓ | 5 GB |
| 5 | `gemma3:12b` | 8.1 | Comfortable | 0.906 | 75% | 70% | ✓ | 8 GB |
| 6 | `phi4:latest` | 7.9 | Comfortable | 0.865 | 82% | 84% | ✓ | 10 GB |
| 7 | `deepseek-r1:14b` | 7.4 | Comfortable | 0.856 | 87% | 79% | ✓ | 10 GB |
| 8 | `mistral-small3.2:24b` | 5.6 | Comfortable | 0.516 | 81% | 81% | ✓ | 16 GB |
| 9 | `gemma4:26b` | 18.8 | Fast | 0.476 | 85% | 76% | ✓ | 17 GB |
| 10 | `nemotron-cascade-2:30b` | 17.3 | Fast | 0.411 | 88% | 82% | — | 21 GB |
| 11 | `qwen3-coder-next:latest` | 8.2 | Comfortable | 0.000 | — | — | — | 52 GB |
| 12 | `qwen3-coder:30b` | 29.6 | Fast | 0.000 | — | — | — | 20 GB |
| 13 | `qwen3.5:35b` | 18.2 | Fast | 0.000 | — | — | — | 24 GB |
| 14 | `richardyoung/olmocr2:7b-q8` | 6.3 | Comfortable | 0.000 | — | — | — | 9 GB |

## Top-Empfehlungen

- **Coding:** `llama3.1:latest` — 11.0 TPS, Score=0.899, HumanEval=89% MMLU=84%
- **Allgemein:** `llama3.1:latest` — 11.0 TPS, Score=0.855, HumanEval=89% MMLU=84%
- **Multilingual:** `phi4:latest` — 7.9 TPS, Score=0.847, HumanEval=82% MMLU=84%
- **Effizienz:** `llama3.2:1b` — 51.8 TPS, Score=3.167, HumanEval=45% MMLU=50%

## Löschvorschläge (dominierte / zu langsame Modelle)

| Modell | Mittl. TPS | Qual. | Dominiert durch |
|---|---|---|---|
| `gemma3:12b` | 8.06 | 72.5 | gemma4:26b (TPS=18.76, Qual=80.5) |
| `gemma4:26b` | 18.76 | 80.5 | gemma4:latest (TPS=20.02, Qual=80.5) |
| `qwen2.5-coder:32b` | 2.72 | 86.5 | llama3.1:latest (TPS=11.04, Qual=86.5) |
| `qwen3-coder-next:latest` | 8.18 | 0.0 | gemma4:26b (TPS=18.76, Qual=80.5) |
| `qwen3-coder:30b` | 29.61 | 0.0 | llama3.2:1b (TPS=51.8, Qual=47.5) |
| `qwen3.5:35b` | 18.15 | 0.0 | gemma4:26b (TPS=18.76, Qual=80.5) |
| `richardyoung/olmocr2:7b-q8` | 6.28 | 0.0 | gemma3:12b (TPS=8.06, Qual=72.5) |
| `phi4:latest` | 7.85 | 83.0 | llama3.1:latest (TPS=11.04, Qual=86.5) |
| `mistral-small3.2:24b` | 5.57 | 81.0 | llama3.1:latest (TPS=11.04, Qual=86.5) |
| `deepseek-r1:14b` | 7.37 | 83.0 | llama3.1:latest (TPS=11.04, Qual=86.5) |

```bash
# Auf dem Geekom A9 ausführen:
ollama rm gemma3:12b
ollama rm gemma4:26b
ollama rm qwen2.5-coder:32b
ollama rm qwen3-coder-next:latest
ollama rm qwen3-coder:30b
ollama rm qwen3.5:35b
ollama rm richardyoung/olmocr2:7b-q8
ollama rm phi4:latest
ollama rm mistral-small3.2:24b
ollama rm deepseek-r1:14b
```

## Download-Empfehlungen (neue Modelle)

### Optional

| Modell | Erw. Klasse | Kategorien | Begründung |
|---|---|---|---|
| `llama3.3:70b` | Comfortable (5–15 TPS) oder Slow | Allgemein, Coding | Stärkste Llama-Generation — nur sinnvoll wenn VRAM reicht |

```bash
# Automatisch ausführen mit:
uv run download_models.py
```

## Vollständige Modellliste

| Modell | Mittl. TPS | Klasse | Params | Quant | VRAM (est.) | Notes |
|---|---|---|---|---|---|---|
| `llama3.2:1b` | 51.8 | Ultra | 1B | Q8_0 | 2 GB | Dense 1B, Meta |
| `qwen3-coder:30b` | 29.6 | Fast | 30B | Q4_K_M | 20 GB | — |
| `llama3.2:latest` | 27.8 | Fast | 3B | Q4_K_M | 2 GB | Dense 3B, Meta |
| `gemma4:latest` | 20.0 | Fast | 8B | Q4_K_M | 5 GB | MoE 4B aktiv, Google |
| `gemma4:26b` | 18.8 | Fast | 26B | Q4_K_M | 17 GB | MoE 4B aktiv, Google |
| `qwen3.5:35b` | 18.2 | Fast | 36B | Q4_K_M | 24 GB | — |
| `nemotron-cascade-2:30b` | 17.3 | Fast | 32B | Q4_K_M | 21 GB | MoE 3B aktiv, NVIDIA Hybrid-Mamba |
| `llama3.1:latest` | 11.0 | Comfortable | 8B | Q4_K_M | 5 GB | Dense, Meta |
| `qwen3-coder-next:latest` | 8.2 | Comfortable | 80B | Q4_K_M | 52 GB | — |
| `gemma3:12b` | 8.1 | Comfortable | 12B | Q4_K_M | 8 GB | Dense, Google |
| `phi4:latest` | 7.9 | Comfortable | 15B | Q4_K_M | 10 GB | Dense, Microsoft |
| `deepseek-r1:14b` | 7.4 | Comfortable | 15B | Q4_K_M | 10 GB | MoE Reasoning, DeepSeek |
| `richardyoung/olmocr2:7b-q8` | 6.3 | Comfortable | 8B | Q8_0 | 9 GB | — |
| `mistral-small3.2:24b` | 5.6 | Comfortable | 24B | Q4_K_M | 16 GB | Dense, Mistral AI |
| `qwen2.5-coder:32b` | 2.7 | Slow | 33B | Q4_K_M | 22 GB | Dense Coder, Alibaba |
