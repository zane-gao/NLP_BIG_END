# PPT Master 八项确认

正式生成 PPTX 前，`ppt-master` 要求先确认以下 8 项。除非你明确修改，后续 PPTX 将按本文件执行。

1. **Canvas format**：16:9 宽屏 PPT。
2. **Page count range**：14 页正文 + 4 页 backup，面向 10-12 分钟结题答辩。
3. **Target audience**：NLP/AI 课程结题评审老师与同学，默认了解 LLM、benchmark、prompt、agent/harness 基本概念，但不假设熟悉 TikZ。
4. **Style objective**：`B) General Consulting + academic defense / engineering system`。整体克制、清楚、有证据链，突出“问题定义 -> benchmark -> harness -> 实验 -> 根因”的闭环；不做营销型大标题堆砌。
5. **Color scheme**：白底、深墨色文字，使用蓝绿色表达 Harness/改进，橙红色表达约束腐化/错误；避免大面积暗色、紫色渐变和装饰性发光背景。
6. **Icon usage approach**：使用内置 `tabler-outline` 线性图标，stroke width = 2，仅辅助模块识别；重点使用真实 target/redraw/result 图、流程图和结果图表。
7. **Typography/formula policy**：中文优先；推荐标题 `SimHei, Microsoft YaHei, Arial, sans-serif`，正文 `Microsoft YaHei, Arial, sans-serif`，代码 `Consolas, Courier New, monospace`；正文基准 20px，CSR/RPR 等简单公式保留文本，复杂公式再渲染为图片，公式策略 `mixed`。
8. **Image usage approach**：优先使用本项目 benchmark 目标图、baseline 图、Harness 输出图和实验图表；必要时可用网页截图或生成图做封面/概念图，但必须服务于答辩叙事。

💡 推荐连续模式生成：当前规模中等，确认后可在同一轮完成设计 spec、SVG、讲稿和 PPTX；若上下文太长，可在 Step 5 后切到 split mode。

## 页面清单

1. 标题页：题目、作者、课程、日期。
2. 开题到结题：Memory Rot -> Constraint Corruption。
3. 失败例：能编译但图形约束错。
4. RQ：错误现象、简单策略、Harness 是否有效。
5. Dataset：36 base case / 90 task / TeXample attribution。
6. Taxonomy：7 类错误及对应工程干预。
7. Metrics：CSR、RPR、视觉指标和成本。
8. Harness：parse -> IR -> skill -> compile -> render -> verify -> repair。
9. Methods：Direct / Strong Prompt / Plan then Code / Compile Feedback / IR+Skill / Full Harness。
10. Main Results：主结果表和关键提升。
11. Ablation：`w/o IR`、`w/o Skill`、`w/o Compile Feedback`、`w/o Render Verification`、`w/o Local Repair`。
12. Probes：compile-pass、prompt-only、compile-only 边界。
13. Root Cause：Constraint-to-Program Projection Gap。
14. Contribution Summary：benchmark、taxonomy、metric、harness、skill、probe。
15. Backup：schema。
16. Backup：prompt/API runtime。
17. Backup：失败案例。
18. Backup：局限与后续工作。
