# 报告概念图生图提示词

本文件保存报告中两张可替换概念图的文字描述。当前本地已经有 `report/figures/paper_main_concept.png` 和 `report/figures/projection_gap_mechanism.png`，但后续默认不再从 Codex 里调用 `gpt-image-2` API；若需要更高质量成图，可把下面提示词交给外部专业生图流程，生成后覆盖同名文件并重新编译报告。

## 论文主图：`paper_main_concept.png`

生成一张正式学术论文主图，主题是“TikZ 图形生成不是纯语言建模，而是二维约束投影任务”。画面采用 16:9 横向构图、白底、简洁科技论文风格，适合 NeurIPS/Nature 风格论文插图。

画面从左到右分为三段。左侧是输入侧：一张参考科学图和一组自然语言约束，显式表现对象、关系、几何、样式和文字标签。中间是结构化二维平面：包含节点、边、区域、坐标轴、锚点和标签，强调 node / edge / region 的结构指针。右侧是输出侧：一段 TikZ 程序和它编译渲染后的二维图形。

在“隐式约束/结构表示”和“TikZ token 程序”之间画出一个明显但不过度夸张的断裂，标注为 Constraint-to-Program Projection Gap。再用一条桥接式流程表示 ConstraintWeave harness：Constraint IR、Skill Retrieval、Compile/Render Feedback、Verifier、Local Repair 依次连接断裂两侧，说明外部闭环如何把隐式约束变成可检查、可执行、可修复的状态。

视觉要求：布局清晰、线条锐利、留白充足、适合放入论文首页；主色使用克制的蓝、绿、橙、红，避免大面积渐变和装饰性背景；文字尽量少且大，只保留 Constraints、Plane Structure、TikZ Program、Render、ConstraintWeave、Projection Gap 等短标签；不要卡通风格、不要营销海报风格、不要水印、不要品牌 logo、不要暗色背景、不要密集小字。

## 根因机制图：`projection_gap_mechanism.png`

生成一张正式学术机制示意图，主题是“Constraint-to-Program Projection Gap 如何导致 TikZ 约束腐化，以及 ConstraintWeave 为什么能缓解”。画面采用 1:1 或接近 4:3 构图、白底、论文机制图风格，适合放在根因分析章节。

上半部分展示失败链路：Task Intent / Visual Constraints 进入 Implicit Structured Bindings，再进入 Autoregressive TikZ Tokens，最后生成 Rendered Output。在 Implicit Structured Bindings 与 TikZ Tokens 之间画出红色虚线断裂或裂缝，标注 Projection Gap。断裂附近可用小图标或抽象元素表现对象绑定丢失、边方向反转、坐标偏移、样式作用域漂移和文本标签错配。

下半部分展示修复链路：Explicit Constraint State、Structural Retrieval Prior、Compile/Render Feedback、Verifier + Local Repair 四个模块从下方回连到上方失败链路。强调这些模块不是替代基模，而是缩短并校正从约束到程序的投影路径：把隐式约束外化，把结构先验注入，把执行错误暴露出来，再用局部修复避免整图重写污染。

视觉要求：结构严谨、层级清晰、箭头方向明确；主色使用克制蓝绿表示正常链路，红色表示 gap/错误，橙色表示反馈修复；所有标签短且可读，避免长段文字；不要卡通人物、不要过度拟物、不要营销图、不要水印、不要品牌 logo、不要深色背景。
