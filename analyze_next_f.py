
import re

with open("downdetector_tiktok_debug.html", "r") as f:
    content = f.read()

# 提取所有 __next_f.push 的内容
next_f_pattern = r'self\.__next_f\.push\(\[(.*?)\]\)'
next_f_matches = re.findall(next_f_pattern, content, re.DOTALL)

print(f"Found {len(next_f_matches)} __next_f.push entries\n")

# 搜索每个条目，寻找数字数组或图表相关的数据
for i, entry in enumerate(next_f_matches):
    # 查找包含 x: 和 y: 的数据
    if 'x:' in entry and 'y:' in entry:
        print(f"Entry {i} has x: and y:")
        print(entry[:1000])
        print("...\n")
    
    # 查找包含 reports 或 baseline 的内容
    if 'reports' in entry.lower() or 'baseline' in entry.lower():
        print(f"Entry {i} has 'reports' or 'baseline'")
        print(entry[:1000])
        print("...\n")
    
    # 查找数字数组
    if re.search(r'\[\s*\d+\s*,\s*\d+', entry):
        print(f"Entry {i} has number array")
        print(entry[:1000])
        print("...\n")
    
    # 查找日期格式
    if re.search(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}', entry):
        print(f"Entry {i} has date format")
        print(entry[:1000])
        print("...\n")
