"""
工具函数模块
提供各种辅助功能
"""

import os
import logging
from typing import List, Dict, Any
from pathlib import Path
import hashlib

logger = logging.getLogger(__name__)


def get_file_hash(file_path: str) -> str:
    """
    计算文件的MD5哈希值
    
    Args:
        file_path: 文件路径
        
    Returns:
        文件的MD5哈希值
    """
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小
    
    Args:
        size_bytes: 字节数
        
    Returns:
        格式化后的文件大小字符串
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def extract_date_from_filename(filename: str) -> str:
    """
    从文件名中提取日期
    
    Args:
        filename: 文件名
        
    Returns:
        提取的日期字符串，如果没有则返回空字符串
    """
    import re
    
    # 匹配各种日期格式
    patterns = [
        r'\d{4}[-_]\d{2}[-_]\d{2}',  # YYYY-MM-DD 或 YYYY_MM_DD
        r'\d{4}年\d{2}月\d{2}日',      # YYYY年MM月DD日
        r'\d{2}[-_]\d{2}[-_]\d{4}',  # MM-DD-YYYY 或 MM_DD_YYYY
    ]
    
    for pattern in patterns:
        match = re.search(pattern, filename)
        if match:
            return match.group()
    
    return ""


def clean_filename(filename: str) -> str:
    """
    清理文件名，移除非法字符
    
    Args:
        filename: 原始文件名
        
    Returns:
        清理后的文件名
    """
    import re
    
    # 移除非法字符
    invalid_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
    clean_name = filename
    
    for char in invalid_chars:
        clean_name = clean_name.replace(char, '_')
    
    # 移除多余的点和空格
    clean_name = re.sub(r'\.+', '.', clean_name)
    clean_name = re.sub(r'\s+', '_', clean_name)
    
    return clean_name.strip('._ ')


def get_supported_file_extensions() -> List[str]:
    """
    获取系统支持的文件扩展名列表
    
    Returns:
        支持的扩展名列表
    """
    return ['.pdf', '.docx', '.txt', '.md', '.log', '.csv', '.html', '.htm']


def is_supported_file(file_path: str) -> bool:
    """
    检查文件是否为支持的格式
    
    Args:
        file_path: 文件路径
        
    Returns:
        是否支持
    """
    ext = Path(file_path).suffix.lower()
    return ext in get_supported_file_extensions()


def create_output_directory(base_dir: str, subdir: str = 'outputs') -> str:
    """
    创建输出目录
    
    Args:
        base_dir: 基础目录
        subdir: 子目录名
        
    Returns:
        创建的目录路径
    """
    output_dir = os.path.join(base_dir, subdir)
    os.makedirs(output_dir, exist_ok=True)
    return output_dir


def save_json(data: Dict[str, Any], filepath: str, indent: int = 2):
    """
    保存JSON文件
    
    Args:
        data: 要保存的数据
        filepath: 文件路径
        indent: 缩进空格数
    """
    import json
    
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=indent)
    
    logger.info(f"JSON saved to: {filepath}")


def load_json(filepath: str) -> Dict[str, Any]:
    """
    加载JSON文件
    
    Args:
        filepath: 文件路径
        
    Returns:
        加载的数据
    """
    import json
    
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return data


def print_analysis_summary(result: Dict[str, Any]):
    """
    打印分析结果的摘要
    
    Args:
        result: 分析结果
    """
    if 'error' in result:
        print(f"❌ 分析失败: {result['error']}")
        return
    
    print("="*60)
    print("📊 分析摘要")
    print("="*60)
    
    # 文档信息
    doc_info = result.get('document_info', {})
    print(f"\n📄 文档信息:")
    print(f"  文件路径: {doc_info.get('file_path', 'N/A')}")
    print(f"  文件类型: {doc_info.get('file_type', 'N/A')}")
    
    # 统计信息
    stats = result.get('statistics', {})
    if stats:
        print(f"\n📈 统计信息:")
        for key, value in stats.items():
            label = key.replace('_', ' ').title()
            print(f"  {label}: {value}")
    
    # 摘要
    summary = result.get('summary', {})
    if 'text' in summary:
        print(f"\n📝 文档摘要:")
        print(f"  {summary['text'][:200]}..." if len(summary['text']) > 200 else f"  {summary['text']}")
    
    # 关键信息
    key_info = result.get('key_info', {})
    if key_info:
        print(f"\n🔑 关键信息:")
        for category, items in key_info.items():
            if items:
                print(f"  {category.upper()}: {', '.join(items[:5])}" + (f" ... (共{len(items)}项)" if len(items) > 5 else ""))
    
    # 输出路径
    if 'output_path' in result:
        print(f"\n✅ 报告已保存至: {result['output_path']}")
    
    print("\n" + "="*60)


def batch_print_summary(results: List[Dict[str, Any]]):
    """
    打印批量分析结果的摘要
    
    Args:
        results: 分析结果列表
    """
    print("="*60)
    print("📊 批量分析摘要")
    print("="*60)
    
    total = len(results)
    success = sum(1 for r in results if 'error' not in r)
    failed = total - success
    
    print(f"\n总计文档数: {total}")
    print(f"成功分析: {success} ✅")
    print(f"分析失败: {failed} ❌")
    
    if failed > 0:
        print(f"\n失败文件列表:")
        for r in results:
            if 'error' in r:
                print(f"  - {r.get('file_path', 'Unknown')}: {r['error']}")
    
    print("\n" + "="*60)
