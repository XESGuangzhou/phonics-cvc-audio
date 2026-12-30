#!/usr/bin/env python3
"""
自动扫描 audio/ 目录并生成 audio-manifest.json（《15天CVC自然拼读训练营》独立音频站）。

支持命名规则（不区分大小写，支持 .mp3 / .m4a / .aac / .ogg / .wav，优先 .mp3）：
  1. 推荐规范命名：day01-1.m4a ~ day15-2.m4a（支持可选第 3 条 day01-3.m4a）
  2. 原始字母命名：a1.m4a ~ o2.m4a（a~o 按顺序对应 Day 01~Day 15）
  3. 词族组合命名：at_an1.m4a、ap_ag2.m4a 等
  数字含义: 1 = 单词和拼读, 2 = 开口说句子, 3 = 单词小火车（可选）
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT / "audio"
MANIFEST_PATH = ROOT / "audio-manifest.json"

EXT_PRIORITY = {".mp3": 1, ".m4a": 2, ".aac": 3, ".ogg": 4, ".wav": 5}

DAYS = [
    {"day": 1,  "key": "day01", "unit": "a", "pattern": "-at / -an",   "aliases": ["day01", "day1", "d01", "d1", "a", "atan", "at_an"]},
    {"day": 2,  "key": "day02", "unit": "a", "pattern": "-ap / -ag",   "aliases": ["day02", "day2", "d02", "d2", "b", "apag", "ap_ag"]},
    {"day": 3,  "key": "day03", "unit": "a", "pattern": "-ad / -am",   "aliases": ["day03", "day3", "d03", "d3", "c", "adam", "ad_am"]},
    {"day": 4,  "key": "day04", "unit": "e", "pattern": "-ed / -en",   "aliases": ["day04", "day4", "d04", "d4", "d", "eden", "ed_en"]},
    {"day": 5,  "key": "day05", "unit": "e", "pattern": "-et / -eg",   "aliases": ["day05", "day5", "d05", "d5", "e", "eteg", "et_eg"]},
    {"day": 6,  "key": "day06", "unit": "e", "pattern": "-ell / -ess", "aliases": ["day06", "day6", "d06", "d6", "f", "elless", "ell_ess"]},
    {"day": 7,  "key": "day07", "unit": "i", "pattern": "-ig / -in",   "aliases": ["day07", "day7", "d07", "d7", "g", "igin", "ig_in"]},
    {"day": 8,  "key": "day08", "unit": "i", "pattern": "-it / -ip",   "aliases": ["day08", "day8", "d08", "d8", "h", "itip", "it_ip"]},
    {"day": 9,  "key": "day09", "unit": "i", "pattern": "-id / -ix",   "aliases": ["day09", "day9", "d09", "d9", "i", "idix", "id_ix"]},
    {"day": 10, "key": "day10", "unit": "o", "pattern": "-og / -ot",   "aliases": ["day10", "d10", "j", "ogot", "og_ot"]},
    {"day": 11, "key": "day11", "unit": "o", "pattern": "-op / -ox",   "aliases": ["day11", "d11", "k", "opox", "op_ox"]},
    {"day": 12, "key": "day12", "unit": "o", "pattern": "-ob / -od",   "aliases": ["day12", "d12", "l", "obod", "ob_od"]},
    {"day": 13, "key": "day13", "unit": "u", "pattern": "-ug / -un",   "aliases": ["day13", "d13", "m", "ugun", "ug_un"]},
    {"day": 14, "key": "day14", "unit": "u", "pattern": "-up / -ut",   "aliases": ["day14", "d14", "n", "uput", "up_ut"]},
    {"day": 15, "key": "day15", "unit": "u", "pattern": "-ub / -um",   "aliases": ["day15", "d15", "o", "ubum", "ub_um"]},
]

ALIAS_TO_KEY = {a: d["key"] for d in DAYS for a in d["aliases"]}


def normalize_stem(stem: str):
    s = stem.strip().lower()
    m = re.match(r"^(.+?)[-_\s]?([123])$", s)
    if not m:
        return None, None
    raw_prefix, slot = m.group(1), m.group(2)
    compact = re.sub(r"[\s\-/]+", "", raw_prefix)
    if compact in ALIAS_TO_KEY:
        return ALIAS_TO_KEY[compact], slot
    no_under = compact.replace("_", "")
    if no_under in ALIAS_TO_KEY:
        return ALIAS_TO_KEY[no_under], slot
    return None, None


def main():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    days_map = {d["key"]: {"1": None, "2": None, "3": None} for d in DAYS}
    chosen_prio = {}
    warnings = []

    for entry in sorted(AUDIO_DIR.iterdir()):
        if not entry.is_file():
            continue
        ext = entry.suffix.lower()
        if ext not in EXT_PRIORITY:
            warnings.append(f"[忽略非音频文件] {entry.name}")
            continue
        key, slot = normalize_stem(entry.stem)
        if not key:
            warnings.append(f"[命名无法识别] {entry.name}")
            continue
        prio = EXT_PRIORITY[ext]
        rel = f"audio/{quote(entry.name)}"
        slot_id = (key, slot)
        if slot_id in chosen_prio:
            if prio < chosen_prio[slot_id]:
                warnings.append(f"[重复槽位，高优先覆盖] {key}-{slot}: {entry.name}")
                days_map[key][slot] = rel
                chosen_prio[slot_id] = prio
            else:
                warnings.append(f"[重复槽位，已跳过] {key}-{slot}: {entry.name}")
        else:
            days_map[key][slot] = rel
            chosen_prio[slot_id] = prio

    manifest = {
        "product": "15天CVC自然拼读训练营",
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "days": days_map,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    filled_core = sum(1 for d in days_map.values() for s in ("1", "2") if d[s])
    filled_opt = sum(1 for d in days_map.values() if d["3"])
    print(f"[OK] 已生成 {MANIFEST_PATH.name}：核心槽位 {filled_core}/30，可选小火车 {filled_opt}/15")
    for w in warnings:
        print(" ", w)
    missing = [f"{d['key']}-{s}" for d in DAYS for s in ("1", "2") if not days_map[d["key"]][s]]
    if missing:
        print("  [缺失核心槽位]", ", ".join(missing))


if __name__ == "__main__":
    main()
