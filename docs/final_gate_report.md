# Final Gate Report

Overall status: **complete**

| Gate | Status | Return Code | Command |
|---|---|---:|---|
| `python.compile` | pass | 0 | `/Users/zane/.codex/venvs/codex311/bin/python -m py_compile /Users/zane/Desktop/NLP/HW/BIG_END/harness/__init__.py /Users/zane/Desktop/NLP/HW/BIG_END/harness/case_loader.py /Users/zane/Desktop/NLP/HW/BIG_END/harness/image_metrics.py /Users/zane/Desktop/NLP/HW/BIG_END/harness/model_client.py /Users/zane/Desktop/NLP/HW/BIG_END/harness/prompting.py /Users/zane/Desktop/NLP/HW/BIG_END/harness/render.py /Users/zane/Desktop/NLP/HW/BIG_END/harness/schema.py /Users/zane/Desktop/NLP/HW/BIG_END/harness/skill_retriever.py /Users/zane/Desktop/NLP/HW/BIG_END/harness/verifier.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/aggregate_runs.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/analyze_human_audit.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/audit_constraints.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/audit_final_deliverables.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_benchmark_manifest.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_candidate_pool_table.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_human_audit_sample.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_method_leaderboard.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_model_compare_table.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_probe_analysis.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_representative_subset.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_result_tables.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_selector_oracle.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_strongest_model_compare_table.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_strongest_real_table.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_strongest_smoke_table.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_submission_manifest.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/build_texample_skill_index.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/check_human_audit_progress.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/finalize_human_audit.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/generate_ppt_images_polo.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/generate_report_concept_images_yunwu.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/llm_judge_audit.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/merge_human_blind_audit.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/merge_manual_pptx_edits.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/plot_probe_figures.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/plot_report_figures.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/prepare_human_blind_audit.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/run_benchmark.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/run_candidate_pool.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/run_final_gate.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/run_strongest_model_compare.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/serve_human_audit.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/start_human_audit.py /Users/zane/Desktop/NLP/HW/BIG_END/scripts/update_pptx_notes.py` |
| `human.progress` | pass | 0 | `/Users/zane/.codex/venvs/codex311/bin/python scripts/check_human_audit_progress.py --audit-dir docs/human_audit/subset12_20260614 --require-complete` |
| `human.finalize` | pass | 0 | `/Users/zane/.codex/venvs/codex311/bin/python scripts/finalize_human_audit.py --audit-dir docs/human_audit/subset12_20260614 --require-complete` |
| `deliverables.audit` | pass | 0 | `/Users/zane/.codex/venvs/codex311/bin/python scripts/audit_final_deliverables.py --require-complete` |
| `ui.health` | pass | 0 | `GET http://127.0.0.1:8765` |

## Details

### python.compile

- status: `pass`
- returncode: `0`

### human.progress

- status: `pass`
- returncode: `0`

stdout:

```text
{
  "blind_csv": "docs/human_audit/subset12_20260614/human_audit_blind.csv",
  "output_json": "docs/human_audit/subset12_20260614/human_audit_progress.json",
  "output_md": "docs/human_audit/subset12_20260614/human_audit_progress.md",
  "total": 80,
  "labeled": 80,
  "unlabeled": 0,
  "invalid": 0,
  "labeled_note_rate": 0.0
}
```

### human.finalize

- status: `pass`
- returncode: `0`

stdout:

```text
{
  "status": {
    "total": 80,
    "labeled": 80,
    "unlabeled": 0,
    "invalid": 0,
    "unlabeled_sample_ids": [],
    "invalid_sample_ids": []
  },
  "merged_csv": "docs/human_audit/subset12_20260614/human_audit_labeled.csv",
  "merged_jsonl": "docs/human_audit/subset12_20260614/human_audit_labeled.jsonl",
  "agreement_json": "docs/human_audit/subset12_20260614/human_audit_agreement.json",
  "agreement_md": "docs/human_audit/subset12_20260614/human_audit_agreement.md",
  "overall": {
    "labeled": 80,
    "agreement": 0.3625,
    "cohen_kappa": 0.0,
    "tp": 0,
    "tn": 29,
    "fp": 51,
    "fn": 0
  }
}
```

### deliverables.audit

- status: `pass`
- returncode: `0`

stdout:

```text
{
  "checks": 106,
  "passed": 106,
  "failed": 0,
  "warnings": 0,
  "status": "complete"
}
```

### ui.health

- status: `pass`
- returncode: `0`

stdout:

```text
{"health": "ok", "sample_bytes": 15755, "rubric": true}
```
