# Human Audit Agreement

## Overall

| Labeled | Agreement | Cohen's kappa | TP | TN | FP | FN |
|---:|---:|---:|---:|---:|---:|---:|
| 80 | 0.3625 | 0.0 | 0 | 29 | 51 | 0 |

## By Method

| Group | Labeled | Agreement | Kappa |
|---|---:|---:|---:|
| ablate_no_compile_feedback | 6 | 0.1667 | 0.0 |
| ablate_no_ir | 8 | 0.375 | 0.0 |
| ablate_no_local_repair | 9 | 0.4444 | 0.0 |
| ablate_no_render_verification | 9 | 0.4444 | 0.0 |
| ablate_no_skill | 7 | 0.2857 | 0.0 |
| compile_feedback | 11 | 0.4545 | 0.0 |
| direct | 6 | 0.1667 | 0.0 |
| full_harness | 7 | 0.2857 | 0.0 |
| ir_skill | 7 | 0.2857 | 0.0 |
| strong_prompt | 10 | 0.5 | 0.0 |

## By Layer

| Group | Labeled | Agreement | Kappa |
|---|---:|---:|---:|
| geometry | 15 | 0.2667 | 0.0 |
| object | 15 | 0.3333 | 0.0 |
| relation | 14 | 0.2857 | 0.0 |
| style | 20 | 0.5 | 0.0 |
| text | 16 | 0.375 | 0.0 |
