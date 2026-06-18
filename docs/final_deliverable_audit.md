# Final Deliverable Audit

Overall status: **complete**

| Check | Status | Required | Evidence |
|---|---|---:|---|
| `dataset.base_cases` | pass | true | 36 cases |
| `dataset.tasks` | pass | true | 90 tasks |
| `dataset.subset12` | pass | true | 12 representative cases |
| `dataset.targets` | pass | true | 36 target PNG files |
| `dataset.midterm_redraws` | pass | true | 20 inherited redraw TeX files |
| `experiment.run.main_full36_20260614` | pass | true | expected 216 aggregate rows, got 216 |
| `experiment.run.main_subset12_20260614` | pass | true | expected 60 aggregate rows, got 60 |
| `experiment.run.main_subset12_plan_20260614` | pass | true | expected 12 aggregate rows, got 12 |
| `experiment.run.ablation_subset12_20260614` | pass | true | expected 60 aggregate rows, got 60 |
| `experiment.run.model_compare_deepseek_subset12_20260614` | pass | true | expected 12 aggregate rows, got 12 |
| `experiment.run.model_compare_claude_subset12_20260614` | pass | true | expected 5 aggregate rows, got 5 |
| `experiment.run.smoke_full90_tasks_20260614` | pass | true | expected 90 aggregate rows, got 90 |
| `report.table.main_full36_results.tex` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/tables/main_full36_results.tex |
| `report.table.main_subset12_results.tex` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/tables/main_subset12_results.tex |
| `report.table.ablation_subset12_results.tex` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/tables/ablation_subset12_results.tex |
| `report.table.model_compare_subset12_common.tex` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/tables/model_compare_subset12_common.tex |
| `report.table.model_compare_subset12_full.tex` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/tables/model_compare_subset12_full.tex |
| `report.table.strongest_model_compare.tex` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/tables/strongest_model_compare.tex |
| `report.table.strongest_model_real.tex` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/tables/strongest_model_real.tex |
| `report.table.strongest_model_smoke.tex` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/tables/strongest_model_smoke.tex |
| `report.table.selector_oracle.tex` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/tables/selector_oracle.tex |
| `report.table.probe_summary.tex` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/tables/probe_summary.tex |
| `harness.script.run_benchmark.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/run_benchmark.py |
| `harness.script.aggregate_runs.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/aggregate_runs.py |
| `harness.script.audit_constraints.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/audit_constraints.py |
| `harness.script.build_result_tables.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_result_tables.py |
| `harness.script.build_submission_manifest.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_submission_manifest.py |
| `harness.script.build_model_compare_table.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_model_compare_table.py |
| `harness.script.build_strongest_model_compare_table.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_strongest_model_compare_table.py |
| `harness.script.build_strongest_real_table.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_strongest_real_table.py |
| `harness.script.build_strongest_smoke_table.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_strongest_smoke_table.py |
| `harness.script.build_method_leaderboard.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_method_leaderboard.py |
| `harness.script.build_selector_oracle.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_selector_oracle.py |
| `harness.script.build_human_audit_sample.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_human_audit_sample.py |
| `harness.script.prepare_human_blind_audit.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/prepare_human_blind_audit.py |
| `harness.script.merge_human_blind_audit.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/merge_human_blind_audit.py |
| `harness.script.analyze_human_audit.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/analyze_human_audit.py |
| `harness.script.llm_judge_audit.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/llm_judge_audit.py |
| `harness.script.check_human_audit_progress.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/check_human_audit_progress.py |
| `harness.script.serve_human_audit.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/serve_human_audit.py |
| `harness.script.start_human_audit.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/start_human_audit.py |
| `harness.script.finalize_human_audit.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/finalize_human_audit.py |
| `harness.script.run_final_gate.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/run_final_gate.py |
| `harness.script.run_candidate_pool.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/run_candidate_pool.py |
| `harness.script.run_strongest_model_compare.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/run_strongest_model_compare.py |
| `harness.script.generate_ppt_images_polo.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/generate_ppt_images_polo.py |
| `harness.script.build_probe_analysis.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_probe_analysis.py |
| `harness.script.plot_probe_figures.py` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/scripts/plot_probe_figures.py |
| `skill.pattern_index` | pass | true | 36 patterns |
| `skill.full_catalog` | pass | true | 417 TeXample catalog rows |
| `skill.templates` | pass | true | 12 templates |
| `skill.file.SKILL.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/skills/tikz-constraint-harness/SKILL.md |
| `skill.file.references/workflows.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/skills/tikz-constraint-harness/references/workflows.md |
| `skill.file.references/agent_roles.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/skills/tikz-constraint-harness/references/agent_roles.md |
| `skill.file.references/error_taxonomy_repair.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/skills/tikz-constraint-harness/references/error_taxonomy_repair.md |
| `report.tex` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/main.tex |
| `report.pdf` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/main.pdf (4630094 bytes) |
| `report.figure.dataset_examples.png` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/figures/dataset_examples.png |
| `report.figure.target_redraw_grid.png` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/figures/target_redraw_grid.png |
| `report.figure.t02_failure_comparison.png` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/figures/t02_failure_comparison.png |
| `report.figure.probe_study_composite.png` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/figures/probe_study_composite.png |
| `report.figure.probe_study_composite.svg` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/figures/probe_study_composite.svg |
| `report.figure.probe_study_composite.pdf` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/figures/probe_study_composite.pdf |
| `report.figure.probe_study_composite.tiff` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/figures/probe_study_composite.tiff |
| `report.figure.projection_gap_mechanism.png` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/figures/projection_gap_mechanism.png |
| `report.figure.projection_gap_mechanism.svg` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/figures/projection_gap_mechanism.svg |
| `report.figure.projection_gap_mechanism.pdf` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/figures/projection_gap_mechanism.pdf |
| `report.figure.projection_gap_mechanism.tiff` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/report/figures/projection_gap_mechanism.tiff |
| `ppt.final_pptx` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/slides/BIG_END_final_presentation.pptx with {'slides': 19, 'notes': 19, 'media': 6} |
| `ppt.export` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/slides/big_end_final_ppt_ppt169_20260614/exports/big_end_final_ppt_20260614_225739.pptx with {'slides': 19, 'notes': 19, 'media': 6} |
| `ppt.svg_pages` | pass | true | 19 SVG pages |
| `ppt.notes` | pass | true | 20 note files |
| `human_audit.labels` | pass | true | 80/80 labels complete |
| `human_audit.file.human_audit_sample.csv` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/human_audit/subset12_20260614/human_audit_sample.csv |
| `human_audit.file.human_audit_blind.csv` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/human_audit/subset12_20260614/human_audit_blind.csv |
| `human_audit.file.human_audit_answer_key.csv` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/human_audit/subset12_20260614/human_audit_answer_key.csv |
| `human_audit.file.human_audit_progress.json` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/human_audit/subset12_20260614/human_audit_progress.json |
| `human_audit.file.human_audit_progress.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/human_audit/subset12_20260614/human_audit_progress.md |
| `human_audit.file.human_audit_agreement.json` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/human_audit/subset12_20260614/human_audit_agreement.json |
| `human_audit.file.human_audit_agreement.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/human_audit/subset12_20260614/human_audit_agreement.md |
| `human_audit.file.rubric.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/human_audit/rubric.md |
| `human_audit.file.QUICKSTART.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/human_audit/QUICKSTART.md |
| `human_audit.file.final_gate_report.json` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/final_gate_report.json |
| `human_audit.file.final_gate_report.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/final_gate_report.md |
| `human_audit.file.submission_manifest.json` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/submission_manifest.json |
| `human_audit.file.submission_manifest.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/submission_manifest.md |
| `docs.benchmark_schema.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/benchmark_schema.md |
| `docs.experiment_protocol.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/experiment_protocol.md |
| `docs.api_experiment_runbook.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/api_experiment_runbook.md |
| `docs.api_runtime.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/api_runtime.md |
| `docs.llm_judge_protocol.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/llm_judge_protocol.md |
| `docs.method_leaderboard.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/method_leaderboard.md |
| `docs.selector_oracle.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/selector_oracle.md |
| `docs.selector_oracle.json` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/selector_oracle.json |
| `docs.candidate_pool_plan.json` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/candidate_pool_plan.json |
| `docs.strongest_model_compare_plan.json` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/strongest_model_compare_plan.json |
| `docs.strongest_model_real.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/strongest_model_real.md |
| `docs.strongest_model_smoke.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/strongest_model_smoke.md |
| `docs.requirements_traceability_audit.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/requirements_traceability_audit.md |
| `docs.probe_analysis.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/probe_analysis/probe_analysis.md |
| `docs.probe_analysis.json` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/probe_analysis/probe_analysis.json |
| `docs.literature_review.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/literature_review.md |
| `docs.project_handoff.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/project_handoff.md |
| `docs.completion_audit.md` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/docs/completion_audit.md |
| `docs.strongest_model_matrix.json` | pass | true | /Users/zane/Desktop/NLP/HW/BIG_END/data/metadata/strongest_model_matrix.json |
| `security.secret_scan` | pass | true | 0 secret pattern hits |
