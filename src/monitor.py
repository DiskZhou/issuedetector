import time
import argparse
import sys
import json
import logging
from scraper import get_downdetector_data
from analyzer import analyze_trend, generate_report
from storage import save_report

logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def monitor_service(service_name, interval_seconds=900, country="downdetector.com"):
    """
    监控指定的服务，并定期抓取数据。
    """
    logger.info(f"Starting monitor for {service_name} every {interval_seconds} seconds.")
    logger.info(f"Monitoring URL will use country domain: {country}")
    
    while True:
        try:
            logger.info(f"Fetching data for {service_name}...")
            data = get_downdetector_data(service_name, country)
            
            if "error" in data:
                logger.error(f"Error from scraper: {data['error']}")
            elif data and data.get("chart_data"):
                logger.info(f"Successfully fetched data for {service_name}")
                
                save_report(service_name, data)
                logger.debug("Report saved successfully")
                
                analysis = analyze_trend(data['chart_data'])
                logger.info(f"Analysis complete: is_outage={analysis['is_outage']}, trend={analysis['trend']}")
                
                report = generate_report(service_name, analysis)
                print(report)
                
                if analysis['is_outage']:
                    logger.warning("OUTAGE DETECTED! Current reports: %d, Baseline: %d", 
                                  analysis['current_reports'], analysis['baseline'])
            else:
                logger.error("Failed to fetch data or no chart data available.")
                if data:
                    logger.error(f"Data keys present: {list(data.keys())}")
                    if not data.get("chart_data"):
                        logger.error("chart_data is empty or None")
                
        except Exception as e:
            logger.error(f"Error during fetch: {e}", exc_info=True)
        
        logger.info(f"Sleeping for {interval_seconds} seconds...")
        time.sleep(interval_seconds)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Monitor DownDetector service status.")
    parser.add_argument("service", help="Service name (e.g., instagram)")
    parser.add_argument("--interval", type=int, default=900, help="Interval in seconds (default: 900)")
    parser.add_argument("--country", default="downdetector.com", help="Country domain (default: downdetector.com)")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("Verbose logging enabled")
    
    monitor_service(args.service, args.interval, args.country)
