# Probe Analysis

This document summarizes probe-study evidence used to support the mechanism discussion.

## Key Findings

- Compile success is not equivalent to constraint satisfaction.
- Prompt-only variants have a limited ceiling on complete 36-case evaluation.
- Compile feedback improves program validity but remains below the full constraint-aware harness.
- Layer-wise constraint audit shows object/relation/geometry/style/text failures are measurable after compilation.
- Ablations show skill retrieval, compile feedback, and local repair contribute to the final method.

## Main Probe Summary

| Method | N | Compile | CSR | Compile-pass CSR | Low CSR among compiled |
|---|---:|---:|---:|---:|---:|
| Direct | 36 | 0.694 | 0.611 | 0.880 | 0.120 |
| Strong Prompt | 36 | 0.694 | 0.622 | 0.896 | 0.080 |
| Plan-then-Code | 36 | 0.694 | 0.644 | 0.928 | 0.040 |
| Compile Feedback | 36 | 0.889 | 0.778 | 0.875 | 0.156 |
| IR + Skill | 36 | 0.639 | 0.561 | 0.878 | 0.087 |
| ConstraintWeave | 36 | 0.917 | 0.844 | 0.921 | 0.030 |

## Ablation Probe

| Variant | N | Compile | CSR | RPR | Delta CSR |
|---|---:|---:|---:|---:|---:|
| ConstraintWeave | 12 | 0.833 | 0.783 | 0.833 | 0.000 |
| w/o Constraint IR | 12 | 0.833 | 0.783 | 0.778 | 0.000 |
| w/o Skill Retrieval | 12 | 0.667 | 0.617 | 0.667 | -0.167 |
| w/o Compile Feedback | 12 | 0.500 | 0.467 | 0.500 | -0.317 |
| w/o Render Verification | 12 | 0.750 | 0.633 | 0.694 | -0.150 |
| w/o Local Repair | 12 | 0.667 | 0.600 | 0.583 | -0.183 |
