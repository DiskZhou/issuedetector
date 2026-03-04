
import re

with open("downdetector_tiktok_debug.html", "r") as f:
    content = f.read()

# 搜索任何看起来像 API 端点的 URL
api_patterns = [
    r'/api/[^\s"\'&lt;&gt;]+',
    r'/data/[^\s"\'&lt;&gt;]+',
    r'/chart/[^\s"\'&lt;&gt;]+',
    r'/graph/[^\s"\'&lt;&gt;]+',
    r'/reports/[^\s"\'&lt;&gt;]+',
]

print("Searching for API endpoints...\n")

all_matches = set()
for pattern in api_patterns:
    matches = re.findall(pattern, content)
    for match in matches:
        all_matches.add(match)

print(f"Found {len(all_matches)} potential endpoints:")
for endpoint in sorted(all_matches):
    print(endpoint)

print("\n---\n")

# 搜索任何包含 "data-api" 或 "api" 的完整 URL
full_url_pattern = r'https?://[^\s"\'&lt;&gt;]+(api|data|chart|graph|reports)[^\s"\'&lt;&gt;]*'
full_urls = re.findall(full_url_pattern, content)
print(f"Found {len(full_urls)} full API URLs:")
for url in full_urls[:20]:
    print(url)
