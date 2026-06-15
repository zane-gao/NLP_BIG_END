# API 运行说明

本项目支持 OpenAI-compatible chat completions。真实 key 只在运行时通过环境变量传入，不写入任何仓库文件、报告或 PPT。

用户已经在对话中提供过 DeepSeek 官方 API 与 Polo/NewAPI 中转信息；执行时只在当前 shell 临时 export 对应 key。不要把明文 key 写入 `.env`、Markdown、LaTeX、PPT 或 `runs/`。

PoloAPI 参考文档入口：<https://help.poloapi.com/node/019831eb-ecad-7201-981e-e30b0713c3d0>。2026-06-14 复查确认：开发时可把 OpenAI 官方 API base URL 替换为 `https://poloai.top`，部分客户端需要追加 `/v1` 或 `/v1/chat/completions`；模型名必须从模型广场复制并保持完全一致。本项目 smoke 已验证 `/v1/chat/completions` 可用。

PoloAPI 接口文档入口：<https://apidoc.poloapi.com/>。图片生成文档列出的 OpenAI-compatible 路径为 `/v1/images/generations`，示例模型为 `gpt-image-2`，返回可包含 `b64_json`。

## DeepSeek 官方 API

```bash
export DEEPSEEK_API_KEY="<your-key>"
export BIG_END_PROVIDER=deepseek
export BIG_END_BASE_URL=https://api.deepseek.com
export BIG_END_API_KEY_ENV=DEEPSEEK_API_KEY
export BIG_END_MODEL=deepseek-v4-pro
```

说明：正式最强模型族对照使用 `deepseek-v4-pro`。如果 DeepSeek 官方控制台给出的可用模型名发生变化，以控制台和官方文档为准；同一轮实验中模型名一旦确定不得更换。

## Polo/NewAPI 中转

```bash
export POLO_API_KEY="<your-key>"
export BIG_END_PROVIDER=polo
export BIG_END_BASE_URL=https://poloai.top
export BIG_END_API_PATH=/v1/chat/completions
export BIG_END_API_KEY_ENV=POLO_API_KEY
export BIG_END_MODEL="<model-name>"
```

如果中转站实际路径不是 `/v1/chat/completions`，只改 `BIG_END_API_PATH`，不要改实验脚本。

## 多模态设置

如果模型支持 OpenAI-compatible 的 `image_url` 消息格式，运行时加：

```bash
PYTHONPATH=. python3 scripts/run_benchmark.py \
  --include-image-url \
  --limit 2 \
  --methods direct,full_harness \
  --run-id api_vision_smoke
```

如果模型不支持图像输入，不加 `--include-image-url`；此时 Image-to-TikZ 任务使用文字目标、约束清单、TeXample 来源链接和 skill pattern 检索。

## PPT 生图 / gpt-image-2

PPT 项目中的生成图提示词在：

```text
slides/big_end_final_ppt_ppt169_20260614/images/image_prompts.json
```

可用 PoloAPI 图片接口重新生成封面和根因概念图。真实 key 只放当前 shell：

```bash
export POLO_IMAGE_API_KEY="<your-key>"
export BIG_END_IMAGE_BASE_URL=https://poloai.top
export BIG_END_IMAGE_API_PATH=/v1/images/generations
export BIG_END_IMAGE_API_KEY_ENV=POLO_IMAGE_API_KEY
export BIG_END_IMAGE_MODEL=gpt-image-2
export BIG_END_IMAGE_AUTH_SCHEME=raw

~/.codex/venvs/codex311/bin/python scripts/generate_ppt_images_polo.py --dry-run
~/.codex/venvs/codex311/bin/python scripts/generate_ppt_images_polo.py --overwrite
```

说明：

- `--auth-scheme raw` 对齐 PoloAPI 图片接口文档里的 `Authorization: <key>` 示例；如果通道要求 OpenAI 风格鉴权，改为 `--auth-scheme bearer`。
- 16:9 / 2K 图默认映射为 `2048x1152`，避免显式传入文档中不建议的 `size=auto`。
- 脚本只保存生成图片和脱敏 manifest，不保存原始响应中的 base64，也不记录 key。

## 推荐 smoke test

```bash
PYTHONPATH=. python3 scripts/run_benchmark.py \
  --limit 2 \
  --methods direct,strong_prompt,compile_feedback,ir_skill,full_harness \
  --run-id api_smoke_YYYYMMDD \
  --max-repair-iters 2
PYTHONPATH=. python3 scripts/aggregate_runs.py api_smoke_YYYYMMDD
```

基础 Python 环境缺少 PyMuPDF/Pillow/numpy/skimage 时，compile 仍会运行，render/image metrics 会记录 `skipped_missing_dependency`。当前已验证可用环境为：

```bash
PYTHONPATH=. ~/.codex/venvs/codex311/bin/python scripts/run_benchmark.py ...
```

该环境已具备 PyMuPDF、Pillow、NumPy、SciPy 和 scikit-image。系统 `/usr/bin/python3` 为 Python 3.9，缺少 `fitz`，不建议用于需要渲染和视觉指标的真实实验。

2026-06-14 已验证 run：

```bash
PYTHONPATH=. ~/.codex/venvs/codex311/bin/python scripts/run_benchmark.py \
  --limit 2 \
  --methods direct,strong_prompt,compile_feedback,ir_skill,full_harness \
  --run-id api_smoke_py311_20260614 \
  --max-repair-iters 2
PYTHONPATH=. ~/.codex/venvs/codex311/bin/python scripts/aggregate_runs.py api_smoke_py311_20260614
```

该 run 仅是 smoke test，不作为最终主实验结论。

## 记录规则

每次真实实验必须在 run summary 中记录：

- provider
- base URL 域名
- model
- temperature
- max tokens
- run id
- started/finished time

禁止记录明文 key。
