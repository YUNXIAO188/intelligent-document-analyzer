"""
模型管理器 - 负责AI模型的加载和管理
"""

import os
import logging
from typing import Dict, Any, Optional, List
import torch
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM

logger = logging.getLogger(__name__)


class ModelManager:
    """AI模型管理器"""
    
    def __init__(self, config: Dict[str, Any], cache_dir: str = None):
        """
        初始化模型管理器
        
        Args:
            config: 模型配置字典
            cache_dir: 模型缓存目录
        """
        self.config = config
        self.cache_dir = cache_dir
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.models = {}
        self.pipelines = {}
        
        logger.info(f"ModelManager initialized. Device: {self.device}")
    
    def get_summarization_pipeline(self, model_name: str = None):
        """
        获取摘要生成pipeline
        
        Args:
            model_name: 模型名称，如果为None则使用配置中的默认模型
            
        Returns:
            transformers pipeline对象
        """
        model_key = f"summarization_{model_name or 'default'}"
        
        if model_key not in self.pipelines:
            model_name = model_name or self.config.get('summary', {}).get('model_name', 'facebook/bart-large-cnn')
            
            logger.info(f"Loading summarization model: {model_name}")
            
            try:
                self.pipelines[model_key] = pipeline(
                    'summarization',
                    model=model_name,
                    device=0 if self.device.type == 'cuda' else -1,
                    model_kwargs={'cache_dir': self.cache_dir}
                )
                logger.info(f"Summarization model loaded: {model_name}")
            except Exception as e:
                logger.error(f"Failed to load summarization model: {e}")
                return None
        
        return self.pipelines.get(model_key)
    
    def get_ner_pipeline(self, model_name: str = None):
        """
        获取命名实体识别pipeline
        
        Args:
            model_name: 模型名称
            
        Returns:
            transformers pipeline对象
        """
        model_key = f"ner_{model_name or 'default'}"
        
        if model_key not in self.pipelines:
            model_name = model_name or self.config.get('ner', {}).get('model_name')
            
            if model_name:
                logger.info(f"Loading NER model: {model_name}")
                
                try:
                    self.pipelines[model_key] = pipeline(
                        'ner',
                        model=model_name,
                        device=0 if self.device.type == 'cuda' else -1,
                        model_kwargs={'cache_dir': self.cache_dir}
                    )
                    logger.info(f"NER model loaded: {model_name}")
                except Exception as e:
                    logger.error(f"Failed to load NER model: {e}")
                    return None
        
        return self.pipelines.get(model_key)
    
    def summarize_text(self, text: str, max_length: int = 150, min_length: int = 30) -> str:
        """
        生成文本摘要
        
        Args:
            text: 待摘要文本
            max_length: 摘要最大长度
            min_length: 摘要最小长度
            
        Returns:
            摘要文本
        """
        if not text or len(text.strip()) < 50:
            return text
        
        try:
            summarizer = self.get_summarization_pipeline()
            
            if summarizer is None:
                # 如果模型不可用，返回一个简单的截断版本
                return text[:max_length] + '...' if len(text) > max_length else text
            
            # 如果文本太长，分块处理
            max_input_length = 1024
            if len(text) > max_input_length:
                # 简单分块
                chunks = [text[i:i+max_input_length] for i in range(0, len(text), max_input_length)]
                summaries = []
                
                for chunk in chunks[:3]:  # 最多处理3个块
                    result = summarizer(chunk, max_length=max_length//3, 
                                       min_length=min_length//3, 
                                       do_sample=False)
                    summaries.append(result[0]['summary_text'])
                
                return ' '.join(summaries)
            else:
                result = summarizer(text, max_length=max_length, 
                                   min_length=min_length, do_sample=False)
                return result[0]['summary_text']
                
        except Exception as e:
            logger.error(f"Error in summarization: {e}")
            # 返回一个简单的截断版本
            return text[:max_length] + '...' if len(text) > max_length else text
    
    def extract_entities(self, text: str) -> List[Dict]:
        """
        提取命名实体
        
        Args:
            text: 文本
            
        Returns:
            实体列表
        """
        try:
            ner_pipeline = self.get_ner_pipeline()
            
            if ner_pipeline is None:
                logger.warning("NER pipeline not available")
                return []
            
            # 分块处理长文本
            max_length = 512
            if len(text) > max_length:
                chunks = [text[i:i+max_length] for i in range(0, len(text), max_length)]
                entities = []
                
                for chunk in chunks[:3]:  # 最多处理3个块
                    result = ner_pipeline(chunk)
                    entities.extend(result)
                
                return entities
            else:
                return ner_pipeline(text)
                
        except Exception as e:
            logger.error(f"Error in NER: {e}")
            return []
    
    def cleanup(self):
        """清理模型，释放内存"""
        self.models.clear()
        self.pipelines.clear()
        
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        logger.info("Model manager cleaned up")
