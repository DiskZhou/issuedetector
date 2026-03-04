
import cloudscraper
import re

# 先获取 TikTok 页面来提取 token
scraper = cloudscraper.create_scraper()
url = 'https://downdetector.com/status/tiktok/'
response = scraper.get(url)

# 搜索 dataApiToken
token_pattern = r'dataApiToken["\s:]+["\']([^"\']+)["\']'
token_match = re.search(token_pattern, response.text)

if token_match:
    token = token_match.group(1)
    print(f"Found token: {token[:50]}...")
    
    # 尝试调用 API
    # 让我们搜索一下可能的 API 端点
    api_pattern = r'https?://[^\s"\'&lt;&gt;]*api[^\s"\'&lt;&gt;]*'
    api_urls = re.findall(api_pattern, response.text)
    print(f"\nFound {len(api_urls)} potential API URLs:")
    for api_url in api_urls[:10]:
        print(api_url)
else:
    print("Token not found")
