from datetime import datetime, timedelta

def analyze_trend(chart_data):
    """
    分析图表数据，返回趋势信息。
    """
    if not chart_data:
        return {"error": "No data available"}
    
    # 按照时间排序
    sorted_data = sorted(chart_data, key=lambda x: x['date'])
    
    # 获取最近的数据点
    latest = sorted_data[-1]
    
    # 计算最近 24 小时的数据
    # 注意：DownDetector 返回的数据可能已经是最近 24 小时的
    
    total_reports = sum(item['reports'] for item in sorted_data)
    max_reports = max(item['reports'] for item in sorted_data)
    avg_reports = total_reports / len(sorted_data)
    
    # 检查是否异常
    is_outage = False
    if latest['reports'] > latest['baseline'] * 3 and latest['reports'] > 10:
        is_outage = True
    
    trend = "stable"
    if len(sorted_data) >= 2:
        prev = sorted_data[-2]
        if latest['reports'] > prev['reports'] * 1.5:
            trend = "increasing"
        elif latest['reports'] < prev['reports'] * 0.5:
            trend = "decreasing"
            
    return {
        "latest_reports": latest['reports'],
        "latest_baseline": latest['baseline'],
        "total_reports_24h": total_reports,
        "max_reports_24h": max_reports,
        "average_reports": avg_reports,
        "is_outage": is_outage,
        "trend": trend,
        "last_updated": latest['date'],
        "chart_data": sorted_data  # Pass data for charting
    }

def generate_ascii_chart(data, height=10, width=60):
    """
    生成 ASCII 趋势图
    """
    if not data:
        return ""
        
    values = [d['reports'] for d in data]
    
    # 如果数据点太多，进行下采样以适应宽度
    if len(values) > width:
        step = len(values) / width
        sampled_values = []
        for i in range(width):
            start_idx = int(i * step)
            end_idx = int((i + 1) * step)
            # 取区间最大值，更能反映故障峰值
            chunk = values[start_idx:end_idx] if end_idx > start_idx else [values[start_idx]]
            if chunk:
                sampled_values.append(max(chunk))
            else:
                sampled_values.append(0)
        values = sampled_values
        
    min_val = 0 # 总是从 0 开始
    max_val = max(values) if values else 10
    if max_val == 0: max_val = 1
    
    chart_lines = []
    
    # 生成图表行
    for h in range(height, -1, -1):
        threshold = min_val + (max_val - min_val) * (h / height)
        line = f"{int(threshold):>4} | "
        for v in values:
            if v >= threshold:
                if v >= threshold + (max_val - min_val) / height / 2:
                    line += "█"
                else:
                    line += "▄"
            else:
                line += " "
        chart_lines.append(line)
        
    # X 轴
    chart_lines.append("     " + "-" * len(values))
    chart_lines.append("     Last 24 Hours -> Now")
    
    return "\n".join(chart_lines)

def generate_report(service_name, analysis_result):
    status = "🔴 OUTAGE DETECTED" if analysis_result['is_outage'] else "🟢 Normal"
    
    chart = ""
    if 'chart_data' in analysis_result:
        chart = "\nReports Trend (24h):\n" + generate_ascii_chart(analysis_result['chart_data'])
    
    report = f"""
Status Report for {service_name}:
Status: {status}
Current Reports: {analysis_result['latest_reports']} (Baseline: {analysis_result['latest_baseline']})
Trend: {analysis_result['trend']}
Total Reports (Last 24h): {analysis_result['total_reports_24h']}
Max Reports (Last 24h): {analysis_result['max_reports_24h']}
Average Reports: {analysis_result['average_reports']:.1f}
Last Updated: {analysis_result['last_updated']}
{chart}
    """
    return report
