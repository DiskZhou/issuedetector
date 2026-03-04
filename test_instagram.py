
import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
from scraper import get_downdetector_data
import json

print('Testing Instagram...')
data = get_downdetector_data('instagram')
print(f'Status code: {data.get("status_code")}')
print(f'Data source: {data.get("data_source")}')
print(f'Chart data length: {len(data.get("chart_data", []))}')
if data.get("chart_data"):
    print('First 3 chart data points:')
    print(json.dumps(data["chart_data"][:3], indent=2))
