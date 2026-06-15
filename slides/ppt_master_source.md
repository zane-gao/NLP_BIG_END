# BIG_END 结题展示源材料

## 核心题目

面向 TikZ 图形生成与复刻修订的约束腐化评测与 Harness 工程缓解机制研究。

## 一句话主张

从 CLI Agent 长上下文记忆腐化出发，TikZ 图形程序生成是一个可执行、可渲染、可自动评测的缩小场景。模型失败的关键不是单纯语法错误，而是把自然语言、参考图和修订历史投影到 TikZ 程序时发生约束腐化；显式 Constraint IR、TikZ skill、编译渲染反馈和局部修复可以缓解。

## 已完成产物

- 36 个 TeXample base case，其中 20 个继承中期，16 个新增解析。
- 90 个 benchmark task：36 个 Image-to-TikZ、18 个 Text-to-TikZ、36 个 Revision。
- `harness/` 最小工程包：case loader、schema、model client、prompting、skill retriever、render、verifier、dry-run/API runner。
- `skills/tikz-constraint-harness/`：TikZ 约束遵循 skill、36 条 TeXample pattern index、最小模板。
- `report/main.tex` 与 `report/main.pdf`：结题报告骨架已可编译。
- `docs/experiment_protocol.md`、`docs/benchmark_schema.md`、`docs/literature_review.md`、`docs/project_handoff.md`。

## 数据集

| 任务类型 | 数量 | 输入 | 输出 |
| --- | ---: | --- | --- |
| Image-to-TikZ | 36 | 参考图 + 任务说明 | 可编译 TikZ |
| Text-to-TikZ | 18 | 文字约束 | 可编译 TikZ |
| TikZ Revision | 36 | 上一版 TikZ + 修订指令 + 不变量 | 修订后 TikZ |

## Taxonomy

1. 编译/语法错误：LaTeX 编译失败、库缺失、括号不匹配。
2. 对象遗漏/幻觉：少画节点、多画不存在元素。
3. 属性错误：颜色、形状、线型、箭头方向错误。
4. 空间关系错误：上下左右、包含、对齐、距离错误。
5. 文本/标签错误：公式、编号、图例、标签错误。
6. 复刻相似度不足：整体结构和比例失真。
7. 修订污染：改 A 时破坏 B，局部修订导致全局退化。

## 指标体系

- 程序层：Compile Pass、Warning Count、TikZ Library Validity。
- 结构层：Object Recall、Relation Accuracy、Label Accuracy。
- 几何层：Spatial Accuracy、Alignment Score、Overlap Violation。
- 视觉层：SSIM、edge IoU、Chamfer、foreground IoU、color histogram。
- 修订层：Edit Success、RPR、Regression Rate。

主指标：

`CSR = satisfied_constraints / total_constraints`

`RPR = preserved_unchanged_constraints / total_unchanged_constraints`

## Harness 架构

Task Parser -> Constraint IR -> TikZ Skill Retrieval -> Generator -> Compile + Render -> Verifier -> Repair Agent -> Final TikZ + Report。

各组件作用：

- Task Parser：抽取对象、关系、样式、文本、修订目标。
- Constraint IR：把自然语言和参考图目标变成结构化约束。
- TikZ Skill Retrieval：从 TeXample pattern index 检索图形模式、库用法和布局策略。
- Compile + Render：把代码变成可验证证据。
- Verifier：检查编译、对象、文本、布局、视觉相似度。
- Repair Agent：根据失败约束定点修复。

## 实验矩阵

固定同一个 API 模型和温度，只改变模型外策略：

1. Direct
2. Strong Prompt
3. Plan/CoT then Code
4. Compile Feedback
5. IR+Skill
6. Full Harness

消融：

- `ablate_no_ir`：w/o Constraint IR
- `ablate_no_skill`：w/o Skill Retrieval
- `ablate_no_compile_feedback`：w/o Compile Feedback
- `ablate_no_render_verification`：w/o Render Verification
- `ablate_no_local_repair`：w/o Local Repair

探针：

- compile-pass 不等于 constraint-pass。
- prompt-only 有上限。
- compile-only feedback 主要修语法。
- 强 IR + verifier 能缓解投影断裂。

## 根因概念

Constraint-to-Program Projection Gap：约束到程序的投影断裂。模型可能已经在语言层面识别出对象和关系，但无法稳定把这些约束投影成 TikZ 坐标、节点、边、样式和局部修订。

## 建议展示结构

1. 标题页
2. 从 Memory Rot 到 Constraint Corruption
3. 一个失败样例：能编译但图不对
4. 研究问题 RQ1/RQ2/RQ3
5. Benchmark：36 base case / 90 task
6. Taxonomy：7 类错误
7. Metrics：CSR/RPR/视觉指标
8. Harness 架构
9. 方法矩阵
10. 主结果页
11. 消融页
12. 探针页
13. 根因解释页
14. 贡献总结
15. Backup：schema
16. Backup：API/runtime
17. Backup：失败案例
18. Backup：局限

## 视觉素材方向

- 使用真实 target/redraw/result 三联图作为主要视觉证据。
- 可使用生成图作为封面背景，但正文图表应尽量来自 benchmark artifact。
- 重点页面要展示“参考图 -> 直接生成错误 -> harness 修复”的对照。
- 数据页用条形图、矩阵热图、流程图，不做装饰性插图堆砌。
