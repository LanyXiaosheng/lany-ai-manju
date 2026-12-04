#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gemini 多模态漫剧生产 CLI（零第三方依赖，仅使用 Python 标准库）

支持能力：
  - models : 探活并列出当前 API Key 可用的文本 / 生图 / TTS 配音 / Lyria 配乐模型
  - text   : 调用 Gemini 文本模型（剧本润色、分镜辅助、结构化提取）
  - image  : 调用 Gemini 生图模型（角色四格板、16:9 场景五宫格、道具图、故事板；支持多张参考图锁一致性）
  - tts    : 调用 Gemini TTS 模型将角色台词合成为 WAV 配音文件
  - music  : 调用 Lyria 模型按 BGM Cue Sheet 生成背景音乐

密钥读取优先级（严禁将真实密钥提交到 Git）：
  1. 环境变量 GEMINI_API_KEY / GOOGLE_API_KEY
  2. --env-file 指定的文件
  3. 当前目录 ./.env
  4. 仓库根目录 <repo>/.env
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import re
import struct
import sys
import urllib.error
import urllib.request
from pathlib import Path

API_BASE = "https://generativelanguage.googleapis.com/v1beta"
REPO_ROOT = Path(__file__).resolve().parent.parent


def load_env_file(path: Path) -> dict:
    values = {}
    if not path.is_file():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and v:
            values[k] = v
    return values


def resolve_api_key(env_file: str | None = None) -> str:
    for var in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        val = os.environ.get(var, "").strip()
        if val:
            return val

    candidates = []
    if env_file:
        candidates.append(Path(env_file).expanduser())
    candidates.append(Path.cwd() / ".env")
    candidates.append(REPO_ROOT / ".env")

    for path in candidates:
        parsed = load_env_file(path)
        for var in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
            if parsed.get(var):
                return parsed[var]

    raise SystemExit(
        "[ERROR] 未找到 GEMINI_API_KEY。\n"
        "请设置环境变量 `export GEMINI_API_KEY=...`，或复制 `.env.example` 为 `.env` 后填入你的密钥。"
    )


def api_request(method: str, path: str, api_key: str, payload: dict | None = None, timeout: int = 180) -> dict:
    url = f"{API_BASE}/{path.lstrip('/')}"
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    headers = {
        "X-goog-api-key": api_key,
    }
    if data is not None:
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise SystemExit(f"[HTTP {e.code}] 请求失败：{body[:1200]}")
    except urllib.error.URLError as e:
        raise SystemExit(f"[NETWORK ERROR] 无法连接 Gemini API：{e.reason}")


def read_prompt(prompt: str | None, prompt_file: str | None) -> str:
    if prompt_file:
        return Path(prompt_file).read_text(encoding="utf-8").strip()
    if prompt:
        return prompt.strip()
    raise SystemExit("[ERROR] 请通过 --prompt 或 --prompt-file 提供提示词。")


def pcm_to_wav(pcm_bytes: bytes, sample_rate: int = 24000, channels: int = 1, sample_width: int = 2) -> bytes:
    byte_rate = sample_rate * channels * sample_width
    block_align = channels * sample_width
    data_size = len(pcm_bytes)
    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF",
        36 + data_size,
        b"WAVE",
        b"fmt ",
        16,
        1,
        channels,
        sample_rate,
        byte_rate,
        block_align,
        sample_width * 8,
        b"data",
        data_size,
    )
    return header + pcm_bytes


def parse_pcm_rate(mime_type: str, default: int = 24000) -> int:
    m = re.search(r"rate=(\d+)", mime_type or "")
    return int(m.group(1)) if m else default


def ext_from_mime(mime_type: str, fallback: str) -> str:
    base = (mime_type or "").split(";")[0].strip().lower()
    mapping = {
        "image/png": ".png",
        "image/jpeg": ".jpg",
        "image/webp": ".webp",
        "audio/wav": ".wav",
        "audio/x-wav": ".wav",
        "audio/mpeg": ".mp3",
        "audio/mp3": ".mp3",
        "audio/ogg": ".ogg",
        "audio/l16": ".wav",
        "audio/pcm": ".wav",
    }
    return mapping.get(base, fallback)


def cmd_models(args, api_key: str) -> None:
    res = api_request("GET", "models?pageSize=100", api_key)
    models = res.get("models", [])
    kw = (args.filter or "").lower()
    shown = 0
    for m in models:
        name = m.get("name", "")
        methods = ",".join(m.get("supportedGenerationMethods") or [])
        if kw and kw not in name.lower() and kw not in methods.lower():
            continue
        print(f"{name} | {methods}")
        shown += 1
    print(f"\n共匹配 {shown} 个模型。")


def cmd_text(args, api_key: str) -> None:
    prompt = read_prompt(args.prompt, args.prompt_file)
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    if args.system:
        payload["systemInstruction"] = {"parts": [{"text": args.system}]}

    res = api_request("POST", f"models/{args.model}:generateContent", api_key, payload)
    texts = []
    for cand in res.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            if "text" in part:
                texts.append(part["text"])
    output = "\n".join(texts).strip()
    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output + "\n", encoding="utf-8")
        print(f"[OK] 已写入文本到 {out_path}")
    else:
        print(output)


def cmd_image(args, api_key: str) -> None:
    prompt = read_prompt(args.prompt, args.prompt_file)
    parts = []
    for ref_path in args.ref or []:
        p = Path(ref_path)
        if not p.is_file():
            raise SystemExit(f"[ERROR] 参考图不存在：{p}")
        mime, _ = mimetypes.guess_type(str(p))
        mime = mime or "image/png"
        b64 = base64.b64encode(p.read_bytes()).decode("ascii")
        parts.append({"inlineData": {"mimeType": mime, "data": b64}})

    if args.aspect:
        prompt = f"[画幅要求：{args.aspect}]\n{prompt}"
    parts.append({"text": prompt})

    generation_config: dict = {"responseModalities": ["TEXT", "IMAGE"]}
    if args.aspect:
        generation_config["imageConfig"] = {"aspectRatio": args.aspect}

    payload = {
        "contents": [{"parts": parts}],
        "generationConfig": generation_config,
    }
    res = api_request("POST", f"models/{args.model}:generateContent", api_key, payload, timeout=240)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    saved = []
    notes = []
    idx = 0
    for cand in res.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            if "text" in part and part["text"].strip():
                notes.append(part["text"].strip())
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                mime = inline.get("mimeType") or inline.get("mime_type") or "image/png"
                raw = base64.b64decode(inline["data"])
                ext = ext_from_mime(mime, ".png")
                target = out_path if idx == 0 else out_path.with_name(f"{out_path.stem}_{idx}{ext}")
                if idx == 0 and not target.suffix:
                    target = target.with_suffix(ext)
                target.write_bytes(raw)
                saved.append(str(target))
                idx += 1

    if not saved:
        raise SystemExit(f"[ERROR] 响应中未包含图片数据。模型返回：{json.dumps(res, ensure_ascii=False)[:1000]}")

    for path in saved:
        print(f"[OK] 图片已保存：{path}")
    if notes:
        print("\n[模型备注]\n" + "\n".join(notes))


def cmd_tts(args, api_key: str) -> None:
    text = read_prompt(args.prompt, args.prompt_file)
    payload = {
        "contents": [{"parts": [{"text": text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {
                        "voiceName": args.voice,
                    }
                }
            },
        },
    }
    res = api_request("POST", f"models/{args.model}:generateContent", api_key, payload, timeout=240)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    for cand in res.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                mime = (inline.get("mimeType") or inline.get("mime_type") or "audio/L16;rate=24000").lower()
                raw = base64.b64decode(inline["data"])
                if "l16" in mime or "pcm" in mime:
                    raw = pcm_to_wav(raw, sample_rate=parse_pcm_rate(mime, 24000))
                out_path.write_bytes(raw)
                print(f"[OK] 配音已保存：{out_path} ({mime})")
                return

    raise SystemExit(f"[ERROR] 响应中未包含音频数据。模型返回：{json.dumps(res, ensure_ascii=False)[:1000]}")


def cmd_music(args, api_key: str) -> None:
    prompt = read_prompt(args.prompt, args.prompt_file)
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
        },
    }
    res = api_request("POST", f"models/{args.model}:generateContent", api_key, payload, timeout=240)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    for cand in res.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                mime = (inline.get("mimeType") or inline.get("mime_type") or "audio/wav").lower()
                raw = base64.b64decode(inline["data"])
                if "l16" in mime or "pcm" in mime:
                    raw = pcm_to_wav(raw, sample_rate=parse_pcm_rate(mime, 48000), channels=2)
                out_path.write_bytes(raw)
                print(f"[OK] 配乐已保存：{out_path} ({mime})")
                return

    raise SystemExit(f"[ERROR] 响应中未包含音乐数据。模型返回：{json.dumps(res, ensure_ascii=False)[:1000]}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Gemini 多模态漫剧生产 CLI（文本 / 资产出图 / 配音 TTS / Lyria 配乐）"
    )
    parser.add_argument("--env-file", help="指定 .env 文件路径（默认依次查找环境变量、./.env、仓库根 .env）")
    sub = parser.add_subparsers(dest="command", required=True)

    p_models = sub.add_parser("models", help="列出当前 Key 可用的模型")
    p_models.add_argument("--filter", help="按关键字过滤，例如 image / tts / lyria / gemini-4")

    p_text = sub.add_parser("text", help="调用 Gemini 文本模型")
    p_text.add_argument("--model", default="gemini-flash-latest", help="模型名称（默认 gemini-flash-latest）")
    p_text.add_argument("--prompt", help="提示词正文")
    p_text.add_argument("--prompt-file", help="从文件读取提示词")
    p_text.add_argument("--system", help="可选 System Instruction")
    p_text.add_argument("-o", "--output", help="将输出写入文件")

    p_img = sub.add_parser("image", help="调用 Gemini 生图模型生成角色板 / 五宫格场景 / 故事板")
    p_img.add_argument("--model", default="gemini-3-pro-image", help="生图模型（默认 gemini-3-pro-image）")
    p_img.add_argument("--prompt", help="生图提示词")
    p_img.add_argument("--prompt-file", help="从文件读取生图提示词")
    p_img.add_argument("--ref", action="append", help="参考图路径（可重复传入多张以保持角色/场景一致性）")
    p_img.add_argument("--aspect", help="画幅比例，例如 16:9 / 9:16 / 3:2 / 1:1")
    p_img.add_argument("-o", "--output", required=True, help="输出图片路径")

    p_tts = sub.add_parser("tts", help="调用 Gemini TTS 模型生成角色配音 WAV")
    p_tts.add_argument("--model", default="gemini-3.8-flash-tts", help="TTS 模型（默认 gemini-3.8-flash-tts）")
    p_tts.add_argument("--voice", default="Kore", help="预设音色名（如 Kore / Puck / Aoede / Charon / Fenrir）")
    p_tts.add_argument("--prompt", help="带表演语气说明的台词文本")
    p_tts.add_argument("--prompt-file", help="从文件读取台词文本")
    p_tts.add_argument("-o", "--output", required=True, help="输出 WAV 路径")

    p_music = sub.add_parser("music", help="调用 Lyria 模型生成漫剧 BGM")
    p_music.add_argument("--model", default="lyria-3.5", help="音乐模型（默认 lyria-3.5）")
    p_music.add_argument("--prompt", help="BGM 风格、配器与情绪提示词")
    p_music.add_argument("--prompt-file", help="从文件读取 BGM 提示词")
    p_music.add_argument("-o", "--output", required=True, help="输出音频路径")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    api_key = resolve_api_key(args.env_file)

    dispatch = {
        "models": cmd_models,
        "text": cmd_text,
        "image": cmd_image,
        "tts": cmd_tts,
        "music": cmd_music,
    }
    dispatch[args.command](args, api_key)
    return 0


if __name__ == "__main__":
    sys.exit(main())
