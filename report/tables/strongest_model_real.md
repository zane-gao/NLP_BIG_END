# Strongest-model Real-run Comparison

This table reports the audited model-family coverage completed for the report. Same-family substitutes are measured runs, but not direct primary-model measurements.

| Family | Target | Used | Status | N | Compile | Render | CSR | RPR | SSIM | Note |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| OpenAI | `gpt-5.5-pro` | `gpt-5.5` | substitute_10 | 10 | 1.000 | 1.000 | 0.960 | 1.000 | 0.760 | Same-family substitute gpt-5.5 completed 10/12 and is reported only as measured coverage, not as a primary-model score. |
| Anthropic | `claude-fable-5` | `claude-opus-4-8` | substitute_12 | 12 | 1.000 | 1.000 | 0.917 | 0.917 | 0.762 | Same-family substitute claude-opus-4-8 completed 12/12 and is reported only as measured coverage, not as a primary-model score. |
| DeepSeek | `deepseek-v4-pro` | `deepseek-v4-pro` | complete | 12 | 0.917 | 0.917 | 0.533 | 0.583 | 0.808 | Official DeepSeek API completed 12/12. |
| Gemini | `gemini-3.1-pro-preview` | `gemini-3.1-pro-preview` | complete | 12 | 1.000 | 1.000 | 0.083 | 0.083 | 0.820 | Polo proxy completed 12/12. |
| Qwen | `qwen3.7-max` | `--` | not_reported | 0 | -- | -- | -- | -- | -- | No complete audited run is included for this family in the formal comparison. |
