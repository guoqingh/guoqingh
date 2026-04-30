#!/usr/bin/env python3
import json
import sys
from pathlib import Path

ALLOWED = {"mode1": "configs_mode1.json", "mode2": "configs_mode2.json", "mode3": "configs_mode3.json"}

if len(sys.argv) != 2 or sys.argv[1] not in ALLOWED:
    print("用法: python3 switch_mode.py mode1|mode2|mode3")
    raise SystemExit(1)

mode = sys.argv[1]
Path("active_mode.json").write_text(
    json.dumps({"active_config": ALLOWED[mode]}, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
print(f"已切换到 {mode} -> {ALLOWED[mode]}")
