import json
import os
from datetime import datetime

DATA_FILE = "data/history.json"

def ensure_data_dir():
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w") as f:
            json.dump({}, f)

def save_report(service_name, data):
    ensure_data_dir()
    try:
        with open(DATA_FILE, "r") as f:
            history = json.load(f)
    except json.JSONDecodeError:
        history = {}

    if service_name not in history:
        history[service_name] = []

    # 添加时间戳
    record = {
        "timestamp": datetime.now().isoformat(),
        "data": data
    }
    history[service_name].append(record)
    
    # 保留最近 7 天的数据（假设每 15 分钟抓取一次，每天 96 条，7 天约 672 条）
    # 简单截断
    if len(history[service_name]) > 1000:
        history[service_name] = history[service_name][-1000:]

    with open(DATA_FILE, "w") as f:
        json.dump(history, f, indent=2)

def get_history(service_name):
    ensure_data_dir()
    try:
        with open(DATA_FILE, "r") as f:
            history = json.load(f)
    except json.JSONDecodeError:
        return []
    
    return history.get(service_name, [])
