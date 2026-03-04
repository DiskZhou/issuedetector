
import re

with open("downdetector_tiktok_debug.html", "r") as f:
    content = f.read()

# 提取所有 __next_f.push 的内容
next_f_pattern = r'self\.__next_f\.push\(\[(.*?)\]\)'
next_f_matches = re.findall(next_f_pattern, content, re.DOTALL)

# 打印 Entry 21
if len(next_f_matches) > 21:
    print("Entry 21:")
    print(next_f_matches[21])
