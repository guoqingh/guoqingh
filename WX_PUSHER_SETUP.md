# WxPusher + 三模式完整部署（北京时间）

## 你关心的两个点

1. 你用的是 WxPusher，UID 已写入配置。
2. WxPusher 本身不能“选择方案几”，这个功能放在我们自己的调度层做（已支持）。

## 已内置你的 UID

- `UID_KeD6vd37l9LAylyHmp4LKOSVO3oT`

你只需要把每个 `configs_mode*.json` 里的 `app_token` 改成你自己的 WxPusher AppToken。

## 一次性部署步骤（云服务器）

```bash
# 1) 进入项目
cd /workspace/guoqingh

# 2) 测试模式1能启动（北京时间）
python3 reminder_runner.py --config configs_mode1.json
```

## 方案切换（重点）

你可以随时切换模式，不用改 WxPusher：

```bash
python3 switch_mode.py mode1
python3 switch_mode.py mode2
python3 switch_mode.py mode3
```

然后启动统一入口：

```bash
./start_active_mode.sh
```

这个入口会自动读取 `active_mode.json`，用当前选中的模式运行。

## systemd 常驻（推荐）

`/etc/systemd/system/reminder.service`

```ini
[Unit]
Description=Reminder Push Service (WxPusher)
After=network.target

[Service]
Type=simple
WorkingDirectory=/workspace/guoqingh
ExecStart=/workspace/guoqingh/start_active_mode.sh
Restart=always
RestartSec=5
User=root

[Install]
WantedBy=multi-user.target
```

启动：

```bash
sudo systemctl daemon-reload
sudo systemctl enable reminder
sudo systemctl restart reminder
sudo systemctl status reminder
```

看日志：

```bash
journalctl -u reminder -f
```

## 北京时间说明

程序使用固定北京时间（UTC+8）计算触发时间，不依赖服务器时区。
