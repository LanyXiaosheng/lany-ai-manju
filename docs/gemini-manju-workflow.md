# Gemini AI 漫剧全链路实战手册

本手册说明如何将 **漫剧老李 V8.2.0-SLIM 导演规则体系** 与 **Gemini 多模态 API（文本推理 + 图像生成 + TTS 配音 + Lyria 配乐）** 组合为一条可复用的 AI 漫剧工业化生产流水线。

---

## 一、角色分工：规则脑 × 渲染手

| 环节 | 负责模块 | 核心产出 |
| :--- | :--- | :--- |
| **立项与锁系统（P0）** | `short-drama-director` | 逐项确认 8 项制作锁，生成 `00_立项包.md` 并通过 `check_locks.py` |
| **采风与剧本（P1）** | `sd-recon-engine` + `sd-script-engine` | 对标情报卡、分集剧本、12 节拍情绪曲线、台词七维诊断与拟人化 |
| **资产提示词（P2a）** | `sd-asset-engine` | 角色四格板 / 八格板提示词、16:9 场景五宫格提示词、关键道具与台账 |
| **资产实图渲染（P2b）** | `gemini-manju-studio` + `scripts/gemini_media.py image` | 用 `gemini-3-pro-image` / `gemini-3.1-flash-image` 渲染锁定参考图（M1 → M2） |
| **文武分镜（P3）** | `sd-decision-engine` + `sd-storyboard-engine` + 三大打戏引擎 | 剧情分镜、动作相位故事板、空间站位方案（C+ / C++） |
| **视频投喂封装（P4）** | `sd-feed-engine` | Seedance 2.5 / 2.0 七段式投喂稿 + 《素材接线单》 |
| **配音与配乐（P4.5）** | `sd-qc-engine` + `scripts/gemini_media.py tts/music` | `gemini-3.8-flash-tts` 角色配音 WAV + `lyria-3.5` BGM 音轨 |
| **机检与交付（P5）** | `gate_check.py` + `audit_contract.py` + `build_board_lite.py` | C1~C41 机检清零 + 单文件离线 HTML 故事板看板 |

---

## 二、推荐模型选型（按环节配比）

- **剧本 / 分镜 / 总控推理**：`gemini-4-neon`（深度导演规划）、`gemini-3.8-flash`（高速迭代与批量改写）
- **主力角色与核心场景图**：`gemini-3-pro-image`（高精结构控制，适合角色四格板、16:9 五宫格场景母版）
- **配角 / 道具 / 预演故事板**：`gemini-3.1-flash-image` 或 `gemini-nano-banana-2.1`（出图快、支持多参考图 `--ref` 锁脸）
- **角色对白配音**：`gemini-3.8-flash-tts`（日常批量）、`gemini-2.5-pro-preview-tts`（情绪张力重场戏）
- **背景音乐**：`lyria-3.5`（主力）、`lyria-3-pro-preview`（精修）

---

## 三、推荐单剧项目目录组织

每次新开一部漫剧，建议在 `projects/<剧名>/`（默认已被 `.gitignore` 忽略，避免大媒体文件污染仓库）下统一落盘：

```text
projects/我的第一部漫剧/
├── 00_立项包.md              # 锁凭证台账（过 check_locks.py）
├── 01_剧本与情绪曲线.md       # 分集剧本 + 12 节拍曲线
├── 02_资产提示词与接线单.md    # CHR / SCN / PRP 台账与接线单
├── 03_分镜与七段式投喂稿.md    # 过 gate_check.py + audit_contract.py
├── 04_离线分镜看板.html       # build_board_lite.py 生成，浏览器双击打开
├── assets/                   # Gemini 渲染的锁定角色板 / 场景五宫格 / 道具图
├── storyboard/               # 传入 --ref 渲染的预演故事板图
└── audio/                    # Gemini TTS 台词配音 WAV + Lyria BGM
```

---

## 四、一键联调示例

```bash
# 1. 配置密钥（只做一次）
cp .env.example .env
# 编辑 .env 填入你的 GEMINI_API_KEY，并收紧权限：
chmod 600 .env

# 2. 验证当前 Key 可用的媒体模型
python3 scripts/gemini_media.py models --filter image
python3 scripts/gemini_media.py models --filter tts
python3 scripts/gemini_media.py models --filter lyria

# 3. 跑完资产提示词后，用 Gemini 渲染角色图，再以该图做 --ref 生成分镜预演
python3 scripts/gemini_media.py image \
  --model gemini-3-pro-image \
  --aspect 16:9 \
  --prompt-file projects/demo/prompts/CHR-01.txt \
  -o projects/demo/assets/CHR-01.png

python3 scripts/gemini_media.py image \
  --model gemini-3.1-flash-image \
  --aspect 16:9 \
  --ref projects/demo/assets/CHR-01.png \
  --prompt-file projects/demo/prompts/shot_01.txt \
  -o projects/demo/storyboard/shot_01.png
```
