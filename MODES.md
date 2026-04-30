# 三种模式怎么用（对应你发的三张图）

你说得对：**三张图就是三种模式**。这次我把“模式切换”做成了可直接运行的配置文件。

## 文件对应关系

- `configs_mode1.json` → 模式1
- `configs_mode2.json` → 模式2
- `configs_mode3.json` → 模式3

> 你后续只需要维护这三个文件，不用每次改代码。

## 启动命令（选择其一）

```bash
python3 reminder_runner.py --config configs_mode1.json
python3 reminder_runner.py --config configs_mode2.json
python3 reminder_runner.py --config configs_mode3.json
```

## systemd 切换模式

如果你已经用了 systemd 服务，只改一行 `ExecStart`：

```ini
ExecStart=/usr/bin/python3 /path/to/repo/reminder_runner.py --config /path/to/repo/configs_mode2.json
```

改完执行：

```bash
sudo systemctl daemon-reload
sudo systemctl restart reminder
sudo systemctl status reminder
```

## 每个模式内可改的内容

1. `schedules`：提醒时间点（按你的表格继续增删）。
2. `channels`：推送到微信、钉钉或双通道。
3. `mode`：仅用于标识当前模式名称，方便日志识别。

## 强烈建议

- 三个模式的 `sendkey/webhook` 保持一致，避免切换模式后漏推送。
- 每次改模式后先本地跑 2~3 分钟观察日志，再切后台常驻。
