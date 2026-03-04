# OpenClaw DownDetector Skill

这是一个为 OpenClaw 开发的 Skill 插件，用于监控 DownDetector 上的服务状态。

## 功能

1.  **实时检测**：获取指定服务（如 Instagram, Facebook）的当前状态、报告数量和基线。
2.  **趋势分析**：分析最近 24 小时的数据，判断是否存在故障（Outage），并生成 **ASCII 趋势图**。
3.  **多国支持**：支持检测不同国家/地区的服务状态。
4.  **定时监控**：支持后台轮询监控，并在检测到故障时记录日志。
5.  **历史记录**：自动保存抓取的数据以供分析。

## 安装

1.  确保已安装 Python 3.8+。
2.  安装依赖：
    ```bash
    pip install -r requirements.txt
    ```

## 使用方法

### 命令行模式

该插件可以作为独立的 CLI 工具运行。

**检查服务状态**：
```bash
python main.py check instagram
```

**指定国家**：
```bash
python main.py check instagram --country downdetector.co.uk
```

**启动监控**（每 15 分钟检查一次）：
```bash
python main.py monitor instagram --interval 900
```

**查看历史报告**：
```bash
python main.py report instagram
```

## 集成到 OpenClaw

将此目录复制到 OpenClaw 的 `skills` 目录中。
确保 `metadata.json` 配置正确。

## 文件结构

- `main.py`: 入口脚本
- `src/scraper.py`: 爬虫逻辑 (使用 cloudscraper 绕过反爬)
- `src/analyzer.py`: 数据分析逻辑
- `src/monitor.py`: 监控任务
- `src/storage.py`: 数据存储 (JSON)
- `data/`: 存储历史数据

## 故障排除

### ModuleNotFoundError: No module named 'cloudscraper'
如果遇到此错误，请确保已安装依赖：
```bash
pip install -r requirements.txt
```

### 403 Forbidden
如果遇到 403 错误，可能是 Cloudflare 反爬虫机制升级。尝试更新 `cloudscraper`：
```bash
pip install --upgrade cloudscraper
```

## 注意事项

- DownDetector 使用 Cloudflare 保护，本插件使用 `cloudscraper` 绕过，但不能保证长期有效。
- 请勿过于频繁地抓取，以免被封禁 IP。
