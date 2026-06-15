# Method Leaderboard

Overall status: **complete**

Selection rule: `0.34*CSR + 0.22*RPR + 0.18*Compile + 0.16*Render + 0.10*VisualMean(SSIM,EdgeIoU,ForegroundIoU,ColorHist)`

## Selected Innovation Method

- Raw method id: `full_harness`
- Proposed method name: **ConstraintWeave**
- Composite score: `0.8344`
- Rationale: combined IR + skill + compile feedback + local repair

## Ranking

| Rank | Method | Proposed Name | N | Score | Compile | Render | CSR | RPR | SSIM | Note |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | `full_harness` | ConstraintWeave | 48 | 0.8344 | 0.8958 | 1.0 | 0.8292 | 0.8958 | 0.7952 | combined IR + skill + compile feedback + local repair |
| 2 | `compile_feedback` | compile_feedback | 48 | 0.8024 | 0.8958 | 1.0 | 0.7667 | 0.8472 | 0.7737 | compile-feedback baseline |
| 3 | `ablate_no_ir` | ablate_no_ir | 12 | 0.7814 | 0.8333 | 1.0 | 0.7833 | 0.7778 | 0.7719 | candidate method |
| 4 | `plan_then_code` | plan_then_code | 48 | 0.7236 | 0.75 | 1.0 | 0.6875 | 0.7292 | 0.7788 | explicit planning baseline |
| 5 | `ablate_no_render_verification` | ablate_no_render_verification | 12 | 0.6985 | 0.75 | 1.0 | 0.6333 | 0.6944 | 0.7963 | candidate method |
| 6 | `direct` | direct | 48 | 0.6782 | 0.6875 | 1.0 | 0.6167 | 0.6736 | 0.7937 | one-shot baseline |
| 7 | `ir_skill` | ir_skill | 48 | 0.6718 | 0.6875 | 1.0 | 0.5958 | 0.6875 | 0.7885 | IR plus skill retrieval baseline |
| 8 | `ablate_no_skill` | ablate_no_skill | 12 | 0.6698 | 0.6667 | 1.0 | 0.6167 | 0.6667 | 0.8001 | candidate method |
| 9 | `strong_prompt` | strong_prompt | 48 | 0.6522 | 0.6667 | 1.0 | 0.5875 | 0.625 | 0.7927 | prompt-only baseline |
| 10 | `ablate_no_local_repair` | ablate_no_local_repair | 12 | 0.6458 | 0.6667 | 1.0 | 0.6 | 0.5833 | 0.8109 | candidate method |
| 11 | `ablate_no_compile_feedback` | ablate_no_compile_feedback | 12 | 0.5516 | 0.5 | 1.0 | 0.4667 | 0.5 | 0.8317 | candidate method |
