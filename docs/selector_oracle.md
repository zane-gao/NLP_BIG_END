# Selector Oracle Upper Bound

Status: **complete**. Scope: `subset12_main_plan_ablation`.

Kind: `oracle_upper_bound`. Proposed non-oracle method name: **ConstraintRouter**.

Leakage warning: This is a post-hoc per-case oracle that uses outcome metrics. It is an analysis upper bound, not a deployable innovation method.

Selection rule: `per-case max of 0.34*CSR + 0.22*RPR + 0.18*Compile + 0.16*Render + 0.10*VisualMean`

## Sources

| Aggregate CSV | Rows |
|---|---:|
| `runs/main_subset12_20260614/aggregate.csv` | 60 |
| `runs/main_subset12_plan_20260614/aggregate.csv` | 12 |
| `runs/ablation_subset12_20260614/aggregate.csv` | 60 |

Reproduce:

```bash
~/.codex/venvs/codex311/bin/python scripts/build_selector_oracle.py runs/main_subset12_20260614/aggregate.csv runs/main_subset12_plan_20260614/aggregate.csv runs/ablation_subset12_20260614/aggregate.csv --scope-name subset12_main_plan_ablation
```

## Summary

| System | N | Score | Compile | Render | CSR | RPR | SSIM |
|---|---:|---:|---:|---:|---:|---:|---:|
| Oracle upper bound | 12 | 0.9386 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.7721 |
| Best single method `plan_then_code` | 12 | 0.8385 | 0.9167 | 1.0000 | 0.8167 | 0.9167 | 0.7606 |

Oracle minus best single score: `0.1001`.

## Selected Method Counts

| Method | Cases |
|---|---:|
| `ablate_no_compile_feedback` | 1 |
| `ablate_no_ir` | 3 |
| `ablate_no_local_repair` | 2 |
| `compile_feedback` | 1 |
| `direct` | 2 |
| `full_harness` | 1 |
| `plan_then_code` | 2 |

## Per-case Selection

| Case | Selected Method | Score | CSR | RPR | Compile | Render |
|---|---|---:|---:|---:|---:|---:|
| T01 | `direct` | 0.9438 | 1.0000 | 1.0000 | True | True |
| T04 | `plan_then_code` | 0.9278 | 1.0000 | 1.0000 | True | True |
| T08 | `full_harness` | 0.9428 | 1.0000 | 1.0000 | True | True |
| T10 | `ablate_no_local_repair` | 0.9450 | 1.0000 | 1.0000 | True | True |
| T12 | `ablate_no_ir` | 0.9399 | 1.0000 | 1.0000 | True | True |
| T15 | `ablate_no_local_repair` | 0.9275 | 1.0000 | 1.0000 | True | True |
| T18 | `plan_then_code` | 0.9341 | 1.0000 | 1.0000 | True | True |
| T21 | `compile_feedback` | 0.9371 | 1.0000 | 1.0000 | True | True |
| T25 | `direct` | 0.9462 | 1.0000 | 1.0000 | True | True |
| T29 | `ablate_no_compile_feedback` | 0.9431 | 1.0000 | 1.0000 | True | True |
| T32 | `ablate_no_ir` | 0.9303 | 1.0000 | 1.0000 | True | True |
| T36 | `ablate_no_ir` | 0.9462 | 1.0000 | 1.0000 | True | True |
