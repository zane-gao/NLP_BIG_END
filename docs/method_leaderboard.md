# Method Leaderboard

Overall status: **complete**

Selection rule: `0.34*CSR + 0.22*RPR + 0.18*Compile + 0.16*Render + 0.10*VisualMean(SSIM,EdgeIoU,ForegroundIoU,ColorHist)`

## Reported Primary Method

- Raw method id: `full_harness`
- Report name: **ConstraintWeave**
- Composite score over currently merged evidence: `0.8344`
- Scope: complete 36-case main comparison plus available representative-subset evidence.

## Exploratory Candidate-pool Winner

- Raw method id: `two_pass_review_harness`
- Proposed method name: **ReviewRepair Harness**
- Composite score: `0.8899`
- Scope: audited 12-case candidate-pool run; requires full 36-case and task family revalidation before replacing the primary method.

Scope note: ConstraintWeave remains the report's primary method because it has the complete 36-case main comparison. Exploratory candidate-pool methods are 12-case audited results and require full-task revalidation before replacing the primary method.

## Ranking

| Rank | Method | Proposed Name | N | Score | Compile | Render | CSR | RPR | SSIM | Note |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `two_pass_review_harness` | ReviewRepair Harness | 12 | 0.8899 | 1.0 | 1.0 | 0.9 | 0.9444 | 0.7651 | self-review + local repair |
| 2 | `template_first_harness` | TemplateAnchor Harness | 12 | 0.8782 | 1.0 | 1.0 | 0.8667 | 0.9444 | 0.7655 | template anchoring + skill retrieval + repair |
| 3 | `schema_first_harness` | SchemaLock Harness | 12 | 0.8423 | 1.0 | 1.0 | 0.8333 | 0.8333 | 0.7668 | intermediate graph schema + skill retrieval + repair |
| 4 | `full_harness` | ConstraintWeave | 48 | 0.8344 | 0.8958 | 1.0 | 0.8292 | 0.8958 | 0.7952 | combined IR + skill + compile feedback + local repair |
| 5 | `strict_compile_harness` | CompileGuard Harness | 12 | 0.8252 | 1.0 | 1.0 | 0.7833 | 0.8333 | 0.7592 | compile-conservative generation + repair |
| 6 | `compile_feedback` | compile_feedback | 48 | 0.8024 | 0.8958 | 1.0 | 0.7667 | 0.8472 | 0.7737 | compile-feedback baseline |
| 7 | `repair_heavy_harness` | RepairCascade Harness | 12 | 0.7903 | 1.0 | 1.0 | 0.7333 | 0.75 | 0.7578 | repair-oriented code structure + repair |
| 8 | `ablate_no_ir` | ablate_no_ir | 12 | 0.7814 | 0.8333 | 1.0 | 0.7833 | 0.7778 | 0.7719 | candidate method |
| 9 | `visual_first_harness` | VisionTrace Harness | 12 | 0.774 | 1.0 | 1.0 | 0.7 | 0.7222 | 0.7662 | visual decomposition + skill retrieval + repair |
| 10 | `plan_then_code` | plan_then_code | 48 | 0.7236 | 0.75 | 1.0 | 0.6875 | 0.7292 | 0.7788 | explicit planning baseline |
| 11 | `ablate_no_render_verification` | ablate_no_render_verification | 12 | 0.6985 | 0.75 | 1.0 | 0.6333 | 0.6944 | 0.7963 | candidate method |
| 12 | `direct` | direct | 48 | 0.6782 | 0.6875 | 1.0 | 0.6167 | 0.6736 | 0.7937 | one-shot baseline |
| 13 | `ir_skill` | ir_skill | 48 | 0.6718 | 0.6875 | 1.0 | 0.5958 | 0.6875 | 0.7885 | IR plus skill retrieval baseline |
| 14 | `ablate_no_skill` | ablate_no_skill | 12 | 0.6698 | 0.6667 | 1.0 | 0.6167 | 0.6667 | 0.8001 | candidate method |
| 15 | `strong_prompt` | strong_prompt | 48 | 0.6522 | 0.6667 | 1.0 | 0.5875 | 0.625 | 0.7927 | prompt-only baseline |
| 16 | `ablate_no_local_repair` | ablate_no_local_repair | 12 | 0.6458 | 0.6667 | 1.0 | 0.6 | 0.5833 | 0.8109 | candidate method |
| 17 | `ablate_no_compile_feedback` | ablate_no_compile_feedback | 12 | 0.5516 | 0.5 | 1.0 | 0.4667 | 0.5 | 0.8317 | candidate method |
