---
name: gemini-manju-studio
description: "Gemini AI 漫剧全链路多模态桥接技能：将 short-drama-director 产出的角色四格板、16:9 场景五宫格、道具图、故事板、台词与 BGM Cue Sheet 落地为真实图片与音频资产（调用 Gemini 生图 / TTS 配音 / Lyria 配乐）。触发场景：用 Gemini 做漫剧、把资产提示词直接生图、给漫剧配音或生成 BGM、把 M0/M1 提示词升级为 M2 本地资产库。"
---

# Gemini AI 漫剧多模态落地桥接（Gemini Manju Studio）

本技能是 `lany-ai-manju` 套装中的**多模态执行桥接层**，与同级 L0 总控 `short-drama-director`（及 10 个 `sd-*-engine` 子技能）配合使用：

- **规则、编剧、锁系统、资产字段、分镜逻辑、七段式投喂与 C1~C41 机检**：100% 严格遵循同级总控 `short-drama-director/SKILL.md` 及各子技能权威，不在本技能重复定义或覆盖任何判据。
- **多模态实体化落地**：在总控产出的提示词通过门禁后，使用仓库内置的 `../../scripts/gemini_media.py` 将提示词落地为本地图片、角色配音和配乐，完成从 `M1 编号占位` 到 `M2 已入库` 的闭环。

---

## 一、标准协作工作流（6 步闭环）

1. **P0 立项与五道锁 + 画风锁**：直接激活 `short-drama-director`，完整弹出全部制作锁让用户逐项确认，写入 `00_立项包.md` 并通过 `check_locks.py`。
2. **P1 剧本与情绪曲线**：由 `sd-script-engine` 产出分集剧本与 12 节拍情绪曲线，执行可拍性与台词拟人化检查。
3. **P2 资产提示词 → Gemini 实图渲染**：
   - 先由 `sd-asset-engine` 产出符合规范的角色四格板 / 八格板、16:9 场景五宫格、关键道具提示词；
   - 随后用 `gemini_media.py image` 逐项出图，保存至剧目目录 `assets/` 下：
     - **主力精修生图**：`gemini-3-pro-image`（推荐用于主角色四格板、核心主场景五宫格）
     - **高速批量出图**：`gemini-3.1-flash-image` 或 `gemini-nano-banana-2.1`（适合配角、道具与故事板预演）
   - 人物入景或出故事板时，通过 `--ref <角色板.png> --ref <场景五宫格.png>` 传入已锁定资产图，锁定人物脸型、服装与场景空间布局。
4. **P3 分镜与故事板图**：由 `sd-storyboard-engine`（文戏）或 `sd-combat-engine` / `sd-xuanhuan-engine` / `sd-real-engine`（打戏）产出分镜，并按需用 `gemini_media.py image --ref ...` 渲染 P4.5 预演故事板图。
5. **P4 投喂封装与声音资产渲染**：
   - 由 `sd-feed-engine` 产出七段式视频投喂稿与《素材接线单》，并运行 `gate_check.py` 与 `audit_contract.py` 直至 FAIL 清零；
   - 角色台词可用 `gemini_media.py tts`（默认 `gemini-3.8-flash-tts`，长对白精修可用 `gemini-2.5-pro-preview-tts`）生成 WAV 配音；
   - 由 `sd-qc-engine` 产出的 BGM Cue Sheet 可用 `gemini_media.py music`（默认 `lyria-3.5`）生成对应段落配乐。
6. **P5 交付与离线看板**：执行 `build_board_lite.py` 生成单文件离线 HTML 看板，连同 `assets/`、`audio/` 与投喂稿统一归档到剧目文件夹。

---

## 二、常用命令速查

假设脚本位于 `<REPO_ROOT>/scripts/gemini_media.py`（先配置好 `GEMINI_API_KEY` 或 `.env`）：

```bash
# 1) 检查可用模型（确认生图 / TTS / Lyria 权限）
python3 scripts/gemini_media.py models --filter image

# 2) 生成角色四格板（16:9）
python3 scripts/gemini_media.py image \
  --model gemini-3-pro-image \
  --aspect 16:9 \
  --prompt-file projects/demo/prompts/CHR-01.txt \
  -o projects/demo/assets/CHR-01_四格板.png

# 3) 基于已锁定角色与场景参考图，渲染预演故事板
python3 scripts/gemini_media.py image \
  --model gemini-3.1-flash-image \
  --aspect 16:9 \
  --ref projects/demo/assets/CHR-01_四格板.png \
  --ref projects/demo/assets/SCN-01_五宫格.png \
  --prompt-file projects/demo/prompts/U01_previs.txt \
  -o projects/demo/storyboard/U01_previs.png

# 4) 生成角色台词配音（WAV）
python3 scripts/gemini_media.py tts \
  --model gemini-3.8-flash-tts \
  --voice Kore \
  --prompt "用压低声音、带着克制怒意的语气念出：这笔账，我等了三年。" \
  -o projects/demo/audio/U01_CHR01.wav

# 5) 生成场景背景音乐（BGM）
python3 scripts/gemini_media.py music \
  --model lyria-3.5 \
  --prompt "紧张压抑的新中式悬疑配乐，古筝低音拨弦配低频大提琴铺底，90 BPM，无 vocals" \
  -o projects/demo/audio/BGM_01_悬疑对峙.wav
```

---

## 三、安全与工程红线

1. **绝不提交密钥**：API Key 仅保存在本地 `.env`（`chmod 600`）或环境变量中，严禁写入剧本文档、提示词文件或 Git 仓库。
2. **绝不绕过总控门禁**：即使使用 Gemini 直接生图，仍必须先完成 `short-drama-director` 的前置锁与资产字段提取，禁止直接拿一句模糊描述盲抽图片导致跨镜漂移。
3. **如实声明素材形态**：未执行生图落盘前声明 `M1`；出图并由用户确认归档到剧目 `assets/` 后，才将接线单状态升级为 `M2`。
