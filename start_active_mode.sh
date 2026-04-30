#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
ACTIVE_CONFIG=$(python3 - <<'PY'
import json
from pathlib import Path
p=Path('active_mode.json')
d=json.loads(p.read_text(encoding='utf-8'))
print(d['active_config'])
PY
)
exec python3 "$ROOT_DIR/reminder_runner.py" --config "$ROOT_DIR/$ACTIVE_CONFIG"
