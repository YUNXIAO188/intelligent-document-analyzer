"""
配置文件 - 智能文档分析系统
"""

import os

# ==================== 模型配置 ====================
MODEL_CONFIG = {
    # 摘要生成模型
    'summary': {
        'model_name': 'facebook/bart-large-cnn',  # 英文摘要
        # 'model_name': 'uer/pegasus-chinese-title-generation',  # 中文摘要
        'max_length': 150,
        'min_length': 30,
        'do_sample': False,
    },
    
    # 文本分类模型
    'classification': {
        'model_name': 'bert-base-chinese',  # 或 'bert-base-uncased'
        'num_labels': 5,
    },
    
    # 命名实体识别模型
    'ner': {
        'model_name': 'dbmdz/bert-large-cased-finetuned-conll03-english',
        # 'model_name': 'bert-base-chinese',  # 中文NER
    },
    
    # 问答模型
    'qa': {
        'model_name': 'deepset/roberta-base-squad2',
    },
    
    # 文本向量化（用于相似度计算）
    'embedding': {
        'model_name': 'sentence-transformers/all-MiniLM-L6-v2',
    }
}

# ==================== 处理配置 ====================
PROCESSING_CONFIG = {
    'max_tokens_per_chunk': 512,  # 每个文本块的最大token数
    'overlap_tokens': 50,  # 文本块之间的重叠token数
    'batch_size': 8,  # 批处理大小
    'device': 'cuda' if __import__('torch').cuda.is_available() else 'cpu',
}

# ==================== 输出配置 ====================
OUTPUT_CONFIG = {
    'supported_formats': ['json', 'html', 'pdf', 'markdown'],
    'default_format': 'json',
    'output_dir': 'outputs',
    'save_intermediate': True,  # 是否保存中间结果
}

# ==================== 文档处理配置 ====================
DOCUMENT_CONFIG = {
    'supported_formats': ['.pdf', '.docx', '.txt', '.md', '.html'],
    'encoding': ['utf-8', 'gbk', 'gb2312', 'latin-1'],
    'max_file_size_mb': 50,
}

# ==================== 关键信息进行提取配置 ====================
EXTRACTION_CONFIG = {
    'entities': ['PERSON', 'ORG', 'DATE', 'MONEY', 'PERCENT', 'LOC'],
    'keywords_count': 20,
    'extract_dates': True,
    'extract_numbers': True,
}

# ==================== 路径配置 ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_CACHE_DIR = os.path.join(BASE_DIR, 'models', 'cache')
OUTPUT_DIR = os.path.join(BASE_DIR, 'outputs')

# 确保输出目录存在
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(MODELS_CACHE_DIR, exist_ok=True)
