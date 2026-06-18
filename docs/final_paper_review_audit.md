# Final Paper Review Audit

本文件记录对 `report/main.tex` / `report/main.pdf` 的最终模拟审稿与交付审计。结论以 2026-06-17 当前工作区为准。

## 结论

当前报告已达到结题提交状态。它已经从项目汇报稿重构为正式论文式结构：摘要、引言、相关工作、问题定义、Benchmark/Metric/Taxonomy、ConstraintWeave 方法、四类实验、案例分析、根因分析、训练范式展望、结论和参考文献。正文没有项目交付式限制章节，也没有把尚未形成完整真实运行证据或只做连通性检查的实验写成性能结论。

## 审稿式核查

| 核查项 | 结论 | 证据 |
|---|---|---|
| 论文结构 | 通过 | `report/main.tex` 已包含正式论文主体与 `thebibliography` |
| 四类实验 | 通过 | 对比、消融、探针、拓展分别在第 7 节展开；ReviewRepair 明确为 12-case 探索性候选池 |
| 真实结果边界 | 通过 | 36-case 主结果来自 `runs/main_full36_20260614/`；Qwen 3/12 与连通性检查未写入正式性能表 |
| Benchmark/Taxonomy/Metric 可视化 | 通过 | `benchmark_metric_taxonomy_overview.*`、`four_experiment_overview.*`、`probe_study_composite.*` |
| 根因机制 | 通过 | 正文定义 `Constraint-to-Program Projection Gap`，并从自回归解码、分布式绑定、训练目标错配三层解释 |
| 未来训练视角 | 通过 | 正文纳入 Pointer-CAD 类比、node/edge/region pointer、Point-Line-Face TikZ 与 NeRF/神经场启发 |
| 图像生成口径 | 通过 | 已保留本地图；后续默认不再从 Codex 调用 `gpt-image-2`，提示词见 `docs/report_concept_image_prompts.md` |
| 参考文献 | 通过 | 覆盖 TikZ 生成、agent harness、evaluation harness、constraint following、Pointer-CAD、NeRF、SSIM、LLM judge |
| 密钥风险 | 通过 | 运行时 key 只在 shell 使用；报告、manifest 与文档不含明文 key |

## 验证记录

```bash
~/.codex/venvs/codex311/bin/python -m py_compile harness/*.py scripts/*.py
cd report && latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex
~/.codex/venvs/codex311/bin/python scripts/audit_final_deliverables.py --require-complete
~/.codex/venvs/codex311/bin/python scripts/run_final_gate.py --python ~/.codex/venvs/codex311/bin/python --require-complete
~/.codex/venvs/codex311/bin/python scripts/build_submission_manifest.py --require-complete
```

最近结果：

- Python 语法检查通过。
- LaTeX 编译通过，`report/main.pdf` 为 19 页 A4。
- Final deliverable audit：`106/106` passed。
- Final gate：`5/5` passed。
- Submission manifest：`181/181` existing。
- PDF 文本风险扫描为 0 命中，覆盖项目交付式限制章节、临时图文说明、待办标记、明文 key pattern 和工程遍历运行词等类别。
- LaTeX log 无 overfull boxes、undefined references 或 citation errors；仅剩本机 CJK 字体形状替代 warning。

## 残余风险

- 当前 90-task benchmark 完整定义已经完成，但正式性能主结论仍以 36 个 Image-to-TikZ base cases 为主；Text-to-TikZ 与 Revision 全任务真实大规模补跑属于后续扩展。
- OpenAI/Anthropic 主模型不可用时使用同族替代模型；Qwen 未形成完整正式表。报告已把这些写成通道覆盖表现，而非裸模型能力排名。
- 论文主图与根因图当前可用；若后续追求更高视觉质量，按 `docs/report_concept_image_prompts.md` 外部重生成后覆盖同名文件并重编译即可。
