import argparse
import sys
import os
import logging

# 将 src 目录添加到 sys.path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

try:
    import cloudscraper
    import bs4
    import requests
except ImportError as e:
    print(f"Error: Missing dependency '{e.name}'. Please install required packages:")
    print("pip install -r requirements.txt")
    sys.exit(1)

from scraper import get_downdetector_data
from analyzer import analyze_trend, generate_report
from storage import save_report, get_history
from monitor import monitor_service

import concurrent.futures

def fetch_country_status(service_name, country_data):
    """
    Helper function for concurrent fetching
    """
    try:
        logger.debug(f"Fetching data for {country_data['name']}...")
        data = get_downdetector_data(service_name, full_url=country_data['url'], max_retries=2)
        if "error" in data:
            logger.warning(f"Error fetching {country_data['name']}: {data['error']}")
            return None
        if data and data.get("chart_data"):
            analysis = analyze_trend(data['chart_data'])
            
            problems_str = "N/A"
            if data.get("problems"):
                top_problems = data['problems'][:2]
                problems_str = ", ".join([f"{p['name']} ({p['percent']}%)" for p in top_problems])
            
            logger.debug(f"Successfully fetched data for {country_data['name']}")
            return {
                "name": country_data['name'],
                "max_reports": analysis['max_reports_24h'],
                "status": "🔴 正在经历问题" if analysis['is_outage'] else ("🟡 可能存在问题" if analysis['trend'] == 'increasing' else "🟢 无明显问题"),
                "problems": problems_str
            }
        else:
            logger.warning(f"No chart data found for {country_data['name']}")
    except Exception as e:
        logger.error(f"Exception fetching {country_data['name']}: {e}", exc_info=True)
    return None



def main():
    parser = argparse.ArgumentParser(description="OpenClaw DownDetector Skill")
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # check 命令
    check_parser = subparsers.add_parser("check", help="Check current status of a service")
    check_parser.add_argument("service", help="Service name (e.g., instagram)")
    check_parser.add_argument("--country", default="downdetector.com", help="Country domain (default: downdetector.com)")
    check_parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")

    # monitor 命令
    monitor_parser = subparsers.add_parser("monitor", help="Monitor a service continuously")
    monitor_parser.add_argument("service", help="Service name")
    monitor_parser.add_argument("--interval", type=int, default=900, help="Interval in seconds")
    monitor_parser.add_argument("--country", default="downdetector.com", help="Country domain")

    # report 命令
    report_parser = subparsers.add_parser("report", help="Generate report from history")
    report_parser.add_argument("service", help="Service name")

    args = parser.parse_args()

    if hasattr(args, 'verbose') and args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.setLevel(logging.DEBUG)

    if args.command == "check":
        print(f"Checking {args.service} on {args.country}...")
        data = get_downdetector_data(args.service, args.country)
        
        if "error" in data:
            logger.error(f"Failed to fetch data: {data['error']}")
            print(f"Failed to fetch data: {data['error']}")
        elif data and data.get("chart_data"):
            # 保存数据
            save_report(args.service, data)
            
            analysis = analyze_trend(data['chart_data'])
            report = generate_report(args.service, analysis)
            print(report)
            
            # 如果是默认国家，且有其他国家列表，则尝试并发获取 Top 问题国家
            if args.country == "downdetector.com" and data.get("countries"):
                countries = data['countries']
                # 筛选感兴趣的国家以减少请求量，或者取前 N 个
                # 这里我们定义一个感兴趣的列表，或者简单的策略：随机取几个？不，取常用的。
                target_names = ["UK", "Germany", "France", "Japan", "Brazil", "India", "Canada", "Australia", "Russia"]
                targets = [c for c in countries if any(t in c['name'] for t in target_names)]
                
                # 如果没有匹配到（可能名字变了），就取前 5 个
                if not targets:
                    targets = countries[:5]
                
                print(f"Analyzing global status across {len(targets)} regions...")
                
                results = []
                # 增加当前查询的国家（默认是 US）作为第一个数据点
                # 但我们需要重新解析 problems，因为之前 check 的时候没有解析 problems
                # 不过我们可以把刚才获取的 data 转换一下
                
                # 重新获取 problems (因为之前 get_downdetector_data 可能没返回 problems)
                # 或者简单起见，我们假设 data 里已经有了（如果 scraper 更新了）
                
                current_analysis = analyze_trend(data['chart_data'])
                current_problems = "N/A"
                if data.get("problems"):
                    # 问题已经在 scraper 中解析好了，这里只需要格式化
                    current_problems = ", ".join([f"{p['name']} ({p['percent']}%)" for p in data['problems'][:2]])
                else:
                    # 如果 scraper 没有解析出来，尝试手动提取（针对当前国家）
                    # 这通常是因为 scraper 的解析逻辑还在调试中
                    pass

                # 添加当前国家（通常是 US/Global）
                results.append({
                    "name": "United States" if args.country == "downdetector.com" else args.country,
                    "max_reports": current_analysis['max_reports_24h'],
                    "status": "🔴 正在经历问题" if current_analysis['is_outage'] else ("🟡 可能存在问题" if current_analysis['trend'] == 'increasing' else "🟢 无明显问题"),
                    "problems": current_problems
                })

                with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                    future_to_country = {executor.submit(fetch_country_status, args.service, c): c for c in targets}
                    for future in concurrent.futures.as_completed(future_to_country):
                        res = future.result()
                        if res:
                            # 避免重复（如果 targets 里包含了当前国家）
                            if res['name'] != results[0]['name']:
                                results.append(res)
                
                # 按 24h 峰值排序
                results.sort(key=lambda x: x['max_reports'], reverse=True)
                
                print(f"\n🌍 {args.service.capitalize()} 故障国家分布对比")
                print("-" * 80)
                print(f"{'国家':<15} | {'24小时峰值':<12} | {'状态':<15} | {'主要问题'}")
                print("-" * 80)
                
                for res in results[:5]: # 显示 Top 5
                    print(f"{res['name']:<15} | {str(res['max_reports']) + ' 份':<12} | {res['status']:<15} | {res['problems']}")
                print("-" * 80)
                
                # 简单的结论生成
                if len(results) >= 2:
                    top = results[0]
                    second = results[1]
                    if top['max_reports'] > 0 and second['max_reports'] > 0:
                        ratio = top['max_reports'] / second['max_reports']
                        if ratio > 5:
                            print("\n📌 结论:")
                            print(f"问题主要集中在 **{top['name']}** :")
                            print(f"- {top['name']} 的报告数量是 {second['name']} 的约 {int(ratio)} 倍")
                            print(f"这表明此次故障具有显著的地域集中性。")
                    
        else:
            print("Failed to fetch data.")

    elif args.command == "monitor":
        monitor_service(args.service, args.interval, args.country)

    elif args.command == "report":
        history = get_history(args.service)
        if not history:
            print(f"No history found for {args.service}.")
            return
            
        print(f"Found {len(history)} records.")
        # 这里可以生成更详细的报告，比如过去一周的故障次数等
        # 简单展示最近的一条记录
        latest_record = history[-1]
        print(f"Latest record timestamp: {latest_record['timestamp']}")
        # ...

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
