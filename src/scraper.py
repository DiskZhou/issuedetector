import cloudscraper
import json
import re
import logging
import time
import random
import os
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
]

PROXIES = os.environ.get('DOWNDETECTOR_PROXIES', '').split(',') if os.environ.get('DOWNDETECTOR_PROXIES') else []

def get_downdetector_data(service_name, country_domain="downdetector.com", full_url=None, max_retries=5):
    if full_url:
        url = full_url
    else:
        url = f"https://{country_domain}/status/{service_name}/?nogeo=true"
    
    logger.info(f"Fetching data for {service_name} from {url}")
    
    for attempt in range(max_retries):
        try:
            user_agent = random.choice(USER_AGENTS)
            logger.debug(f"Attempt {attempt + 1}/{max_retries} with User-Agent: {user_agent[:50]}...")
            
            scraper = cloudscraper.create_scraper(
                interpreter='nodejs',
                browser={
                    'browser': 'chrome',
                    'platform': 'linux',
                    'desktop': True
                },
                delay=30,
                debug=False
            )
            
            headers = {
                'User-Agent': user_agent,
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Cache-Control': 'max-age=0'
            }
            
            proxies = None
            if PROXIES:
                proxy = random.choice(PROXIES)
                proxies = {
                    'http': proxy,
                    'https': proxy
                }
                logger.debug(f"Using proxy: {proxy}")
            
            response = scraper.get(url, headers=headers, timeout=30, proxies=proxies)
            response.raise_for_status()
            logger.info(f"Successfully fetched page, status code: {response.status_code}")
            
            return parse_response(response, service_name, url)
            
        except Exception as e:
            logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 3
                logger.info(f"Waiting {wait_time} seconds before retry...")
                time.sleep(wait_time)
            else:
                logger.error(f"All {max_retries} attempts failed", exc_info=True)
                return {"error": str(e)}

def parse_response(response, service_name, url):
    chart_data = []
    
    reports_pattern = r"label:\s*[\"']Reports[\"'],\s*data:\s*\[(.*?)\]"
    reports_match = re.search(reports_pattern, response.text, re.DOTALL)
    
    if not reports_match:
        logger.debug("First reports pattern failed, trying manual search")
        start_idx = response.text.find('label: "Reports"')
        if start_idx == -1:
            start_idx = response.text.find("label: 'Reports'")
            
        if start_idx != -1:
            data_start = response.text.find("data: [", start_idx)
            if data_start != -1:
                sub_text = response.text[data_start:]
                match = re.match(r"data:\s*\[(.*?)\]", sub_text, re.DOTALL)
                if match:
                    reports_match = match
                    logger.debug("Found reports data via manual search")
                    
                    baseline_match = None
                    baseline_idx = response.text.find('label: "Baseline"', data_start)
                    if baseline_idx == -1:
                        baseline_idx = response.text.find("label: 'Baseline'", data_start)
                    
                    if baseline_idx != -1:
                        b_data_start = response.text.find("data: [", baseline_idx)
                        if b_data_start != -1:
                            b_sub_text = response.text[b_data_start:]
                            b_match = re.match(r"data:\s*\[(.*?)\]", b_sub_text, re.DOTALL)
                            if b_match:
                                baseline_match = b_match
                                logger.debug("Found baseline data via manual search")
    
    if reports_match and not locals().get("baseline_match"):
        logger.debug("Reports found but baseline missing, searching for baseline")
        start_search = reports_match.end()
        baseline_idx = response.text.find('label: "Baseline"', start_search)
        if baseline_idx == -1:
            baseline_idx = response.text.find("label: 'Baseline'", start_search)
        
        if baseline_idx != -1:
            b_data_start = response.text.find("data: [", baseline_idx)
            if b_data_start != -1:
                b_sub_text = response.text[b_data_start:]
                b_match = re.match(r"data:\s*\[(.*?)\]", b_sub_text, re.DOTALL)
                if b_match:
                    baseline_match = b_match
                    logger.debug("Found baseline data in second search")
    
    if not reports_match or not locals().get("baseline_match"):
        logger.debug("Trying fallback patterns")
        patterns = [
            r'\\"timestampUtc\\":\\"(.*?)\\",\\"reportsValue\\":(\d+),\\"baselineValue\\":(\d+)',
            r'\\"date\\":\\"(.*?)\\",\\"reportsValue\\":(\d+),\\"baselineValue\\":(\d+)',
            r'"timestampUtc":"(.*?)","reportsValue":(\d+),"baselineValue":(\d+)',
            r'"date":"(.*?)","reportsValue":(\d+),"baselineValue":(\d+)',
        ]
        
        matches = []
        matched_pattern = None
        for p in patterns:
            matches = re.findall(p, response.text)
            if matches:
                matched_pattern = p
                break
        
        if matches:
            logger.debug(f"Matched with fallback pattern")
            for match in matches:
                if len(match) == 3:
                    if "date" in matched_pattern or "timestampUtc" in matched_pattern:
                        if matched_pattern.startswith(r'\\"timestampUtc') or matched_pattern.startswith(r'\\"date') or matched_pattern.startswith(r'"timestampUtc') or matched_pattern.startswith(r'"date'):
                            chart_data.append({
                                "date": match[0],
                                "reports": int(match[1]),
                                "baseline": int(match[2])
                            })

    if reports_match and locals().get("baseline_match"):
        logger.debug("Parsing reports and baseline data")
        item_pattern = r"x:\s*'(.*?)',\s*y:\s*(\d+)"
        
        reports_items = re.findall(item_pattern, reports_match.group(1))
        baseline_items = re.findall(item_pattern, baseline_match.group(1))
        
        min_len = min(len(reports_items), len(baseline_items))
        logger.info(f"Found {len(reports_items)} reports items and {len(baseline_items)} baseline items")
        
        for i in range(min_len):
            r_date, r_val = reports_items[i]
            b_date, b_val = baseline_items[i]
            
            if r_date == b_date:
                chart_data.append({
                    "date": r_date,
                    "reports": int(r_val),
                    "baseline": int(b_val)
                })
    
    if not chart_data:
        logger.debug("Trying second fallback patterns")
        patterns = [
            r'\\"timestampUtc\\":\\"(.*?)\\",\\"reportsValue\\":(\d+),\\"baselineValue\\":(\d+)',
            r'\\"date\\":\\"(.*?)\\",\\"reportsValue\\":(\d+),\\"baselineValue\\":(\d+)',
            r'"timestampUtc":"(.*?)","reportsValue":(\d+),"baselineValue":(\d+)',
            r'"date":"(.*?)","reportsValue":(\d+),"baselineValue":(\d+)',
            r'\\"reportsValue\\":\s*(\d+),\s*\\"baselineValue\\":\s*(\d+).*?\\"date\\":\\"(.*?)\\"',
            r'"reportsValue":\s*(\d+),\s*"baselineValue":\s*(\d+).*?"date":"(.*?)"'
        ]
        
        matches = []
        matched_pattern = None
        for p in patterns:
            matches = re.findall(p, response.text)
            if matches:
                matched_pattern = p
                break
        
        if matches:
            logger.debug(f"Matched with second fallback pattern")
            for match in matches:
                if len(match) == 3:
                    if "date" in matched_pattern or "timestampUtc" in matched_pattern:
                        if matched_pattern.startswith(r'\\"timestampUtc') or matched_pattern.startswith(r'\\"date') or matched_pattern.startswith(r'"timestampUtc') or matched_pattern.startswith(r'"date'):
                            chart_data.append({
                                "date": match[0],
                                "reports": int(match[1]),
                                "baseline": int(match[2])
                            })
                        else:
                            chart_data.append({
                                "date": match[2],
                                "reports": int(match[0]),
                                "baseline": int(match[1])
                            })
    
    if not chart_data:
        logger.error(f"No chart data found for {service_name}! Saving debug HTML.")
        debug_filename = f"downdetector_{service_name}_debug.html"
        try:
            with open(debug_filename, "w") as f:
                f.write(response.text)
            logger.info(f"Debug HTML saved to {debug_filename}")
        except Exception as e:
            logger.error(f"Failed to save debug HTML: {e}")
    else:
        logger.info(f"Successfully extracted {len(chart_data)} chart data points")
    
    countries = []
    seen_countries = set()
    try:
        country_pattern = r'\\"href\\":\\"(https://.*?/status/.*?/.*?)\\",.*?\\"localizedName\\":\\"(.*?)\\"'
        country_matches = re.findall(country_pattern, response.text)
        
        if country_matches:
            for url, name in country_matches:
                clean_url = url.replace('\\', '')
                if name not in seen_countries:
                    countries.append({
                        "name": name,
                        "url": clean_url
                    })
                    seen_countries.add(name)
            logger.debug(f"Found {len(countries)} countries")
    except Exception as e:
        logger.error(f"Error extracting countries: {e}")
    
    problems = []
    try:
        problem_pattern = r'aria-label="([^:]+): (\d+) percent of reports'
        problem_matches = re.findall(problem_pattern, response.text)
        
        if problem_matches:
            for name, percent in problem_matches:
                problems.append({
                    "name": name.strip(),
                    "percent": int(percent)
                })
        else:
            start_idx = response.text.find("Most reported problems")
            if start_idx != -1:
                snippet = response.text[start_idx:start_idx+3000]
                aria_matches = re.findall(r'aria-label="([^"]+?)"', snippet)
                for label in aria_matches:
                    if "breakdown" in label: continue
                    if "percent of reports" in label: continue
                    if "Most reported problems" in label: continue
                    
                    if re.search(r'\(\d+%\)', label):
                        parts = label.split(',')
                        for part in parts:
                            m = re.search(r'([a-zA-Z\s/]+)\s*\((\d+)%\)', part)
                            if m:
                                name = m.group(1).strip()
                                percent = int(m.group(2))
                                if not any(p['name'] == name for p in problems):
                                    problems.append({"name": name, "percent": percent})
                
                if not problems:
                    matches = re.findall(r'aria-label="([^"]*?): (\d+) percent', snippet)
                    for name, percent in matches:
                        if "breakdown" in name: continue
                        if not any(p['name'] == name for p in problems):
                            problems.append({"name": name.strip(), "percent": int(percent)})
        logger.debug(f"Found {len(problems)} problems")
    except Exception as e:
        logger.error(f"Error extracting problems: {e}")
    
    return {
        "status_code": response.status_code,
        "chart_data": chart_data,
        "url": url,
        "countries": countries,
        "problems": problems
    }

if __name__ == "__main__":
    data = get_downdetector_data("instagram")
    print(json.dumps(data, indent=2))
