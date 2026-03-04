
import re

with open("downdetector_tiktok_debug.html", "r") as f:
    content = f.read()

# 搜索任何包含 "token" 的内容
token_pattern = r'[Tt]oken["\s:]+["\']([^"\']{20,})["\']'
token_matches = re.findall(token_pattern, content)

print(f"Found {len(token_matches)} potential tokens:")
for i, token in enumerate(token_matches):
    print(f"{i}: {token[:80]}...")

print("\n---\n")

# 搜索任何 JWT 格式的 token
jwt_pattern = r'eyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+'
jwt_matches = re.findall(jwt_pattern, content)

print(f"Found {len(jwt_matches)} JWT tokens:")
for i, token in enumerate(jwt_matches):
    print(f"{i}: {token[:80]}...")
