# 上游来源与协议清单（Upstream Attribution）

同步日期：`2026-12-04`

## 已收录的上游开源 Skill 仓库

| # | 仓库 | 版本 | Commit SHA | 协议 | 收录技能数 |
| :-: | :--- | :--- | :--- | :--- | :-: |
| 1 | [lixiaoxiao9888-create/manju-laoli-skill](https://github.com/lixiaoxiao9888-create/manju-laoli-skill) | `V8.2.0-SLIM` | `5b7befe9d5ecde9ee4e624adf4456d4fe89aca2f` | MIT | 11 |

### 收录的 11 个上游技能明细

- **L0 总控**：`short-drama-director`（含 53 份专业规则库、style-bible 画风锁知识库与机检脚本全家桶）
- **L1 决策层**：`sd-decision-engine`
- **L2 生产层**：`sd-recon-engine`、`sd-script-engine`、`sd-asset-engine`、`sd-storyboard-engine`、`sd-combat-engine`、`sd-xuanhuan-engine`、`sd-real-engine`
- **L3 交付层**：`sd-feed-engine`、`sd-qc-engine`

## 本仓库新增的原创封装（MIT License）

- `plugin.json`：Antigravity 一键插件清单
- `skills/gemini-manju-studio/SKILL.md`：Gemini 多模态漫剧落地桥接技能（连接漫剧导演规范与 Gemini 生图/配音/配乐 CLI）
- `scripts/gemini_media.py`：零第三方依赖的 Gemini 多模态调用 CLI（支持生图、多参考图锁一致性、TTS 配音与 Lyria 配乐）
- `scripts/install.sh` / `scripts/run_checks.sh`：多端一键安装脚本与自检入口
- `docs/gemini-manju-workflow.md`：Gemini AI 漫剧全链路实战手册
