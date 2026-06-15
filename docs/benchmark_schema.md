# Benchmark Schema

## Case

```json
{
  "case_id": "T01",
  "slug": "neural-network",
  "title": "Neural network",
  "category": "layered graph",
  "task_type": "image_to_tikz",
  "prompt": "...",
  "source_url": "https://texample.net/neural-network/",
  "target_url": "https://texample.net/files/neural-network.png",
  "target_path": "benchmark/targets/T01_neural-network.png",
  "previous_tikz_path": "benchmark/redraws/T01_neural-network.tex",
  "difficulty_tags": ["layered_graph", "midterm_inherited"],
  "target_constraints": [],
  "unchanged_constraints": [],
  "metadata": {}
}
```

## Constraint

```json
{
  "id": "T01-C1",
  "layer": "object",
  "description": "保留目标图中的主要对象集合",
  "weight": 1.0,
  "required": true,
  "evidence": "layered_graph;midterm_inherited"
}
```

## Result

```json
{
  "case_id": "T01",
  "method": "full_harness",
  "compile_pass": true,
  "render_pass": true,
  "csr": 0.8,
  "rpr": null,
  "image_metrics": {
    "ssim": 0.76,
    "edge_iou": 0.03
  },
  "iterations": [
    {
      "iteration": 0,
      "compile_pass": false,
      "tex_path": "runs/.../candidate_iter_0.tex",
      "latency_sec": 12.3
    },
    {
      "iteration": 1,
      "compile_pass": true,
      "tex_path": "runs/.../candidate_iter_1.tex",
      "latency_sec": 8.4
    }
  ],
  "violated": ["T01-C3"],
  "repair_iters": 2,
  "cost": {
    "prompt_tokens": 0,
    "completion_tokens": 0,
    "latency_sec": 0
  }
}
```

## 指标口径

- `CSR` 默认不加权：满足约束数 / 总约束数。
- `RPR` 只用于修订任务：保持不变量约束数 / 不变量约束总数。
- 加权 CSR 只放附录，不作为主结论。
- 图像指标只作为视觉相似度证据，不能单独替代约束验证。

## Run Artifact

每个 `runs/{run_id}/{method}/{case_id}/` 至少包含：

- `prompt.json`：模型输入与检索到的 pattern。
- `raw_response_iter_{n}.json` / `response_iter_{n}.md`：每轮模型原始响应和可读响应。
- `candidate_iter_{n}.tex`：每轮候选 TikZ。
- `candidate_iter_{n}.compile.log`：每轮编译 stdout。
- `candidate.tex` / `response.md`：最终候选。
- `result.json`：编译、渲染、图像指标、模型配置、修复轮数。

`scripts/aggregate_runs.py <run_id>` 会生成 `runs/{run_id}/aggregate.csv` 和 `aggregate.json`。
