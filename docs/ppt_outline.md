# 结题 PPT 结构

默认 14 页正文 + 4 页 backup，面向 10-12 分钟答辩。

正式进入 `ppt-master` 生成前，先确认 `docs/ppt_master_confirmations.md` 中的八项设置；确认后再生成 `design_spec.md`、`spec_lock.md`、SVG 页面、讲稿和 PPTX。

## 正文

1. 标题页：TikZ 约束腐化评测与 Harness 缓解
2. 从开题到结题：Memory Rot -> Constraint Corruption
3. 问题示例：能编译，但对象/布局/文本错
4. 研究问题：RQ1/RQ2/RQ3
5. Benchmark：36 base case + 90 task
6. Taxonomy：7 类错误及对应工程干预
7. 指标：程序、结构、几何、视觉、修订；CSR/RPR
8. Harness 架构：parse -> IR -> skill -> compile -> render -> verify -> repair
9. 实验矩阵：6 个方法 + 固定模型
10. 主结果：Full Harness 提升 CSR/RPR
11. 消融：每个模块的边际贡献
12. 探针：compile/pass、prompt-only、compile-only 的边界
13. 根因：Constraint-to-Program Projection Gap
14. 贡献总结：数据、taxonomy、metric、harness、probe、闭环

## Backup

1. 数据 schema 与样例
2. CSR/RPR 细节
3. prompt/template 与 API 运行配置
4. 失败案例和局限

## 视觉策略

- 每页只讲一个结论。
- 复用 benchmark target/redraw/result 三联图。
- 实验页以表格 + 小型条形图为主，少用大段文字。
- 关键图保持左右对称：问题图 / Harness 修复图 / 指标变化。
