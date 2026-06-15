# 相关工作调研

## 1. Text/Image-to-TikZ

- **AutomaTikZ: Text-Guided Synthesis of Scientific Vector Graphics with TikZ**（ICLR 2024 / arXiv 2023）：构建 DaTikZ 文本-TikZ 数据集，并训练面向科学矢量图生成的模型；它证明 TikZ 可作为科学图形的中间表示。
- **DeTikZify: Synthesizing Graphics Programs for Scientific Figures and Sketches with TikZ**（NeurIPS 2024）：从草图或已有图像合成语义保持的 TikZ 程序，更接近 image-to-TikZ。
- **LLM Code Customization with Visual Results: A Benchmark on TikZ / vTikZ**（EASE 2025 / arXiv 2025）：关注自然语言修改 TikZ 代码后的视觉结果，是本项目 revision/RPR 任务最接近的外部 benchmark。
- **TikZilla: Scaling Text-to-TikZ with High-Quality Data and Reinforcement Learning**（arXiv 2026）：通过更大更干净的数据和基于 rendered semantics 的 RL 训练改进 Text-to-TikZ。
- **GeoTikzBridge: Advancing Multimodal Code Generation for Geometric Perception and Reasoning**（CVPR 2026 / arXiv 2026）：从几何感知和大规模 image-to-TikZ 数据扩展角度推进。

本项目差异点：不主要训练新模型，也不只扩大数据，而是把 TikZ 作为可执行约束系统，固定模型后研究模型外 Harness 对约束满足和修订保持的提升。

## 2. 代码生成与编译反馈

编译反馈能提升程序合法性，但 TikZ 的特殊性是：能编译不等于图对了。因此本项目把 compile feedback 放在程序层指标中，同时加入 render verification 和 constraint verifier。

## 3. 指令遵循与约束评测

通用指令遵循评测常关注格式、事实、多约束自然语言任务。可参考：

- **FollowBench: A Multi-level Fine-grained Constraints Following Benchmark for Large Language Models**（ACL 2024）：用逐层增加约束的方式评测细粒度指令遵循能力。
- **ComplexBench: Benchmarking Complex Instruction-Following with Multiple Constraints Composition**（arXiv 2024）：强调多约束组合结构对指令遵循的挑战。
- **CFBench: A Comprehensive Constraints-Following Benchmark for LLMs**（arXiv 2024）：从真实用户指令角度系统整理多类型约束。

TikZ 的优势是自然语言约束最终必须落到可执行程序和渲染图像上，因此能更细粒度地区分对象、关系、几何、样式、文本和修订不变量。

## 4. Agent Harness / Workflow Engineering

ReAct、Reflexion、Self-Refine、RAG、lm-evaluation-harness、HELM 等工作说明，模型外工具链和评测协议可以显著改变模型可用性。本项目把这个思想落到 TikZ：固定模型，只改变 Task Parser、Constraint IR、Skill Retrieval、Compile/Render/Verify/Repair。

## 5. 参考链接

- TeXample list: https://texample.net/list/
- AutomaTikZ: https://arxiv.org/abs/2310.00367
- AutomaTikZ OpenReview: https://openreview.net/forum?id=v3K5TVP8kZ
- DeTikZify OpenReview: https://openreview.net/forum?id=bcVLFQCOjc
- DeTikZify GitHub: https://github.com/potamides/detikzify
- vTikZ: https://arxiv.org/abs/2505.04670
- vTikZ EASE 2025 page: https://conf.researchr.org/details/ease-2025/ease-2025-ai-models---data/24/LLM-Code-Customization-with-Visual-Results-A-Benchmark-on-TikZ
- TikZilla: https://arxiv.org/abs/2603.03072
- GeoTikzBridge: https://arxiv.org/abs/2603.22687
- CFBench: https://arxiv.org/abs/2408.01122
- ComplexBench: https://arxiv.org/abs/2407.03978
- FollowBench: https://github.com/YJiangcm/FollowBench
- ReAct: https://arxiv.org/abs/2210.03629
- Reflexion: https://arxiv.org/abs/2303.11366
- Self-Refine: https://arxiv.org/abs/2303.17651
- lm-evaluation-harness: https://github.com/EleutherAI/lm-evaluation-harness
- HELM: https://arxiv.org/abs/2211.09110
- CC BY-SA 4.0: https://creativecommons.org/licenses/by-sa/4.0/
