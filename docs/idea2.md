结题不要写成“开题做长上下文，后来改做 TikZ”，而要写成：

**我们从“CLI Agent 长上下文记忆腐化”这个大问题出发，选择 TikZ 图形生成/复刻/修订作为一个可控、可执行、可自动评测的子场景，研究 LLM 在多约束图形程序生成中的约束保持、错误累积与 Harness 工程缓解机制。**

这样开题和中期就能闭环。开题报告本来就把核心问题定义成：名义上下文长度不等于可靠任务记忆，真实 CLI Agent 会在约束、证据、状态、工具轨迹中发生遗忘、漂移和错误累积；并且计划固定底座模型，只比较 Raw LC、RAG、Compaction、Memory、Full Harness 等模型外策略。 中期聚焦 TikZ，可以解释为：**把大问题缩小到一个最容易闭环验证的 executable artifact generation 场景。**

## 1. 结题主线：从 Memory Rot 到 Constraint Rot

你们现在最适合的结题标题可以是：

**面向 TikZ 图形生成与复刻修订的约束腐化评测与 Harness 工程缓解机制研究**

或者更论文味一点：

**From Prompt Constraints to Executable Graphics: Evaluating and Mitigating Constraint Corruption in LLM-based TikZ Generation**

核心概念建议从“长上下文记忆腐化”升级/细化为  **约束腐化 Constraint Corruption** ：

> 在 TikZ 图形生成、复刻与修订任务中，模型虽然能够读懂自然语言需求或参考图，但在生成可执行图形程序时，容易发生约束遗漏、空间关系漂移、对象属性错配、局部修订破坏全局一致性等问题。Harness 的作用不是单纯让模型“多想一想”，而是把图形任务拆成可验证约束、可执行代码、可渲染图像和可追踪修订记录，从而降低约束腐化。

这条主线很好，因为它同时继承开题的三个 RQ：如何发生、如何测量、Harness 是否有效。开题中原本的 RQ 就是“记忆腐化如何发生、如何可复现测量、Harness 是否有效”；结题只需要把对象从泛 CLI Agent 具体化为 TikZ 图形程序生成。

## 2. 你们的贡献应该重新组织成 6 个层级

你现在的构思是对的，但顺序要更“论文化”：不要平铺说“做了数据集、taxonomy、评价体系、harness、探针实验”，而要组织成一条因果链。

### C1：构建 TikZ 约束遵循评测集

贡献表述：

**我们构建了一个面向 TikZ 图形生成、复刻与修订的评测集，覆盖文本到图形、参考图复刻、多轮局部修订三类任务，并为每个样本标注可验证的图形约束。**

建议数据集 schema 写成：

| 字段                   | 含义                                           |
| ---------------------- | ---------------------------------------------- |
| `task_type`          | generation / replication / revision            |
| `prompt`             | 用户自然语言要求                               |
| `reference_image`    | 复刻或修订时的参考图，可选                     |
| `previous_tikz`      | 修订任务的上一版 TikZ，可选                    |
| `target_constraints` | 对象、关系、布局、颜色、文本、箭头、层级等约束 |
| `gold_or_reference`  | 人工参考答案或目标渲染图                       |
| `rubric`             | 每个约束的评分规则                             |
| `difficulty_tags`    | 对象数、空间关系复杂度、多轮依赖、样式约束等   |

注意，这里的数据集不是普通 text-to-image 数据集，而是  **constraint-grounded executable graphics dataset** 。这比“我们收集了一些 TikZ 题目”高级很多。

### C2：提出 TikZ 错误 taxonomy

建议 taxonomy 分成 7 类：

| 错误类型       | 例子                                | 对应根因              |
| -------------- | ----------------------------------- | --------------------- |
| 编译/语法错误  | LaTeX 编译失败、库缺失、括号不匹配  | 程序合法性不足        |
| 对象遗漏/幻觉  | 少画节点、多画不存在元素            | 约束召回失败          |
| 属性错误       | 颜色、形状、线型、箭头方向错误      | 局部属性绑定失败      |
| 空间关系错误   | 上下左右、包含、对齐、距离错误      | 几何约束投影失败      |
| 文本/标签错误  | 公式、中文、编号、图例错误          | 文本约束保持失败      |
| 复刻相似度不足 | 大体结构不对、布局比例失真          | 视觉—代码映射失败    |
| 修订污染       | 改 A 时破坏 B，局部修订导致全局退化 | 多轮状态/编辑约束腐化 |

这套 taxonomy 要和 Harness 对应起来。比如编译错误由 compile loop 缓解，空间关系错误由 layout verifier 缓解，修订污染由 edit-locality checker 缓解。这样就不是“分类而已”，而是“分类指导工程干预”。

### C3：建立多层评价体系

不要只用 CLIPScore/SSIM 这类视觉相似度。TikZ 的优势是可以走 **程序—渲染—约束** 三层评价。

建议指标分 5 层：

| 层级   | 指标                                                                             |
| ------ | -------------------------------------------------------------------------------- |
| 程序层 | Compile Success、Warning Count、TikZ Library Validity                            |
| 结构层 | Object Recall、Edge Recall、Label Accuracy、Graph Edit Distance                  |
| 几何层 | Position Relation Accuracy、Alignment Score、Overlap Violation、Bounding Box IoU |
| 视觉层 | Render Similarity、OCR Text Match、Human Preference                              |
| 修订层 | Edit Success、Edit Locality、Unchanged Constraint Preservation、Regression Rate  |

主指标建议定义为：

**Constraint Satisfaction Rate, CSR**

也就是：

[
CSR = \frac{\text{满足的约束数}}{\text{总约束数}}
]

再加一个结题很有杀伤力的指标：

**Revision Preservation Rate, RPR**

即模型执行一次修订后，原本不应变化的约束有多少仍被保持。这个指标能把“中期 TikZ 修订”与“开题长上下文记忆腐化”直接连起来。

### C4：实现 Harness：skill + agent + workflow

你们的 Harness 不要写成“prompt 工程”，而要写成一个模块化系统。

建议架构：

```text
User Task / Reference Image
        ↓
Task Parser
抽取对象、关系、样式、文本、修订目标
        ↓
Constraint IR
把自然语言/图像目标转成结构化约束
        ↓
TikZ Generator
生成初版代码
        ↓
Compile + Render
编译并渲染为图像
        ↓
Verifier
检查编译、对象、文本、布局、视觉相似度
        ↓
Repair Agent
根据失败约束定点修复
        ↓
Final TikZ + Report
输出代码、渲染图、约束满足报告
```

对应你说的 skill + agent + workflow：

| 部分     | 作用                                                                     |
| -------- | ------------------------------------------------------------------------ |
| Skill    | TikZ 语法库、常用图形模板、坐标系统、布局规则、编译报错修复规则          |
| Agent    | 负责规划、生成、反思、定位错误、局部修订                                 |
| Workflow | 固定执行顺序：parse → generate → compile → render → verify → repair |

开题报告里原本就强调：控制变量应该是固定模型，只改变上下文构造、检索、压缩、记忆、allocator 等 Harness 策略。结题可以继承这个思想：**固定模型，变化 Harness。**

## 3. 最关键：根因不要写成“模型不够强”，而要写成 Projection Gap

你现在说“探针实验探索根因，进一步给出根治方法”，这里最好的理论抓手是：

**语义/视觉意图 ≠ 可执行图形程序表示。**

也就是说，模型可能“看懂了”或“说对了”，但它没有把约束稳定投影到 TikZ 的程序空间里。

我建议把根因命名为：

**Constraint-to-Program Projection Gap**

中文叫：

**约束到程序的投影断裂**

它比“模型幻觉”“注意力不集中”“prompt 不够好”更深。

形式化可以这样写：

给定用户目标或参考图中的约束集合 (C)，模型生成 TikZ 程序 (p)，渲染器得到图像 (r = R(p))。理想情况是：

[
V(R(p), C) = 1
]

其中 (V) 是约束验证器。失败不是单一的，而可以分解成：

```text
自然语言/图像意图
        ↓
约束抽取失败：没识别出 C
        ↓
程序投影失败：识别出 C，但没写成正确 TikZ
        ↓
执行失败：TikZ 编译或库调用失败
        ↓
渲染失败：代码能跑，但视觉关系不满足
        ↓
修订失败：当前改动破坏历史约束
```

这就是你们结题的理论核心。

相关工作可以这样对比：AutomaTikZ 把 TikZ 作为科学图形的中间表示并构建 DaTikZ 数据集，DeTikZify 做图像/草图到 TikZ 并用 MCTS 迭代优化，TikZilla 进一步指出 Text-to-TikZ 中 SFT 不直接暴露 rendered semantics，容易出现循环、无关内容、空间关系错误，并引入 RL/render reward；GeoTikzBridge 则从几何感知和 image-to-TikZ 数据扩展角度推进。([arXiv](https://arxiv.org/abs/2310.00367?utm_source=chatgpt.com "AutomaTikZ: Text-Guided Synthesis of Scientific Vector Graphics with TikZ")) 你们的差异点应写成：**我们不是主要训练新模型，也不是只扩大数据，而是把 TikZ 任务作为可执行约束系统，研究模型外 Harness 如何通过约束解析、编译反馈、渲染验证和局部修复提升约束满足率。**

## 4. 探针实验怎么设计

探针实验的目标不是“再跑几个模型”，而是证明错误根因在哪里。

建议设计 6 组 probe：

### Probe 1：Prompt-only 是否能解决？

比较：

```text
P1 直接生成
P2 强化约束提示
P3 few-shot 示例提示
P4 分步骤 Chain-of-Thought 提示
```

如果 P2-P4 只提升一点点，但空间关系/修订污染仍然严重，就可以说明：问题不只是提示说明不足，而是约束投影层缺失。

### Probe 2：编译反馈能解决多少？

比较：

```text
Direct
Direct + compile error feedback
Direct + compile + render feedback
Full Harness
```

预期结论：

编译反馈主要修复语法错误，但对空间关系、对象遗漏、修订污染帮助有限。说明“能编译”不等于“满足图形约束”。

### Probe 3：约束类型难度

把约束分成：

```text
对象存在约束
属性约束
文本约束
拓扑关系约束
几何布局约束
多轮修订保持约束
```

通常对象/颜色较容易，布局/相对位置/局部修订最难。这个能支撑 taxonomy。

### Probe 4：任务模式难度

比较：

```text
Text-to-TikZ
Image-to-TikZ replication
TikZ revision
Multi-turn revision
```

预期：revision 尤其是 multi-turn revision 最能暴露开题中的 memory rot，因为模型要记住“不该改什么”。

### Probe 5：Constraint IR 是否有效？

比较：

```text
无 IR：直接让模型写 TikZ
弱 IR：先列出对象和关系
强 IR：结构化 JSON scene graph + 再生成 TikZ
强 IR + verifier + repair
```

这组最重要。如果强 IR 显著提升 CSR/RPR，就能支撑你们的根因：**显式约束中间表示能缓解自然语言到程序的投影断裂。**

### Probe 6：闭集/开放世界边界

这个用于让结论更克制：

```text
见过的图形模板 / 未见过的图形模板
常见 TikZ 库 / 罕见 TikZ 库
规则布局 / 自由复杂布局
```

结论可以写成：Harness 在闭集模板和可枚举约束上效果最好；开放世界复杂图形仍需要更强视觉理解、示例检索或训练增强。

## 5. 我最建议你现在做的收口动作

现在不要再扩散新 idea 了。结题最重要的是做成一条证据链：

```text
开题大问题：长上下文/多轮 Agent 会发生记忆与约束腐化
        ↓
中期子问题：TikZ 是可执行图形程序生成的可控场景
        ↓
数据集：构造生成/复刻/修订任务
        ↓
评价：把“好不好看”拆成可测约束
        ↓
Taxonomy：知道错在哪里
        ↓
Harness：针对错误类型逐层修复
        ↓
Probe：证明 prompt-only / compile-only 不足
        ↓
根因：Constraint-to-Program Projection Gap
        ↓
方法定位：模型外约束投影与可审计修复
```

你这个项目最强的卖点不是“我们做了一个 TikZ 小工具”，而是：

**你们把一个原本很主观的图形生成问题，变成了可约束、可执行、可验证、可归因、可消融的 Agent Harness 研究问题。**
