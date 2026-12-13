#!/usr/bin/env python3
"""
SRT 字幕清理工具（零依賴）— 影音自動化流程的一環。

做什麼：
  1. 移除 HTML 標籤（<i>、<font> 等）
  2. 合併連續重複字幕（自動字幕常見問題）
  3. 修正時間重疊（下一句開始早於上一句結束）
  4. 重新編號、輸出乾淨 SRT + 統計報告

用法：python srt_cleaner.py input.srt -o output.srt
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

TIME_RE = re.compile(
    r"(\d{2}):(\d{2}):(\d{2}),(\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2}),(\d{3})"
)
TAG_RE = re.compile(r"<[^>]+>")


@dataclass
class Cue:
    start: float
    end: float
    text: str


def parse_time(h, m, s, ms) -> float:
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def fmt_time(t: float) -> str:
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}"


def parse_srt(text: str) -> list[Cue]:
    cues = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        m = next((TIME_RE.search(ln) for ln in lines if TIME_RE.search(ln)), None)
        if not m:
            continue
        body = " ".join(ln for ln in lines if not TIME_RE.search(ln) and not ln.isdigit())
        cues.append(Cue(parse_time(*m.groups()[:4]), parse_time(*m.groups()[4:]), body))
    return cues


def clean(cues: list[Cue]) -> tuple[list[Cue], dict]:
    stats = {"input": len(cues), "tags_removed": 0, "merged": 0, "overlaps_fixed": 0}
    out: list[Cue] = []
    for cue in cues:
        text = TAG_RE.sub("", cue.text).strip()
        if text != cue.text:
            stats["tags_removed"] += 1
        if not text:
            continue
        if out and out[-1].text == text:  # 連續重複 → 合併延長時間
            out[-1].end = max(out[-1].end, cue.end)
            stats["merged"] += 1
            continue
        out.append(Cue(cue.start, cue.end, text))
    for prev, cur in zip(out, out[1:]):
        if cur.start < prev.end:
            prev.end = cur.start
            stats["overlaps_fixed"] += 1
    stats["output"] = len(out)
    return out, stats


def render(cues: list[Cue]) -> str:
    return "\n\n".join(
        f"{i}\n{fmt_time(c.start)} --> {fmt_time(c.end)}\n{c.text}"
        for i, c in enumerate(cues, 1)
    ) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="SRT 字幕清理")
    ap.add_argument("input")
    ap.add_argument("-o", "--output", default="cleaned.srt")
    args = ap.parse_args()
    cues, stats = clean(parse_srt(Path(args.input).read_text(encoding="utf-8-sig")))
    Path(args.output).write_text(render(cues), encoding="utf-8")
    print(f"完成：{stats} → {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
