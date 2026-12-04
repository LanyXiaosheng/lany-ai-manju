# Lany AI Manju — AI 漫剧全流程导演技能包与 Gemini 多模态工具链

面向 **Antigravity / Gemini / Claude Code / Codex** 的一站式 AI 短剧 / 漫剧工业化生产套件：整合开源高星 **[漫剧老李 V8.2.0-SLIM](https://github.com/lixiaoxiao9888-create/manju-laoli-skill)** 全流程导演系统（1 总控 + 10 子技能 · 53 份规则库 · C1~C41 机检）与 **Gemini 多模态生产工具链**（生图 / 多参考图一致锁脸 / TTS 角色配音 / Lyria 配乐），打通从「一句话创意 → 剧本 → 资产锁定与出图 → 分镜 → 配音配乐 → Seedance 投喂稿与离线看板」的完整闭环。

---

## 一、12 个内置技能总览

| 层级 | 技能名称 | 来源 | 核心职责 |
| :-: | :--- | :--- | :--- |
| **Bridge** | `gemini-manju-studio` | 原创桥接 | 将总控产出的提示词与 Cue Sheet 对接 `scripts/gemini_media.py`，实现资产出图、多图锁一致性、TTS 配音与 Lyria 配乐（M1 → M2 闭环） |
| **L0 总控** | `short-drama-director` | 漫剧老李 V8.2.0-SLIM | 总控路由 · 五道前置锁 + 画风锁 · 53 份规则库（含 style-bible 8 份）· 七段式契约 · C1~C41 机检脚本 |
| **L1 决策** | `sd-decision-engine` | 漫剧老李 V8.2.0-SLIM | 情境映射 E01~E15 + 80/15/5 权重 + 情绪锚点表 + 构图雷区白名单 |
| **L2 生产** | `sd-recon-engine` | 漫剧老李 V8.2.0-SLIM | 素材采风与对标爆款情报卡 |
| **L2 生产** | `sd-script-engine` | 漫剧老李 V8.2.0-SLIM | 六阶段编剧链 + 五席圆桌审核 + 台词七维诊断与拟人化引擎 |
| **L2 生产** | `sd-asset-engine` | 漫剧老李 V8.2.0-SLIM | Asset-First 资产锁定：角色四格/八格板、16:9 场景五宫格、道具单实例锁 |
| **L2 生产** | `sd-storyboard-engine` | 漫剧老李 V8.2.0-SLIM | 文戏分镜、故事板图与剧情推演宫格 |
| **L2 生产** | `sd-combat-engine` | 漫剧老李 V8.2.0-SLIM | 通用打戏分镜（F1~F7 七层打斗架构 + 摄影机行为锁） |
| **L2 生产** | `sd-xuanhuan-engine` | 漫剧老李 V8.2.0-SLIM | 玄幻仙侠打戏（法武合一招式库与收束闭环） |
| **L2 生产** | `sd-real-engine` | 漫剧老李 V8.2.0-SLIM | 真人写实打戏（R1 克制档 + 11 环动力链 + 多人调度） |
| **L3 交付** | `sd-feed-engine` | 漫剧老李 V8.2.0-SLIM | 七段式投喂封装 + 投喂闸门 G1~G8 + 《素材接线单》 |
| **L3 交付** | `sd-qc-engine` | 漫剧老李 V8.2.0-SLIM | 成片质检、连续性台账、剪辑转场、声音设计与 BGM Cue Sheet |

---

## 二、仓库目录结构

```text
lany-ai-manju/
├── plugin.json                     # Antigravity 插件清单（一键整体开关 12 个技能）
├── README.md                       # 项目说明与快速上手
├── UPSTREAM.md                     # 上游开源溯源、Commit SHA 与协议清单
├── LICENSE                         # MIT License
├── .env.example                    # Gemini API Key 环境变量模板（绝不含真实密钥）
├── docs/
│   └── gemini-manju-workflow.md    # Gemini 全链路 AI 漫剧实战手册
├── projects/                       # 本地剧目产出默认归档目录（已被 .gitignore 忽略）
├── scripts/
│   ├── install.sh                  # 一键安装到 Antigravity / Claude Code / Codex
│   ├── run_checks.sh               # 一键校验 Gemini CLI 语法与漫剧套装内置自检
│   └── gemini_media.py             # 零第三方依赖 Gemini 多模态 CLI（生图 / TTS / Lyria / 探活）
└── skills/                         # 12 个即装即用的 Agent Skills（11 个同级导演套装 + 1 个 Gemini 桥接）
    ├── gemini-manju-studio/
    ├── short-drama-director/
    ├── sd-decision-engine/
    ├── sd-recon-engine/
    ├── sd-script-engine/
    ├── sd-asset-engine/
    ├── sd-storyboard-engine/
    ├── sd-combat-engine/
    ├── sd-xuanhuan-engine/
    ├── sd-real-engine/
    ├── sd-feed-engine/
    ├── sd-qc-engine/
    ├── run_all_checks.py
    └── run_stage.py
```

---

## 三、快速安装（Antigravity / Claude Code / Codex）

克隆仓库后运行内置安装脚本：

```bash
git clone https://github.com/LanyXiaosheng/lany-ai-manju.git
cd lany-ai-manju
./scripts/install.sh
```

脚本默认自动配置三端（幂等安全，不覆盖已有同名非软链目录）：

| 客户端 | 安装位置 | 生效方式 |
| :--- | :--- | :--- |
| **Antigravity** | `~/.gemini/config/plugins/lany-ai-manju`（插件软链） | 自动加载全部 12 个技能，可在 Customizations 页面一键整体开关 |
| **Claude Code** | `~/.claude/skills/<skill>`（软链到 `skills/*`） | 新开会话即可通过 `/short-drama-director` 或自然语言触发 |
| **Codex** | `~/.codex/skills/<skill>`（软链到 `skills/*`） | 对话中通过 `$short-drama-director` 或自然语言触发 |

按需仅安装指定客户端：

```bash
./scripts/install.sh --antigravity   # 仅安装为 Antigravity 插件
./scripts/install.sh --claude        # 仅链接到 Claude Code
./scripts/install.sh --codex         # 仅链接到 Codex
./scripts/install.sh --agents        # 额外链接到 ~/.agents/skills
```

---

## 四、配置 Gemini API 并运行多模态工具链

`scripts/gemini_media.py` 仅使用 Python 3 标准库，无需安装任何第三方依赖。

### 1. 配置本地密钥（不入库）

```bash
cp .env.example .env
# 编辑 .env，将 GEMINI_API_KEY 替换为你的真实密钥
chmod 600 .env
```

### 2. 常用命令

```bash
# 查看当前 Key 开通的生图 / 配音 / 配乐模型
python3 scripts/gemini_media.py models --filter image
python3 scripts/gemini_media.py models --filter tts
python3 scripts/gemini_media.py models --filter lyria

# 生成角色四格板（16:9）
python3 scripts/gemini_media.py image \
  --model gemini-3-pro-image \
  --aspect 16:9 \
  --prompt-file projects/demo/prompts/CHR-01.txt \
  -o projects/demo/assets/CHR-01.png

# 传入角色与场景参考图，渲染一致性的分镜预演图
python3 scripts/gemini_media.py image \
  --model gemini-3.1-flash-image \
  --aspect 16:9 \
  --ref projects/demo/assets/CHR-01.png \
  --ref projects/demo/assets/SCN-01.png \
  --prompt-file projects/demo/prompts/U01.txt \
  -o projects/demo/storyboard/U01.png

# 生成角色配音 WAV
python3 scripts/gemini_media.py tts \
  --model gemini-3.8-flash-tts \
  --voice Kore \
  --prompt "压低声音、冷笑一声说道：这一局，从头到尾都是我设的局。" \
  -o projects/demo/audio/U01_CHR01.wav

# 生成场景背景音乐（BGM）
python3 scripts/gemini_media.py music \
  --model lyria-3.5 \
  --prompt "紧张压抑的新中式悬疑配乐，低音古筝拨弦配合大提琴铺底，90 BPM，无 vocals" \
  -o projects/demo/audio/BGM_01.wav
```

完整 6 步漫剧落地流程与推荐目录结构，见 [docs/gemini-manju-workflow.md](./docs/gemini-manju-workflow.md)。

---

## 五、质量校验脚本

```bash
# 运行脚本语法检查 + 漫剧套装内置全流程自检
./scripts/run_checks.sh

# 出稿质检（投喂闸门 + C1~C41 机检）
python3 skills/sd-feed-engine/scripts/gate_check.py <稿件>.md --model 2.5 --aspect 16:9

# 契约核销与离线分镜看板编译
python3 skills/short-drama-director/scripts/audit_contract.py <稿件>.md
python3 skills/short-drama-director/scripts/build_board_lite.py <项目>.md
```

---

## 六、开源致谢与协议

- 本仓库中的插件清单、Gemini 多模态脚本、`gemini-manju-studio` 桥接技能与文档采用 **MIT License**。
- `skills/` 中收录的漫剧老李导演套装（1 总控 + 10 子技能）源自 [lixiaoxiao9888-create/manju-laoli-skill](https://github.com/lixiaoxiao9888-create/manju-laoli-skill)（MIT License）。完整 Commit 溯源见 [UPSTREAM.md](./UPSTREAM.md)。
