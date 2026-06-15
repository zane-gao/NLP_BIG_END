# 结题报告结构

建议题目：面向 TikZ 图形生成与复刻修订的约束腐化评测与 Harness 工程缓解机制研究

## 摘要

一句话主张：TikZ 图形程序生成的核心瓶颈不是单纯语法错误，而是约束到程序表示的投影断裂；模型外 Harness 能通过显式约束、编译渲染反馈和局部修复缓解。

## 1 引言

- 从 CLI Agent 长上下文记忆腐化引出多约束任务状态漂移。
- TikZ 是可执行、可渲染、可自动评测的缩小场景。
- 定义 Constraint Corruption。
- 列 4 个贡献。

## 2 相关工作

- Text/Image-to-TikZ
- 代码生成与编译反馈
- 指令遵循与约束评测
- Agent Harness / Workflow Engineering

## 3 数据集与任务

- 36 个 base case、90 个任务。
- text-to-tikz、image-to-tikz、revision 三类。
- TeXample attribution 与数据 schema。

## 4 Taxonomy 与指标

- 7 类错误：编译、对象、属性、空间、文本、复刻相似度、修订污染。
- 5 层指标：程序、结构、几何、视觉、修订。
- CSR/RPR 作为主指标。

## 5 Harness 系统

- Task Parser
- Constraint IR
- TikZ Skill Retrieval
- Generator
- Compile + Render
- Verifier
- Repair Agent

## 6 实验

- 主结果表：Direct 到 Full Harness。
- 错误分布表。
- 消融表：`full_harness`、`ablate_no_ir`、`ablate_no_skill`、`ablate_no_compile_feedback`、`ablate_no_render_verification`、`ablate_no_local_repair`。
- 探针实验。

## 7 根因分析

提出 Constraint-to-Program Projection Gap，并用 probe 支撑：

- compile pass 不等于 constraint pass
- prompt-only 上限明显
- compile-only 主要修语法
- IR + verifier 能提升 CSR/RPR

## 8 局限与未来工作

- 自动约束解析仍有误差。
- 开放世界复杂图形依然困难。
- 当前未训练模型，只验证模型外 Harness。

## 9 结论

收束到：我们把开题的大问题落到一个可复现子问题，给出 benchmark、taxonomy、metric、harness 和根因解释。
