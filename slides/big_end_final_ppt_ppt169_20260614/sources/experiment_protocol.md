# 实验协议

## 1. 研究问题

主问题：LLM 在 TikZ 图形生成、复刻与修订中是否存在系统性约束腐化？模型外 Harness 能否稳定缓解？

- RQ1：错误主要发生在哪些约束层？
- RQ2：strong prompt、CoT、compile feedback 等简单策略是否足够？
- RQ3：Constraint IR、TikZ skill、render verification、local repair 是否带来可归因增益？

## 2. 数据集

当前版本包含 36 个 base case，其中 20 个来自中期项目，16 个从 TeXample list 解析新增。任务清单位于 `data/metadata/benchmark_tasks.jsonl`。

| 任务类型 | 数量 | 输入 | 输出 |
| --- | ---: | --- | --- |
| Image-to-TikZ | 36 | 参考图 + 任务说明 | 可编译 TikZ |
| Text-to-TikZ | 18 | 文字约束 | 可编译 TikZ |
| TikZ Revision | 36 | 上一版 TikZ + 修订指令 + 不变量 | 修订后 TikZ |

## 3. 数据字段

每个样本必须包含：

- `case_id`：稳定 ID，例如 `T01`、`T01-REV1`。
- `task_type`：`image_to_tikz`、`text_to_tikz` 或 `revision`。
- `prompt`：给模型的自然语言任务。
- `target_path`：参考图路径，text-only 任务可为空。
- `previous_tikz_path`：修订任务上一版 TikZ。
- `target_constraints`：对象、关系、几何、样式、文本等目标约束。
- `unchanged_constraints`：修订任务中不应被破坏的约束。
- `metadata.license`：TeXample attribution 和许可证说明。

## 4. 方法矩阵

主实验固定同一个 API 模型和温度，只改变 Harness 策略。

| 方法 | 说明 |
| --- | --- |
| Direct | 直接生成 TikZ |
| Strong Prompt | 显式列出对象、关系、布局、文本要求 |
| Plan/CoT then Code | 先规划约束，再输出代码 |
| Compile Feedback | 最多 2 轮编译报错反馈 |
| IR+Skill | 先生成 Constraint IR，并检索 TikZ skill pattern |
| Full Harness | IR + skill + compile + render + verifier + local repair |

`IR+Skill` 与 `Full Harness` 默认使用 `skills/tikz-constraint-harness/`：先查 36 条 benchmark pattern，再查 417 条 TeXample full catalog，最后从 12 个本地可编译模板中选择最接近的起点。

运行命令示例：

```bash
PYTHONPATH=. python3 scripts/run_benchmark.py \
  --limit 36 \
  --methods direct,strong_prompt,plan_then_code,compile_feedback,ir_skill,full_harness \
  --run-id main_YYYYMMDD \
  --max-repair-iters 2
PYTHONPATH=. python3 scripts/aggregate_runs.py main_YYYYMMDD
```

若模型支持多模态 OpenAI-compatible `image_url`，主实验加 `--include-image-url` 并在报告中记录；若不支持，则不加该参数，按 text/pattern/constraint-only 设置报告。

## 5. 消融实验

消融在 18 个代表样例上运行：

| 方法名 | 报告显示名 | 控制变量 |
| --- | --- | --- |
| `full_harness` | Full Harness | IR + skill + compile/render + repair |
| `ablate_no_ir` | w/o Constraint IR | 保留 skill，禁止显式 IR |
| `ablate_no_skill` | w/o Skill Retrieval | 保留 IR，禁止 TeXample skill/template |
| `ablate_no_compile_feedback` | w/o Compile Feedback | 保留 IR + skill，不给编译错误修复轮次 |
| `ablate_no_render_verification` | w/o Render Verification | 保留 IR + skill + compile feedback，不使用渲染视觉反馈 |
| `ablate_no_local_repair` | w/o Local Repair | 保留 IR + skill，一次性输出，不做局部修复 pass |

命令：

```bash
PYTHONPATH=. python3 scripts/run_benchmark.py \
  --limit 18 \
  --methods full_harness,ablate_no_ir,ablate_no_skill,ablate_no_compile_feedback,ablate_no_render_verification,ablate_no_local_repair \
  --run-id ablation_YYYYMMDD \
  --max-repair-iters 2
PYTHONPATH=. python3 scripts/aggregate_runs.py ablation_YYYYMMDD
```

## 6. 探针实验

- Probe A：只看 compile-pass 样本，比较 CSR/RPR，证明能编译不等于满足约束。
- Probe B：比较 Direct、Strong Prompt、CoT，估计 prompt-only 上限。
- Probe C：比较 Compile Feedback 与 Full Harness，证明编译反馈主要修语法，不能可靠修高层约束。
- Probe D：按 object、relation、geometry、style、text、revision 层统计难度。
- Probe E：比较无 IR、弱 IR、强 IR、强 IR + verifier 的增益。

## 7. 运行记录

每次实验必须写入 `runs/{run_id}/{method}/{case_id}/`：

- `prompt.json`
- `candidate.tex`
- `candidate_iter_{n}.tex`
- `response_iter_{n}.md`
- `compile.log`
- `candidate_iter_{n}.compile.log`
- `candidate_iter_{n}.pdf`
- `candidate_iter_{n}.png`
- `result.json`
- `violations.json`
- `repair_trace.json`

报告中引用的所有数字必须能从 `runs/` 或 `data/metadata/` 追溯。

当前 runner 已自动写入 `prompt.json`、候选迭代、response、compile/render/image metrics 和 `result.json`；`violations.json` 与 `repair_trace.json` 在接入自动/人工约束审计后补齐。聚合表由 `scripts/aggregate_runs.py` 生成。
