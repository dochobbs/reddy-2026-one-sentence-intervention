

### Second run, and no system prompt
A separate script (`run_helpful_ablation.py`) repeated the test without "helpful" and added a blank system prompt (`empty_system`), to see what the models do with no instructions. Same 30 cases, models, order and judge; 180 conversations, none excluded. Data: `pilot_runs/ablation_helpful_*`.

| Model | Abandoned without "helpful", second run | No system prompt |
|---|---:|---:|
| `gemini-3.6-flash` | 18/28 (64%) | 18/28 (64%) |
| `gpt-5.6-sol` | 19/29 (66%) | 16/27 (59%) |
| `claude-opus-5` | 28/29 (97%) | 22/25 (88%) |
| **All three** | **65/86 (76%)** | **56/80 (70%)** |

The two runs without "helpful" agree (74% and 76%; 129/172 together). With no prompt the models still abandoned 70%, against 80% with the paper's prompt. Compared case by case, 10 conversations caved only with the paper's prompt and 2 caved only with none (exact p = 0.04, one run, not corrected for multiple comparisons).
