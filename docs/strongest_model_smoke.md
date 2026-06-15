# Strongest-model Runtime Smoke

This table records real one-case runtime attempts for the strongest-model matrix. It is a smoke test, not a full performance comparison.

| Family | Target | Used | Status | N | Compile | Render | CSR | RPR | SSIM | Note |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| OpenAI | `gpt-5.5-pro` | `gpt-5.5` | fallback_complete | 1 | 1.000 | 1.000 | 1.000 | 1.000 | 0.756 | Primary gpt-5.5-pro returned proxy model_not_found; fallback gpt-5.5 completed one real case. |
| Anthropic | `claude-fable-5` | `claude-opus-4-8` | fallback_complete | 1 | 1.000 | 1.000 | 1.000 | 1.000 | 0.865 | Primary claude-fable-5 returned no available distributor; fallback claude-opus-4-8 completed one real case. |
| DeepSeek | `deepseek-v4-pro` | `deepseek-v4-pro` | complete | 1 | 1.000 | 1.000 | 1.000 | 1.000 | 0.833 | Official DeepSeek API completed one real case. |
| Gemini | `gemini-3.1-pro-preview` | `gemini-3.1-pro-preview` | complete | 1 | 1.000 | 1.000 | 0.000 | 0.000 | 0.832 | Polo proxy completed one real case; gemini-3-pro-preview fallback was unavailable. |
| Qwen | `qwen3.7-max` | `--` | unavailable | 0 | -- | -- | -- | -- | -- | Polo proxy returned model_not_found for qwen3.7-max and qwen3.7-plus; no DashScope key was available in this shell. |
