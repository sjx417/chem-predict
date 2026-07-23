# Chem-Predict：边缘化学预测 API 部署实践

> 在 Linux 虚拟机（Ubuntu 22.04）上完成 Python Flask API → systemd 服务化 → 日志监控 → 打包备份的完整部署流程。
> 面向嵌入式 Linux 岗位的实操项目。

---

## 项目简介

一个模拟化学品毒性预测的 REST API，输入 SMILES 分子式，返回预测结果（假数据）。

```bash
curl "http://localhost:5000/predict?smiles=CCO"
# → {"confidence":0.87,"smiles":"CCO","toxicity":"low"}
```

真实模型可替换为课题组 QSAR/毒性预测模型的 ONNX 导出，本项目仅做部署流程验证。

---

## 技术栈

| 层级 | 技术 |
|:---|:---|
| API 框架 | Python3 + Flask |
| 进程管理 | systemd（开机自启 + 崩溃自动重启） |
| 日志 | journalctl |
| 测试 | curl |
| 备份 | tar + gzip |

---

## 项目结构

```
chem-predict/
├── app.py                  # Flask API 入口
├── chem-predict.service    # systemd 服务配置文件
└── README.md
```

---

## 部署流程

### 1. 安装依赖

```bash
sudo apt update
sudo apt install python3-pip -y
pip3 install flask
```

### 2. 启动 API（手动测试）

```bash
cd ~/chem-predict
python3 app.py
# * Running on http://127.0.0.1:5000
```

新开终端验证：

```bash
curl "http://localhost:5000/predict?smiles=CCO"
```

### 3. 注册为系统服务

```bash
sudo cp chem-predict.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl start chem-predict
sudo systemctl enable chem-predict    # 开机自启
```

### 4. 验证服务状态

```bash
sudo systemctl status chem-predict
```

### 5. 验证崩溃自动重启

```bash
sudo kill <PID>                       # 模拟崩溃
sudo systemctl status chem-predict    # 3 秒后 PID 变化，服务自动恢复
```

### 6. 查看日志

```bash
journalctl -u chem-predict -n 20
```

### 7. 打包备份

```bash
tar -czf ~/backups/chem-predict-$(date +%Y%m%d).tar.gz ~/chem-predict/
```

---

## systemd 服务配置说明

```ini
[Unit]
Description=Chemical Prediction API
After=network.target              # 网络就绪后才启动

[Service]
Type=simple
User=shenjianxiang
WorkingDirectory=/home/shenjianxiang/chem-predict
ExecStart=/usr/bin/python3 /home/shenjianxiang/chem-predict/app.py
Restart=always                    # 无论什么原因退出都自动重启
RestartSec=3                      # 等 3 秒再重启，避免死循环

[Install]
WantedBy=multi-user.target        # 多用户模式启动时自动运行
```

---

## 踩坑记录

### 坑 1：Python 缩进错误

```bash
$ python3 app.py
IndentationError: unexpected indent
```

**原因**：用 `cat` 粘贴代码时带了前导空格。Python 中 `from flask import ...` 等顶层语句必须顶格。

**解决**：改用 `nano` 编辑器直接粘贴，确认所有顶层语句无缩进。

### 坑 2：`kill` 打了日期而不是 PID

后台脚本刷屏时，我把输出的日期字符串 `2026年 07月 23日...` 当成参数传给了 `kill`。

```
kill 2026年 07月 23日 08:58:06 CST: still running...
kill: 用法：kill [-s 信号说明符 | -n 信号编号 | -信号说明符] pid | 任务说明符 ...
```

**教训**：`ps aux | grep <进程名>` 输出中，第一行是目标进程（看第二列 PID），第二行是 grep 自己。用 `grep -v grep` 过滤：

```bash
ps aux | grep bg_test | grep -v grep
```

### 坑 3：相对路径 vs 绝对路径

在 `~/桌面` 下执行 `./bg_test.sh` 报 "没有那个文件或目录"，因为脚本在 `~` 不在 `~/桌面`。

**教训**：用绝对路径 `~/bg_test.sh` 替代相对路径 `./bg_test.sh`，避免当前目录不匹配。

---

## Linux 命令速查

| 类别 | 命令 | 说明 |
|:---|:---|:---|
| 文件 | `ls -la` | 列出所有文件（含隐藏） |
| 文件 | `mkdir -p a/b/c` | 递归创建目录 |
| 文件 | `chmod +x file` | 加执行权限 |
| 搜索 | `grep -r "关键词" dir/` | 递归搜索 |
| 搜索 | `grep -v grep` | 排除 grep 自身 |
| 进程 | `ps aux \| grep 进程名` | 查找进程 |
| 进程 | `kill PID` | 终止进程 |
| 系统 | `systemctl status/start/stop` | 服务管理 |
| 系统 | `journalctl -u 服务名 -f` | 实时日志 |
| 网络 | `curl "url"` | 测试 API |
| 编辑 | `nano` / `vim` | 文本编辑 |
| 压缩 | `tar -czf 包名.tar.gz 目录/` | 打包压缩 |
| 变量 | `$(date +%Y%m%d)` | 命令替换获取日期 |

---

## 后续计划

- [ ] 在真实 ARM 开发板（树莓派 / Jetson）上复现此部署流程
- [ ] 接入课题组 QSAR 模型的 ONNX 推理
- [ ] 添加 LLM Agent 路由层（边缘 LLM 化学智能体方向）

---

> 📅 2026-07-23 | 浙江大学环境健康研究所 | 嵌入式 Linux 学习记录
