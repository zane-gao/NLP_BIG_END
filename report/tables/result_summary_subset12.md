# Result Summary

## Main subset

Run ids: `main_subset12_20260614`, `main_subset12_plan_20260614`.

| Method | N | Compile | Render | CSR | RPR | SSIM | Repair Iters |
|---|---:|---:|---:|---:|---:|---:|---:|
| Direct | 12 | 0.667 | 0.667 | 0.633 | 0.667 | 0.810 | 0.000 |
| Strong Prompt | 12 | 0.583 | 0.583 | 0.483 | 0.500 | 0.812 | 0.000 |
| Plan-then-Code | 12 | 0.917 | 0.917 | 0.817 | 0.917 | 0.761 | 0.000 |
| Compile Feedback | 12 | 0.917 | 0.917 | 0.733 | 0.806 | 0.796 | 0.417 |
| IR + Skill | 12 | 0.833 | 0.833 | 0.700 | 0.833 | 0.773 | 0.000 |
| ConstraintWeave | 12 | 0.833 | 0.833 | 0.783 | 0.833 | 0.819 | 0.583 |

## Ablation subset

Run ids: `ablation_subset12_20260614`.

| Method | N | Compile | Render | CSR | RPR | SSIM |
|---|---:|---:|---:|---:|---:|---:|
| ConstraintWeave | 12 | 0.833 | 0.833 | 0.783 | 0.833 | 0.819 |
| w/o Constraint IR | 12 | 0.833 | 0.833 | 0.783 | 0.778 | 0.772 |
| w/o Skill Retrieval | 12 | 0.667 | 0.667 | 0.617 | 0.667 | 0.800 |
| w/o Compile Feedback | 12 | 0.500 | 0.500 | 0.467 | 0.500 | 0.832 |
| w/o Render Verification | 12 | 0.750 | 0.750 | 0.633 | 0.694 | 0.796 |
| w/o Local Repair | 12 | 0.667 | 0.667 | 0.600 | 0.583 | 0.811 |

All CSR/RPR values come from `scripts/audit_constraints.py`. Compiled samples are LLM-audited; compile-failed samples are deterministically counted as all target constraints violated.
