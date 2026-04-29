"""
报告生成器 - 生成各种格式的分析报告
"""

import json
import os
from typing import Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ReportGenerator:
    """报告生成器"""
    
    def __init__(self, output_dir: str = 'outputs'):
        """
        初始化报告生成器
        
        Args:
            output_dir: 输出目录
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_json_report(self, analysis_result: Dict[str, Any], 
                           output_filename: str = None) -> str:
        """
        生成JSON格式报告
        
        Args:
            analysis_result: 分析结果
            output_filename: 输出文件名
            
        Returns:
            输出文件路径
        """
        if output_filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_filename = f"analysis_report_{timestamp}.json"
        
        output_path = os.path.join(self.output_dir, output_filename)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(analysis_result, f, ensure_ascii=False, indent=2)
        
        logger.info(f"JSON report generated: {output_path}")
        return output_path
    
    def generate_html_report(self, analysis_result: Dict[str, Any], 
                            output_filename: str = None) -> str:
        """
        生成HTML格式报告
        
        Args:
            analysis_result: 分析结果
            output_filename: 输出文件名
            
        Returns:
            输出文件路径
        """
        if output_filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_filename = f"analysis_report_{timestamp}.html"
        
        output_path = os.path.join(self.output_dir, output_filename)
        
        # 生成HTML内容
        html_content = self._create_html_template(analysis_result)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"HTML report generated: {output_path}")
        return output_path
    
    def generate_markdown_report(self, analysis_result: Dict[str, Any], 
                                output_filename: str = None) -> str:
        """
        生成Markdown格式报告
        
        Args:
            analysis_result: 分析结果
            output_filename: 输出文件名
            
        Returns:
            输出文件路径
        """
        if output_filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_filename = f"analysis_report_{timestamp}.md"
        
        output_path = os.path.join(self.output_dir, output_filename)
        
        # 生成Markdown内容
        md_content = self._create_markdown_report(analysis_result)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        logger.info(f"Markdown report generated: {output_path}")
        return output_path
    
    def _create_html_template(self, data: Dict[str, Any]) -> str:
        """创建HTML报告模板"""
        html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>智能文档分析报告</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.6;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }
        h2 {
            color: #34495e;
            margin-top: 30px;
            border-left: 4px solid #3498db;
            padding-left: 10px;
        }
        .info-box {
            background-color: #ecf0f1;
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
        }
        .stat-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }
        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }
        .stat-card h3 {
            margin: 0;
            font-size: 2em;
        }
        .stat-card p {
            margin: 5px 0 0 0;
            opacity: 0.9;
        }
        .summary-box {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
        }
        .key-info {
            background-color: #fff3cd;
            border-left: 4px solid #ffc107;
            padding: 15px;
            margin: 10px 0;
        }
        ul {
            list-style-type: none;
            padding-left: 0;
        }
        li {
            padding: 5px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>智能文档分析报告</h1>
        
        <div class="info-box">
            <h2>文档信息</h2>
            <p><strong>文件路径:</strong> """ + str(data.get('document_info', {}).get('file_path', 'N/A')) + """</p>
            <p><strong>文件类型:</strong> """ + str(data.get('document_info', {}).get('file_type', 'N/A')) + """</p>
            <p><strong>分析时间:</strong> """ + str(data.get('document_info', {}).get('analysis_time', 'N/A')) + """</p>
        </div>"""
        
        # 添加统计信息
        if 'statistics' in data:
            stats = data['statistics']
            html += "\n        <h2>统计信息</h2>\n        <div class=\"stat-grid\">\n"
            for key, value in stats.items():
                label = key.replace('_', ' ').title()
                html += f"            <div class=\"stat-card\">\n                <h3>{value}</h3>\n                <p>{label}</p>\n            </div>\n"
            html += "        </div>\n"
        
        # 添加摘要
        if 'summary' in data and 'text' in data['summary']:
            summary = data['summary']['text']
            html += f"\n        <h2>文档摘要</h2>\n        <div class=\"summary-box\">\n            <p>{summary}</p>\n        </div>\n"
        
        # 添加关键信息
        if 'key_info' in data:
            key_info = data['key_info']
            html += "\n        <h2>关键信息</h2>\n"
            for category, items in key_info.items():
                if items:
                    html += f"        <div class=\"key-info\">\n            <h3>{category.upper()}</h3>\n            <ul>\n"
                    for item in items[:10]:  # 最多显示10个
                        html += f"                <li>{item}</li>\n"
                    html += "            </ul>\n        </div>\n"
        
        html += """
    </div>
</body>
</html>"""
        
        return html
    
    def _create_markdown_report(self, data: Dict[str, Any]) -> str:
        """创建Markdown格式报告"""
        md = "# 智能文档分析报告\n\n"
        
        # 文档信息
        md += "## 文档信息\n\n"
        md += f"- **文件路径**: {data.get('document_info', {}).get('file_path', 'N/A')}\n"
        md += f"- **文件类型**: {data.get('document_info', {}).get('file_type', 'N/A')}\n"
        md += f"- **分析时间**: {data.get('document_info', {}).get('analysis_time', 'N/A')}\n\n"
        
        # 统计信息
        if 'statistics' in data:
            md += "## 统计信息\n\n"
            for key, value in data['statistics'].items():
                label = key.replace('_', ' ').title()
                md += f"- **{label}**: {value}\n"
            md += "\n"
        
        # 摘要
        md += "## 文档摘要\n\n"
        if 'summary' in data and 'text' in data['summary']:
            md += data['summary']['text'] + "\n\n"
        
        # 关键信息
        md += "## 关键信息\n\n"
        if 'key_info' in data:
            for category, items in data['key_info'].items():
                if items:
                    md += f"### {category.upper()}\n\n"
                    for item in items[:10]:
                        md += f"- {item}\n"
                    md += "\n"
        
        md += "\n---\n\n*报告生成时间: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + "*\n"
        
        return md
    
    def generate_report(self, analysis_result: Dict[str, Any], 
                      format: str = 'json', 
                      output_filename: str = None) -> str:
        """
        生成报告（统一接口）
        
        Args:
            analysis_result: 分析结果
            format: 报告格式 ('json', 'html', 'markdown')
            output_filename: 输出文件名
            
        Returns:
            输出文件路径
        """
        format = format.lower()
        
        if format == 'json':
            return self.generate_json_report(analysis_result, output_filename)
        elif format == 'html':
            return self.generate_html_report(analysis_result, output_filename)
        elif format == 'markdown' or format == 'md':
            return self.generate_markdown_report(analysis_result, output_filename)
        else:
            logger.warning(f"Unsupported format: {format}. Using JSON.")
            return self.generate_json_report(analysis_result, output_filename)
