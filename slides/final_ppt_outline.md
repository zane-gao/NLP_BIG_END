# BIG_END Final PPT Outline

最终 PPTX 以本文件为页面级 spec 起点；生成 PPT 前需要先锁定真实实验结果图表。

1. 标题：TikZ 约束腐化评测与 Harness 缓解
2. 背景：CLI Agent Memory Rot 到 Constraint Corruption
3. 失败例：compile pass 但图形约束错
4. RQs：错误、简单策略、Harness
5. Dataset：36 base case / 90 task
6. Taxonomy：7 类错误
7. Metrics：CSR / RPR / visual metrics
8. Harness：parse -> IR -> skill -> compile -> render -> verify -> repair
9. Methods：Direct 到 Full Harness
10. Main Results：主表 + 关键提升
11. ConstraintWeave Method：constraint state + skill prior + execution feedback + local repair
12. Ablation：模块边际贡献
13. Probes：根因证据
14. Projection Gap：理论解释
15. Contributions：数据、评测、系统、分析

Backup:

16. Schema
17. Multi-model generalization
18. Enlarged failure case
19. Limitations and future work
