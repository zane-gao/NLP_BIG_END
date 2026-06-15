# Strongest-model Real-run Comparison

This table reports the strongest-model/fallback runs completed in the current environment. Rows with fallback or unavailable status are not direct primary-model measurements.

| Family | Target | Used | Status | N | Compile | Render | CSR | RPR | SSIM | Note |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| OpenAI | `gpt-5.5-pro` | `gpt-5.5` | fallback_partial | 10 | 1.000 | 1.000 | 0.960 | 1.000 | 0.760 | Primary gpt-5.5-pro was unavailable through the proxy; fallback gpt-5.5 completed 10/12 before repeated remote disconnects. |
| Anthropic | `claude-fable-5` | `claude-opus-4-8` | fallback_complete | 12 | 1.000 | 1.000 | 0.917 | 0.917 | 0.762 | Primary claude-fable-5 unavailable through proxy; fallback claude-opus-4-8 completed 12/12. |
| DeepSeek | `deepseek-v4-pro` | `deepseek-v4-pro` | complete | 12 | 0.917 | 0.917 | 0.533 | 0.583 | 0.808 | Official DeepSeek API completed 12/12. |
| Gemini | `gemini-3.1-pro-preview` | `gemini-3.1-pro-preview` | complete | 12 | 1.000 | 1.000 | 0.083 | 0.083 | 0.820 | Polo proxy completed 12/12. |
| Qwen | `qwen3.7-max` | `--` | unavailable | 0 | -- | -- | -- | -- | -- | Polo proxy returned model_not_found for qwen3.7-max and qwen3.7-plus; no DashScope key was available. |
