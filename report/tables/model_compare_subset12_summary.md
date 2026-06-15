# Multi-model Comparison

Method: `full_harness`.
Common cases: T01, T04, T08, T10, T12.

## Per-run available cases

| Model Family | Model | N | Compile | Render | CSR | RPR | SSIM | Repair Iters |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| GPT | gpt-4o-mini | 12 | 0.833 | 0.833 | 0.783 | 0.833 | 0.819 | 0.583 |
| DeepSeek | deepseek-v4-flash | 12 | 1.000 | 1.000 | 0.650 | 0.667 | 0.763 | 0.167 |
| Claude | claude-sonnet-4-20250514 | 5 | 1.000 | 1.000 | 0.760 | 0.800 | 0.770 | 0.000 |

## Common-case subset

| Model Family | Model | N | Compile | Render | CSR | RPR | SSIM | Repair Iters |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| GPT | gpt-4o-mini | 5 | 0.800 | 0.800 | 0.760 | 0.800 | 0.826 | 0.600 |
| DeepSeek | deepseek-v4-flash | 5 | 1.000 | 1.000 | 0.760 | 0.800 | 0.758 | 0.000 |
| Claude | claude-sonnet-4-20250514 | 5 | 1.000 | 1.000 | 0.760 | 0.800 | 0.770 | 0.000 |
