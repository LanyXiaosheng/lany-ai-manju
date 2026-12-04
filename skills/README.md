# Skills 目录说明（AI 漫剧导演套装 + Gemini 桥接技能）

![Rulebooks](https://img.shields.io/badge/规则库-53%20份-00b4d8?style=flat-square)
![Files](https://img.shields.io/badge/文件-168-2ec4b6?style=flat-square)
![QC](https://img.shields.io/badge/机检-C1~C41-ff6b6b?style=flat-square)

本目录包含 12 个同级部署的 Agent Skills：

- `gemini-manju-studio/`：Gemini 多模态漫剧落地桥接技能（连接 `../scripts/gemini_media.py` 实现生图 / 多参考图锁一致性 / TTS 配音 / Lyria 配乐）
- `short-drama-director/`：L0 总控（漫剧老李 V8.2.0-SLIM）
- `sd-decision-engine/`：L1 决策层
- `sd-recon-engine/`、`sd-script-engine/`、`sd-asset-engine/`、`sd-storyboard-engine/`、`sd-combat-engine/`、`sd-xuanhuan-engine/`、`sd-real-engine/`：L2 生产层（7 个引擎）
- `sd-feed-engine/`、`sd-qc-engine/`：L3 交付与质检层

完整使用说明与安装指南见上级目录 [README.md](../README.md)。
