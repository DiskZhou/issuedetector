
import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
from scraper import get_downdetector_data
import json

print('Testing TikTok...')
data = get_downdetector_data('tiktok')
print(json.dumps(data, indent=2))
