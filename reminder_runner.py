#!/usr/bin/env python3
"""Simple scheduled reminder push runner.

Supports:
- WxPusher (recommended for personal WeChat delivery)
- Server酱 (wechat)
- DingTalk webhook

Usage:
  python3 reminder_runner.py --config reminder_config.json
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request


BJ_TZ = dt.timezone(dt.timedelta(hours=8), name="Asia/Shanghai")


def post_json(url: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:  # nosec B310
        raw = resp.read().decode("utf-8", errors="ignore")
        if resp.status >= 300:
            raise RuntimeError(f"HTTP {resp.status}: {raw}")
    if not raw:
        return {}
    return json.loads(raw)


def send_wxpusher(app_token: str, uid: str, content: str, summary: str) -> None:
    payload = {
        "appToken": app_token,
        "content": content,
        "summary": summary,
        "contentType": 1,
        "uids": [uid],
    }
    data = post_json("https://wxpusher.zjiecode.com/api/send/message", payload)
    if data.get("code") != 1000:
        raise RuntimeError(f"WxPusher推送失败: {data}")


def send_serverchan(sendkey: str, title: str, desp: str) -> None:
    url = f"https://sctapi.ftqq.com/{sendkey}.send"
    payload = urllib.parse.urlencode({"title": title, "desp": desp}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, method="POST")
    with urllib.request.urlopen(req, timeout=10) as resp:  # nosec B310
        if resp.status >= 300:
            raise RuntimeError(f"Server酱推送失败: HTTP {resp.status}")


def send_dingtalk(webhook: str, content: str) -> None:
    data = json.dumps({"msgtype": "text", "text": {"content": content}}).encode("utf-8")
    req = urllib.request.Request(
        webhook,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:  # nosec B310
        if resp.status >= 300:
            raise RuntimeError(f"钉钉推送失败: HTTP {resp.status}")


def load_config(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def send_message(cfg: dict, channels: list[str], text: str) -> None:
    for channel in channels:
        if channel == "wxpusher":
            app_token = cfg["channels"]["wxpusher"]["app_token"]
            uid = cfg["channels"]["wxpusher"]["uid"]
            send_wxpusher(app_token, uid, text, "浇水提醒")
        elif channel == "wechat":
            sendkey = cfg["channels"]["wechat"]["sendkey"]
            send_serverchan(sendkey, "浇水提醒", text)
        elif channel == "dingtalk":
            webhook = cfg["channels"]["dingtalk"]["webhook"]
            send_dingtalk(webhook, text)
        else:
            raise ValueError(f"未知渠道: {channel}")


def run_forever(cfg: dict) -> None:
    last_sent_key = ""
    print(f"[INFO] reminder runner started | mode={cfg.get('mode', 'default')}")
    while True:
        now = dt.datetime.now(BJ_TZ)
        hhmm = now.strftime("%H:%M")
        today = now.strftime("%Y-%m-%d")
        for item in cfg["schedules"]:
            if item["time"] != hhmm:
                continue
            dedupe_key = f"{today}|{item['name']}|{hhmm}"
            if dedupe_key == last_sent_key:
                continue
            text = f"[提醒] {item['name']} {hhmm} (北京时间)"
            send_message(cfg, item["channels"], text)
            print(f"[SENT] {dedupe_key}")
            last_sent_key = dedupe_key
        time.sleep(30)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True, help="json config path")
    args = parser.parse_args()

    path = pathlib.Path(args.config)
    if not path.exists():
        print(f"配置文件不存在: {path}", file=sys.stderr)
        return 1

    cfg = load_config(path)
    run_forever(cfg)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
