
import re

with open("downdetector_tiktok_debug.html", "r") as f:
    content = f.read()

# 搜索所有 URL
url_pattern = r'https?://[^\s"\'&lt;&gt;]+'
urls = re.findall(url_pattern, content)

print(f"Found {len(urls)} URLs\n")

# 过滤出可能包含 API 的 URL
api_urls = [url for url in urls if any(keyword in url.lower() for keyword in ['api', 'data', 'chart', 'graph', 'series'])]
print(f"Potential API URLs ({len(api_urls)}):")
for url in api_urls[:20]:
    print(url)

print("\n---\n")

# 搜索包含 token 的内容
token_pattern = r'token["\s:]+([^\s",}]+)'
tokens = re.findall(token_pattern, content)
print(f"Found {len(tokens)} potential tokens")
for token in tokens[:10]:
    print(token)
