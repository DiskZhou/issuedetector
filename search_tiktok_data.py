
import re

with open("downdetector_tiktok_debug.html", "r") as f:
    content = f.read()

# 搜索所有 script 标签
script_pattern = r'&lt;script[^&gt;]*&gt;(.*?)&lt;/script&gt;'
scripts = re.findall(script_pattern, content, re.DOTALL)

print(f"Found {len(scripts)} script tags\n")

# 搜索包含数字数组的 script
for i, script in enumerate(scripts):
    # 检查是否有数字数组
    if re.search(r'\[\s*\d+\s*,\s*\d+', script) or re.search(r'x:\s*["\'].*?["\']\s*,\s*y:\s*\d+', script):
        print(f"Script {i} (length {len(script)}):")
        print(script[:500])
        print("...\n")
    
    # 检查是否有 "reports" 或 "baseline"
    if 'reports' in script.lower() or 'baseline' in script.lower():
        print(f"Script {i} contains 'reports' or 'baseline':")
        print(script[:500])
        print("...\n")

# 搜索所有 self.__next_f.push 内容
next_f_pattern = r'self\.__next_f\.push\(\[(.*?)\]\)'
next_f_matches = re.findall(next_f_pattern, content, re.DOTALL)
print(f"Found {len(next_f_matches)} __next_f.push entries\n")

# 搜索任何 JSON 数据
json_pattern = r'\{[^{}]*"[^"]+":[^{}]*\}'
json_matches = re.findall(json_pattern, content)
print(f"Found {len(json_matches)} potential JSON objects\n")
if json_matches:
    print("First 10 JSON objects:")
    for i, j in enumerate(json_matches[:10]):
        print(f"{i}: {j}")
