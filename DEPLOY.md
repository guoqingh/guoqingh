# 如何使用和部署（微信/钉钉提醒）

## 1. 准备

- 安装 Python 3.9+
- 准备至少一个推送渠道：
  - 微信：Server酱 SendKey
  - 钉钉：群机器人 Webhook

## 2. 配置

```bash
cp reminder_config.example.json reminder_config.json
```

编辑 `reminder_config.json`：
- `schedules`：你的提醒时间（24小时制）
- `channels.wechat.sendkey`：填你的 SendKey
- `channels.dingtalk.webhook`：填你的 webhook（不用就保留占位）

## 3. 本地启动

```bash
python3 reminder_runner.py --config reminder_config.json
```

运行后会常驻，每 30 秒检查一次当前时间，命中后自动推送。

## 4. 后台部署（Linux systemd）

创建服务文件：

```ini
# /etc/systemd/system/reminder.service
[Unit]
Description=Reminder Push Service
After=network.target

[Service]
Type=simple
WorkingDirectory=/path/to/repo
ExecStart=/usr/bin/python3 /path/to/repo/reminder_runner.py --config /path/to/repo/reminder_config.json
Restart=always
RestartSec=5
User=YOUR_USER

[Install]
WantedBy=multi-user.target
```

启动：

```bash
sudo systemctl daemon-reload
sudo systemctl enable reminder
sudo systemctl start reminder
sudo systemctl status reminder
```

查看日志：

```bash
journalctl -u reminder -f
```

## 5. 方案切换

- 只微信：`channels` 用 `["wechat"]`
- 只钉钉：`channels` 用 `["dingtalk"]`
- 双通道：`channels` 用 `["wechat", "dingtalk"]`

## 6. 按你的表格录入

把每一行“第X次浇水”的时间填入 `schedules` 即可。例如：

```json
{"name": "第一次浇水", "time": "05:44", "channels": ["wechat"]}
```

如果你有“种植16小时 / 32小时 / 8小时”不同模板，建议拆成多个 config：
- `config_16h.json`
- `config_32h.json`
- `config_8h.json`

启动时用不同参数切换：

```bash
python3 reminder_runner.py --config config_16h.json
```

## 7. 三张图=三种模式（重点）

你有三张图，就对应三个配置文件：
- `configs_mode1.json`
- `configs_mode2.json`
- `configs_mode3.json`

运行时通过 `--config` 选择模式：

```bash
python3 reminder_runner.py --config configs_mode1.json
```

切模式只要换文件名，不需要改代码。
