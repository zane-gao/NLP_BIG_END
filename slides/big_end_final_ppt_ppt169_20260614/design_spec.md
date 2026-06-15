# big_end_final_ppt - Design Spec

> Human-readable design narrative — rationale, audience, style, color choices, content outline. Read once by downstream roles for context.
>
> Machine-readable execution contract: `spec_lock.md` (color / typography / icon / image short form). Executor re-reads `spec_lock.md` before every SVG page to resist context-compression drift. Keep both in sync; on divergence, `spec_lock.md` wins.

## I. Project Information

| Item | Value |
| ---- | ----- |
| **Project Name** | big_end_final_ppt |
| **Canvas Format** | PPT 16:9 (1280x720) |
| **Page Count** | 18 pages: 14 main pages + 4 backup pages |
| **Design Style** | B) General Consulting + academic defense / engineering system |
| **Target Audience** | NLP/AI 课程结题评审老师与同学，默认了解 LLM、benchmark、prompt、agent/harness，但不默认熟悉 TikZ |
| **Use Case** | 10-12 分钟结题答辩，目标是清楚说明问题定义、数据集、评价体系、harness 工程、实验设计与根因分析 |
| **Created Date** | 2026-06-14 |

---

## II. Canvas Specification

| Property | Value |
| -------- | ----- |
| **Format** | PPT 16:9 |
| **Dimensions** | 1280x720 |
| **viewBox** | `0 0 1280 720` |
| **Margins** | left/right 56px, top 44px, bottom 38px |
| **Content Area** | 1168x638; title band 86px, main content 520px, footer 32px |

---

## III. Visual Theme

### Theme Style

- **Style**: B) General Consulting + academic defense / engineering system
- **Theme**: Light theme
- **Tone**: restrained, evidence-first, engineering-oriented, defensible

### Color Scheme

| Role | HEX | Purpose |
| ---- | --- | ------- |
| **Background** | `#FFFFFF` | Page background |
| **Secondary bg** | `#F6F8FA` | Dense panels, tables, subtle bands |
| **Primary** | `#0B7285` | Harness / improvement / validated components |
| **Accent** | `#E8590C` | Errors / corruption / failure evidence |
| **Secondary accent** | `#1C7ED6` | Dataset, benchmark and neutral technical emphasis |
| **Body text** | `#1D1D1F` | Main body text |
| **Secondary text** | `#5C6773` | Captions, annotations |
| **Tertiary text** | `#8A94A3` | Footer and secondary labels |
| **Border/divider** | `#D9E2EC` | Card borders, table grid, diagram separators |
| **Success** | `#2F9E44` | Positive indicators and verified steps |
| **Warning** | `#C92A2A` | Regression, failure or unverified status |

### AI Image Strategy

- **Image Rendering**: vector-illustration
- **Image Palette**: cool-corporate

AI-generated images are used only where they help the defense narrative: the cover and root-cause concept page. They should use a mostly white / light-gray field, teal-blue system elements, and small orange-red corruption signals. No embedded long text, no decorative dark glow background, and no synthetic numeric result charts.

### Gradient Scheme (if needed, using SVG syntax)

```xml
<!-- Title / system accent gradient -->
<linearGradient id="titleGradient" x1="0%" y1="0%" x2="100%" y2="0%">
  <stop offset="0%" stop-color="#0B7285"/>
  <stop offset="100%" stop-color="#1C7ED6"/>
</linearGradient>

<!-- Error-to-repair narrative gradient -->
<linearGradient id="corruptionRepairGradient" x1="0%" y1="0%" x2="100%" y2="0%">
  <stop offset="0%" stop-color="#E8590C" stop-opacity="0.18"/>
  <stop offset="100%" stop-color="#0B7285" stop-opacity="0.18"/>
</linearGradient>
```

---

## IV. Typography System

### Font Plan

**Typography direction**: CJK-primary professional sans with monospace code accents.

| Role | Chinese | English | Fallback tail |
| ---- | ------- | ------- | ------------- |
| **Title** | `SimHei`, `"Microsoft YaHei"` | `Arial` | `sans-serif` |
| **Body** | `"Microsoft YaHei"` | `Arial` | `sans-serif` |
| **Emphasis** | `SimHei`, `"Microsoft YaHei"` | `Arial` | `sans-serif` |
| **Code** | — | `Consolas`, `"Courier New"` | `monospace` |

**Per-role font stacks**:

- Title: `SimHei, "Microsoft YaHei", Arial, sans-serif`
- Body: `"Microsoft YaHei", Arial, sans-serif`
- Emphasis: `SimHei, "Microsoft YaHei", Arial, sans-serif`
- Code: `Consolas, "Courier New", monospace`

### Font Size Hierarchy

**Baseline**: Body font size = 20px.

| Purpose | Ratio to body | Current Project | Weight |
| ------- | ------------- | --------------- | ------ |
| Cover title (hero headline) | 2.5-5x | 64-82px | Bold / Heavy |
| Chapter / section opener | 2-2.5x | 42-50px | Bold |
| Page title | 1.5-2x | 32-38px | Bold |
| Hero number / KPI | 1.5-2x | 34-44px | Bold |
| Subtitle | 1.2-1.5x | 24-28px | SemiBold |
| **Body content** | **1x** | **20px** | Regular |
| Annotation / caption | 0.7-0.85x | 14-16px | Regular |
| Page number / footnote | 0.5-0.65x | 11-13px | Regular |

Formula policy: `mixed`. Simple formulas such as `CSR = satisfied_constraints / total_constraints` and `RPR = preserved_unchanged_constraints / total_unchanged_constraints` remain editable text. No formula PNG is required for this deck.

---

## V. Layout Principles

### Page Structure

- **Header area**: 44-122px; page title, section tag, optional one-line core assertion.
- **Content area**: 122-654px; charts, diagrams, evidence images, tables and comparison structures.
- **Footer area**: 654-696px; page number, source status, run-id / evidence status when relevant.

### Layout Pattern Library (combine or break as content demands)

| Pattern | Suitable Scenarios |
| ------- | ----------------- |
| **Single column centered** | Cover, root-cause thesis, contribution summary |
| **Symmetric split (5:5)** | Failure examples and before/after comparisons |
| **Asymmetric split (3:7 / 2:8)** | Root-cause thesis with supporting diagram |
| **Top-bottom split** | Dataset statistics above examples, tables with notes |
| **Three/four column cards** | Taxonomy, contributions, method matrix |
| **Matrix grid (2×2)** | RQ and probe framing |
| **Z-pattern / waterfall** | Harness flow and repair loop |
| **Center-radiating** | Constraint IR / projection gap concept |
| **Full-bleed + floating text** | Cover only; AI image is low-noise background, text remains SVG |
| **Figure-text overlap** | Failure case: rendered evidence with native annotation overlays |
| **Negative-space-driven** | Root cause and closing contribution pages |

### Spacing Specification

**Universal**

| Element | Recommended Range | Current Project |
| ------- | ---------------- | --------------- |
| Safe margin from canvas edge | 40-60px | 56px left/right, 44px top, 38px bottom |
| Content block gap | 24-40px | 28px |
| Icon-text gap | 8-16px | 10px |

**Card-based layouts**

| Element | Recommended Range | Current Project |
| ------- | ---------------- | --------------- |
| Card gap | 20-32px | 24px |
| Card padding | 20-32px | 22px |
| Card border radius | 8-16px | 8px |
| Single-row card height | 530-600px | 520px |
| Double-row card height | 265-295px each | 250-270px |
| Three-column card width | 360-380px each | 360px |

**Non-card containers**

- Use divider lines, small labels and negative space rather than nested cards.
- Full-bleed / generated images must be softened by scrims; all important Chinese labels remain native SVG text.
- Benchmark images are evidence objects and use `no-crop`.

---

## VI. Icon Usage Specification

### Source

- **Built-in icon library**: `templates/icons/tabler-outline/`
- **Usage method**: SVG placeholder `<use data-icon="tabler-outline/icon-name" .../>`
- **Stroke width**: 2

### Recommended Icon List

| Purpose | Icon Path | Page |
| ------- | --------- | ---- |
| Dataset / benchmark | `tabler-outline/database` | P05 |
| Constraint corruption / error | `tabler-outline/alert-triangle` | P02, P03, P06 |
| Metrics / charts | `tabler-outline/chart-bar` | P07, P10, P11 |
| Harness automation | `tabler-outline/settings-automation` | P08 |
| TikZ / code generation | `tabler-outline/code` | P03, P09, P16 |
| CLI / runtime | `tabler-outline/terminal` | P02, P16 |
| Program artifact | `tabler-outline/file-code` | P03, P15 |
| Constraint target | `tabler-outline/target` | P04, P07 |
| Checklist / schema | `tabler-outline/checklist` | P04, P15 |
| Bug / failure | `tabler-outline/bug` | P06, P17 |
| Probe experiment | `tabler-outline/microscope` | P12 |
| Root cause | `tabler-outline/brain` | P13 |
| Insight / contribution | `tabler-outline/bulb` | P14 |
| API | `tabler-outline/api` | P16 |
| Runtime / server | `tabler-outline/server` | P16 |
| Model / compute | `tabler-outline/cpu` | P09, P16 |
| Workflow route | `tabler-outline/route` | P08 |
| Regression / revision | `tabler-outline/arrows-transfer-up-down` | P07, P17 |
| Evidence search | `tabler-outline/file-search` | P05 |
| Report artifact | `tabler-outline/file-report` | P14 |
| Verification | `tabler-outline/shield-check` | P08, P10 |
| Completed item | `tabler-outline/circle-check` | P14 |
| Failure marker | `tabler-outline/x` | P03, P17 |
| Probe scatter / visual metric | `tabler-outline/chart-dots` | P07, P12 |
| Infographic summary | `tabler-outline/chart-infographic` | P10 |

---

## VII. Visualization Reference List

Catalog read: 71 templates

| Page | Template | Path | Summary-quote (verbatim from `charts_index.json`) | Usage |
| ---- | -------- | ---- | ------------------------------------------------- | ----- |
| P04 | agenda_list | `templates/charts/agenda_list.svg` | "Pick for table of contents, meeting agendas, or presentation roadmap — numbered items + brief description + duration / owner per row. Skip for substantive content lists (use vertical_list) or single-page section dividers (use a cover layout)." | RQ1/RQ2/RQ3 roadmap |
| P05 | kpi_cards | `templates/charts/kpi_cards.svg` | "Pick for 4-8 standalone numeric metrics shown as overview cards (2x2 or 1x4) — exec summary opener, dashboard headline, quarterly recap, results-at-a-glance. Skip if metrics have target baselines (use bullet_chart) or single hero number (use gauge_chart)." | Dataset headline: 36 cases, 90 tasks, 417 TeXample entries, 12 local templates |
| P06 | icon_grid | `templates/charts/icon_grid.svg` | "Pick for 4-9 parallel features/capabilities/services as icon cards — feature grid, service lineup, benefits matrix, brand values, product highlights. Skip for sequential ordering (use numbered_steps) or hierarchical layers (use pyramid_chart)." | Seven error taxonomy classes |
| P07 | vertical_pillars | `templates/charts/vertical_pillars.svg` | "Pick for 1×3 / 1×4 / 1×5 vertical column layout where each pillar = one independent category with title + bullets — PEST (Political/Economic/Social/Technological), four-pillar strategy overview, side-by-side independent categories. Skip for 2×2 quadrant (use quadrant_text_bullets), pricing tiers (use comparison_columns), or 2×2 parallel aspects (use labeled_card)." | Program / structure / geometry / visual / revision metric families |
| P08 | pipeline_with_stages | `templates/charts/pipeline_with_stages.svg` | "Pick for 3-5 horizontal pipeline stages, each = title + 1-line description + output artifact, connected by arrows (data pipelines, ETL, build pipelines). Skip if any stage lacks an artifact (use process_flow or numbered_steps)." | Parser -> IR -> Skill -> Verify/Repair condensed harness pipeline |
| P09 | comparison_table | `templates/charts/comparison_table.svg` | "Pick for 2-4 plans/products compared across many feature rows (dense matrix). Skip for pricing-tier marketing layout (use comparison_columns)." | Direct / Prompt / CoT / Compile / IR+Skill / Full Harness capability matrix |
| P10 | consulting_table | `templates/charts/consulting_table.svg` | "Pick for high-density tables with embedded micro bar visuals (consulting/financial reports). Skip for plain text data (use basic_table)." | Main result table slot with compile/render/visual/CSR/RPR columns |
| P11 | waterfall_chart | `templates/charts/waterfall_chart.svg` | "Pick for stepwise additive/subtractive breakdown bridging a starting value to an ending value. Skip if no running total (use bar_chart)." | Ablation contribution chart slot once main experiment is populated |
| P12 | labeled_card | `templates/charts/labeled_card.svg` | "Pick for 3-4 parallel aspects of one subject with per-aspect titles + short body (self-introduction, four-pillar overview, capability quadrant). Skip for plain feature lists (use icon_grid), sequential steps (use numbered_steps), or strategic quadrants (use quadrant_text_bullets / matrix_2x2)." | Three probe conclusions |
| P13 | module_composition | `templates/charts/module_composition.svg` | "Pick for one parent container wrapping 3-N child module cards, each = title + 2-3 bullets — fits 'Feature X contains 3 parts, each with its own description'. Skip if source has only labels without descriptions (use numbered_steps or icon_grid)." | Projection gap decomposed into language constraints, program objects, render evidence |
| P14 | icon_grid | `templates/charts/icon_grid.svg` | "Pick for 4-9 parallel features/capabilities/services as icon cards — feature grid, service lineup, benefits matrix, brand values, product highlights. Skip for sequential ordering (use numbered_steps) or hierarchical layers (use pyramid_chart)." | Six contribution blocks |
| P15 | basic_table | `templates/charts/basic_table.svg` | "Pick for plain tabular text/number grid, 3-8 columns. Skip if cells need visual bars (use consulting_table) or qualitative scores (use harvey_balls_table)." | Benchmark schema backup |
| P16 | client_server_flow | `templates/charts/client_server_flow.svg` | "Pick for left-side clients + right-side servers with labeled bidirectional arrows for key interactions (request/response/push). Each module = name + 1-line description; each arrow must have an action label. Skip for non-distributed flows (use process_flow)." | API/runtime configuration backup |
| P17 | pros_cons_chart | `templates/charts/pros_cons_chart.svg` | "Pick for bilateral pros/cons list, 2-5 items per side. Skip for full feature comparison (use comparison_table) or numeric A/B mirror data (use butterfly_chart)." | Failure case: what compile caught vs. what remained wrong |
| P18 | vertical_list | `templates/charts/vertical_list.svg` | "Pick for 3-6 numbered key points each with a short description — design principles, core tenets, action items, key takeaways, recommendations, executive summary points. Skip for icon-style cards (use icon_grid) or sequential steps (use numbered_steps)." | Limitations and next work |

**Runners-up considered**

- `process_flow` | rejected for P08: harness stages each produce explicit artifacts, so `pipeline_with_stages` carries outputs better.
- `horizontal_bar_chart` | rejected for P05: dataset numbers are headline inventory statistics, not a ranking of comparable categories.
- `quadrant_text_bullets` | rejected for P06: taxonomy categories are parallel error classes, not a 2-axis named quadrant framework.
- `bullet_chart` | rejected for P10: current main-result table has no explicit target baselines, and real API results are still pending.

---

## VIII. Image Resource List

| Filename | Dimensions | Ratio | Purpose | Type | Layout pattern | Acquire Via | Status | Reference | text_policy | page_role |
| -------- | ---------- | ----- | ------- | ---- | -------------- | ----------- | ------ | --------- | ----------- | --------- |
| cover_constraint_corruption.png | 1280x720 | 1.78 | Cover backdrop for the project title | Background | #1 Full-bleed background with floating title + #29 Two-stop scrim — opaque on text side, transparent on focal side + #65 Image with NO text — labels added as native SVG | ai | Pending | Abstract executable-graphics scene where a constraint graph, code tokens, and rendered geometric nodes partially diverge; calm left-center region for title overlay; no letters, no numbers, no signs | none | hero_page |
| projection_gap_concept.png | 1280x720 | 1.78 | Root-cause concept image for Constraint-to-Program Projection Gap | Diagram | #44 Background image + native network/architecture diagram + #65 Image with NO text — labels added as native SVG | ai | Pending | Abstract three-layer system scene: language constraints, TikZ program objects, and rendered geometry are connected by partially misaligned projection paths; large quiet regions for native labels | none | local |
| texample_gallery_reference.png | 1280x720 | 1.78 | Visual reference for TeXample-based dataset construction | Web reference | #45 Background image + numbered hotspots with sidebar legend + #31 Color-tinted overlay | web | Pending | TeXample.net TikZ example gallery screenshot, clean composition, high-resolution |  |  |
| target_T01_neural_network.png | 500x309 | 1.62 | Reference image for neural-network failure example | Benchmark target | #48 Side-by-side comparison (before/after, A/B, then/now) + #21 Rounded rectangle crop | user | Existing | Project benchmark target T01 |  |  |
| redraw_T01_neural_network.png | 471x298 | 1.58 | Baseline redraw evidence for T01 | Benchmark redraw | #48 Side-by-side comparison (before/after, A/B, then/now) + #21 Rounded rectangle crop | user | Existing | Project benchmark redraw T01 |  |  |
| target_T04_consort_flowchart.png | 314x500 | 0.63 | Reference flowchart example for dataset diversity | Benchmark target | #19 Image floating in whitespace with thin frame and caption | user | Existing | Project benchmark target T04 |  |  |
| redraw_T04_consort_flowchart.png | 627x481 | 1.30 | Baseline flowchart redraw evidence | Benchmark redraw | #48 Side-by-side comparison (before/after, A/B, then/now) + #21 Rounded rectangle crop | user | Existing | Project benchmark redraw T04 |  |  |
| target_T15_sankey_diagram.png | 500x431 | 1.16 | Example of harder visual/flow structure | Benchmark target | #19 Image floating in whitespace with thin frame and caption | user | Existing | Project benchmark target T15 |  |  |
| target_T31_logic_matrix.png | 500x350 | 1.43 | Matrix-like target used for taxonomy and constraint examples | Benchmark target | #45 Background image + numbered hotspots with sidebar legend | user | Existing | Project benchmark target T31 |  |  |

Image-as-canvas coverage: P13 uses `#44` with native overlays; P05 can use `#45` for the TeXample reference if web sourcing succeeds. Benchmark evidence images use `no-crop` in `spec_lock.md`.

---

## IX. Content Outline

### Part 1: Problem Framing

#### Slide 01 - Cover

- **Layout**: Full-bleed generated background with left-center title overlay.
- **Title**: 面向 TikZ 图形生成与复刻修订的约束腐化评测与 Harness 缓解
- **Core message**: 结题工作把长上下文记忆腐化问题收缩到一个可执行、可渲染、可自动检查的 TikZ 图形生成场景。
- **Content**: 课程结题 / BIG_END / 2026-06-14；副标题突出 Benchmark + Harness + Root Cause。

#### Slide 02 - From Memory Rot to Constraint Corruption

- **Layout**: Left narrative column + right causal chain diagram.
- **Title**: 从 Memory Rot 到 Constraint Corruption
- **Core message**: TikZ 图形生成不是偏离原题，而是把长上下文约束遗失问题变成了能编译、能渲染、能审计的缩小任务。
- **Content**: 开题目标是 CLI 长上下文记忆腐化；中期聚焦 TikZ 图形生成与复刻修订；结题把问题定义为约束在“任务说明 -> 程序 -> 渲染结果”投影过程中的腐化。
- **Visualization**: custom causal chain with `terminal`, `alert-triangle`, `code`, `target` icons.

#### Slide 03 - Failure Example: Compile Pass Is Not Constraint Pass

- **Layout**: Symmetric evidence split: target vs. baseline redraw, with native annotation callouts.
- **Title**: 能编译，不代表图形约束被满足
- **Core message**: 失败样例的关键不在 LaTeX 语法，而在对象、方向、空间关系、标签和局部修订不变量被破坏。
- **Content**: 左侧 target，右侧 redraw；橙红 callout 标出遗漏、关系错、比例错；底部一句话：compile-pass 只能证明程序可执行，不能证明图像约束被满足。
- **Visualization**: image evidence using `target_T01_neural_network.png` and `redraw_T01_neural_network.png`.

#### Slide 04 - Research Questions

- **Layout**: RQ roadmap / agenda list.
- **Title**: 三个问题组织结题工作
- **Core message**: 结题贡献不是单点 prompt trick，而是围绕错误定义、评价指标、工程缓解和根因解释形成闭环。
- **Visualization**: agenda_list.
- **Content**: RQ1：错误如何系统分类和度量？RQ2：哪些 harness 组件真正提升可执行图形生成？RQ3：失败是基模能力缺陷，还是约束投影机制的问题？

### Part 2: Benchmark and Evaluation

#### Slide 05 - Dataset / Benchmark

- **Layout**: KPI cards on top + TeXample/gallery evidence and task split below.
- **Title**: 数据集：36 个 base case，90 个任务
- **Core message**: 数据集覆盖 image-to-TikZ、text-to-TikZ、revision 三类设置，并从 TeXample 图形模式抽象出可检索 skill index。
- **Visualization**: kpi_cards.
- **Content**: 36 base cases；90 benchmark tasks；36 image-to-TikZ / 18 text-to-TikZ / 36 revision；417 TeXample catalog entries；12 compile-validated local templates。

#### Slide 06 - Error Taxonomy

- **Layout**: 7-class icon grid with one-line definitions.
- **Title**: Taxonomy：错误不是只有编译失败
- **Core message**: Taxonomy 把“程序可执行”和“约束满足”拆开，避免只用 compile pass 误判模型能力。
- **Visualization**: icon_grid.
- **Content**: 编译/语法、对象遗漏/幻觉、属性错误、空间关系错误、文本/标签错误、复刻相似度不足、修订污染。

#### Slide 07 - Metrics

- **Layout**: Five metric pillars + formula callout.
- **Title**: 指标：从程序层到修订层
- **Core message**: CSR 衡量约束满足，RPR 衡量修订中不变量保持；视觉指标只作为可渲染证据的一部分。
- **Visualization**: vertical_pillars.
- **Content**: Program: Compile Pass / Warning Count；Structure: Object Recall / Relation Accuracy；Geometry: Spatial Accuracy / Alignment / Overlap；Visual: SSIM / edge IoU / Chamfer / foreground IoU；Revision: Edit Success / RPR / Regression Rate。

### Part 3: Harness Engineering

#### Slide 08 - Harness Architecture

- **Layout**: Pipeline stages with artifact labels.
- **Title**: Harness：把隐式约束变成可执行反馈
- **Core message**: Full Harness 的核心是 Constraint IR + TikZ Skill Retrieval + Compile/Render/Verifier + Local Repair 的闭环。
- **Visualization**: pipeline_with_stages.
- **Content**: Task Parser -> Constraint IR -> Skill Retrieval -> Generator -> Compile + Render -> Verifier -> Repair Agent；每一步都产生可检查 artifact。

#### Slide 09 - Method Matrix

- **Layout**: Dense comparison table.
- **Title**: 实验矩阵：只改变模型外策略
- **Core message**: 方法对比固定模型与温度，把改进归因到 prompt、编译反馈、skill 检索和完整 harness。
- **Visualization**: comparison_table.
- **Content**: Direct；Strong Prompt；Plan/CoT then Code；Compile Feedback；IR+Skill；Full Harness。行维度比较 IR、TeXample skill、编译反馈、渲染验证、局部修复。

#### Slide 10 - Main Results Slot

- **Layout**: Consulting result table + evidence status strip.
- **Title**: 主结果页：真实 API 结果待填充
- **Core message**: 当前工程链路已通过 dry-run 验证；真实 API 主实验完成前，不能把 dry-run 的 CSR/RPR 当作效果提升。
- **Visualization**: consulting_table.
- **Content**: 表列预留 compile pass、render pass、SSIM、edge IoU、CSR、RPR、repair iters。底部标注 runbook：`api_smoke_YYYYMMDD` -> `main_YYYYMMDD` -> aggregate。

#### Slide 11 - Ablation Slot

- **Layout**: Waterfall / contribution chart slot + ablation definitions.
- **Title**: 消融：每个 harness 模块的边际贡献
- **Core message**: 消融关注“为什么 Full Harness 有效”，不是只报告最终分数。
- **Visualization**: waterfall_chart.
- **Content**: `w/o IR`、`w/o Skill`、`w/o Compile Feedback`、`w/o Render Verification`、`w/o Local Repair`；真实数值待 `ablation_YYYYMMDD` 填充。

#### Slide 12 - Probe Experiments

- **Layout**: Three labeled cards.
- **Title**: 探针：定位失败边界
- **Core message**: 探针实验检验 compile-pass、prompt-only、compile-only feedback 的边界，从而支持 projection gap 解释。
- **Visualization**: labeled_card.
- **Content**: Probe 1: compile-pass 不等于 constraint-pass；Probe 2: prompt-only 有上限；Probe 3: compile feedback 主要修语法，难以修空间与修订不变量。

### Part 4: Root Cause and Contributions

#### Slide 13 - Constraint-to-Program Projection Gap

- **Layout**: Generated concept image as background anchor + native module composition overlays.
- **Title**: 根因：Constraint-to-Program Projection Gap
- **Core message**: 模型可能已在语言层识别约束，但把约束稳定投影到 TikZ 坐标、节点、边、样式和局部修订时发生断裂。
- **Visualization**: module_composition.
- **Content**: 语言层约束、程序层对象、渲染层证据三者之间存在投影误差；harness 工程通过显式 IR、外部 skill、可执行反馈和局部修复缩短投影链路。

#### Slide 14 - Contribution Summary

- **Layout**: Six contribution cards, conclusion-first.
- **Title**: 贡献：一个可复现的约束腐化研究闭环
- **Core message**: 结题贡献包括 benchmark、taxonomy、metrics、harness、TikZ skill 和 root-cause probes。
- **Visualization**: icon_grid.
- **Content**: 36/90 benchmark；7-class taxonomy；CSR/RPR + visual metrics；Full Harness 工程；TeXample skill index + templates；projection gap 探针解释。

### Backup

#### Slide 15 - Backup: Benchmark Schema

- **Layout**: Basic table.
- **Title**: Backup：case/task/result schema
- **Core message**: Benchmark 可复现的关键是 case、task、result 三层 schema 分离。
- **Visualization**: basic_table.
- **Content**: case metadata、target image、prompt/task type、candidate tex、compile/render outputs、image metrics、constraint audit fields。

#### Slide 16 - Backup: API and Runtime

- **Layout**: Client-server flow.
- **Title**: Backup：API/runtime 配置
- **Core message**: API key 只通过运行时环境变量传入，实验脚本记录 provider/model/run_id，不把 secret 写入文件。
- **Visualization**: client_server_flow.
- **Content**: DeepSeek 官方 API；Polo/NewAPI compatible endpoint；`scripts/run_benchmark.py`；`scripts/aggregate_runs.py`；run artifacts。

#### Slide 17 - Backup: Failure Case

- **Layout**: Pros/cons split: compile caught vs. constraint missed.
- **Title**: Backup：失败案例拆解
- **Core message**: 编译反馈能快速修语法，但遗漏对象、错空间关系、修订污染需要约束级 verifier。
- **Visualization**: pros_cons_chart.
- **Content**: Compile caught: missing library, bad brackets, undefined control sequence；Constraint missed: wrong arrow direction, label drift, layout collapse, unchanged part regression。

#### Slide 18 - Backup: Limitations

- **Layout**: Vertical list.
- **Title**: Backup：局限与后续工作
- **Core message**: 当前工作完成了工程闭环，但真实 API 主实验、约束审计自动化和更大规模 TeXample 覆盖仍需继续推进。
- **Visualization**: vertical_list.
- **Content**: 真实主实验待跑；CSR/RPR 仍需人工或 LLM 审计接入；多模态模型差异需分层报告；根因解释需要更多模型族验证。

---

## X. Speaker Notes Requirements

One speaker note file per page, saved to `notes/`.

- **Filename**: match SVG name, e.g. `01_cover.md`.
- **Total duration**: 10-12 minutes main presentation; backup pages only for Q&A.
- **Style**: conclusion-first, formal but readable, avoid overclaiming unrun experiments.
- **Result disclaimer**: pages 10-12 must explicitly distinguish verified dry-run engineering evidence from pending real API metrics until real runs are available.

---

## XI. Technical Constraints Reminder

### SVG Generation Must Follow:

1. viewBox: `0 0 1280 720`
2. Background uses `<rect>` elements
3. Text wrapping uses `<tspan>` (`<foreignObject>` FORBIDDEN)
4. Transparency uses `fill-opacity` / `stroke-opacity`; `rgba()` FORBIDDEN
5. FORBIDDEN: `mask`, `<style>`, `class`, `foreignObject`
6. FORBIDDEN: `textPath`, `animate*`, `script`
7. Text characters: write typography and symbols as raw Unicode where possible; XML reserved chars in text MUST be escaped as `&amp;` `&lt;` `&gt;` `&quot;` `&apos;`
8. `marker-start` / `marker-end` conditionally allowed with simple marker shapes in `<defs>`
9. `clipPath` conditionally allowed only on `<image>` elements

### PPT Compatibility Rules:

- `<g opacity="...">` FORBIDDEN; set opacity on each child element individually.
- Image transparency uses overlay mask layer via `<rect>` and `fill-opacity`.
- Inline styles only; external CSS and `@font-face` FORBIDDEN.
