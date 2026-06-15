# Result Summary

## Main subset

Run ids: `main_full36_20260614`.

| Method | N | Compile | Render | CSR | RPR | SSIM | Repair Iters |
|---|---:|---:|---:|---:|---:|---:|---:|
| Direct | 36 | 0.694 | 0.694 | 0.611 | 0.676 | 0.788 | 0.000 |
| Strong Prompt | 36 | 0.694 | 0.694 | 0.622 | 0.667 | 0.787 | 0.000 |
| Plan-then-Code | 36 | 0.694 | 0.694 | 0.644 | 0.667 | 0.787 | 0.000 |
| Compile Feedback | 36 | 0.889 | 0.889 | 0.778 | 0.861 | 0.766 | 0.500 |
| IR + Skill | 36 | 0.639 | 0.639 | 0.561 | 0.639 | 0.795 | 0.000 |
| ConstraintWeave | 36 | 0.917 | 0.917 | 0.844 | 0.917 | 0.788 | 0.444 |

## Ablation subset

Run ids: `ablation_subset12_20260614`.

| Method | N | Compile | Render | CSR | RPR | SSIM |
|---|---:|---:|---:|---:|---:|---:|
| ConstraintWeave | 36 | 0.917 | 0.917 | 0.844 | 0.917 | 0.788 |
| w/o Constraint IR | 12 | 0.833 | 0.833 | 0.783 | 0.778 | 0.772 |
| w/o Skill Retrieval | 12 | 0.667 | 0.667 | 0.617 | 0.667 | 0.800 |
| w/o Compile Feedback | 12 | 0.500 | 0.500 | 0.467 | 0.500 | 0.832 |
| w/o Render Verification | 12 | 0.750 | 0.750 | 0.633 | 0.694 | 0.796 |
| w/o Local Repair | 12 | 0.667 | 0.667 | 0.600 | 0.583 | 0.811 |

All CSR/RPR values come from `scripts/audit_constraints.py`. Compiled samples are LLM-audited; compile-failed samples are deterministically counted as all target constraints violated.
