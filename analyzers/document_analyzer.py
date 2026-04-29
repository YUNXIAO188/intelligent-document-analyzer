"""
文档分析器 - 核心分析逻辑
"""

import re
import logging
from typing import Dict, Any, List
from datetime import datetime

logger = logging.getLogger(__name__)


class DocumentAnalyzer:
    """文档分析器"""
    
    def __init__(self, model_manager=None, text_processor=None):
        """
        初始化文档分析器
        
        Args:
            model_manager: 模型管理器实例
            text_processor: 文本处理器实例
        """
        self.model_manager = model_manager
        self.text_processor = text_processor
        
        # 编译正则表达式
        self.patterns = {
            'email': re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
            'phone': re.compile(r'(\+?\d{1,3}[-.\s]?)?(\(?\d{3}\)?[-.\s]?)?\d{3,4}[-.\s]?\d{4}'),
            'date': re.compile(r'\d{4}[-/年]\d{1,2}[-/月]\d{1,2}[日]?'),
            'money': re.compile(r'[$¥€£]\s?\d+(?:[,.]\d+)*(?:\s?[万亿]|[mb])?', re.IGNORECASE),
            'url': re.compile(r'https?://(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_\+.~#?&//=]*)'),
            'ip': re.compile(r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b'),
        }
    
    def analyze_document(self, document: Dict[str, Any]) -> Dict[str, Any]:
        """
        分析文档
        
        Args:
            document: 文档数据（来自DocumentLoader和TextProcessor）
            
        Returns:
            分析结果
        """
        logger.info(f"Analyzing document: {document.get('file_path', 'Unknown')}")
        
        # 提取所有文本
        full_text = self._extract_full_text(document)
        
        # 分析结果
        analysis_result = {
            'document_info': {
                'file_path': document.get('file_path'),
                'file_type': document.get('file_type'),
                'analysis_time': datetime.now().isoformat(),
            },
            'summary': {},
            'key_info': {},
            'structure': {},
            'statistics': {},
            'ai_analysis': {}
        }
        
        # 基础统计
        analysis_result['statistics'] = self._calculate_statistics(full_text, document)
        
        # 结构分析
        analysis_result['structure'] = self._analyze_structure(document)
        
        # 关键信息提取
        analysis_result['key_info'] = self._extract_key_info(full_text)
        
        # AI分析（如果模型管理器可用）
        if self.model_manager:
            analysis_result['ai_analysis'] = self._perform_ai_analysis(full_text)
        
        # 生成摘要
        if self.model_manager:
            analysis_result['summary'] = self._generate_summary(full_text)
        
        logger.info(f"Document analysis completed")
        
        return analysis_result
    
    def _extract_full_text(self, document: Dict[str, Any]) -> str:
        """提取完整文本"""
        full_text = ""
        
        if 'processed_content' in document:
            # 使用处理后的内容
            for item in document['processed_content']:
                full_text += item.get('original_text', '') + ' '
        elif 'raw_text' in document:
            # 使用原始文本
            full_text = document['raw_text']
        else:
            # 从原始内容提取
            for item in document.get('content', []):
                if isinstance(item, dict):
                    full_text += item.get('text', '') + ' '
                elif isinstance(item, str):
                    full_text += item + ' '
        
        return full_text.strip()
    
    def _calculate_statistics(self, text: str, document: Dict) -> Dict[str, Any]:
        """计算文本统计信息"""
        stats = {
            'character_count': len(text),
            'word_count': len(text.split()),
            'sentence_count': len(re.split(r'[。！？.!?]', text)),
            'paragraph_count': text.count('\n\n') + 1,
        }
        
        # 添加文档特定统计
        if 'statistics' in document:
            stats.update(document['statistics'])
        
        return stats
    
    def _analyze_structure(self, document: Dict[str, Any]) -> Dict[str, Any]:
        """分析文档结构"""
        structure = {
            'type': document.get('file_type'),
            'has_tables': False,
            'has_images': False,
            'section_count': 0,
            'headings': []
        }
        
        # PDF结构分析
        if document.get('file_type') == 'pdf':
            structure['page_count'] = len(document.get('content', []))
        
        # Word文档结构分析
        elif document.get('file_type') == 'docx':
            headings = []
            for item in document.get('content', []):
                if item.get('style', '').startswith('Heading'):
                    headings.append({
                        'level': item['style'].replace('Heading ', ''),
                        'text': item['text']
                    })
            
            structure['headings'] = headings
            structure['section_count'] = len(headings)
            
            # 检查表格
            if 'tables' in document.get('metadata', {}):
                structure['has_tables'] = True
                structure['table_count'] = len(document['metadata']['tables'])
        
        return structure
    
    def _extract_key_info(self, text: str) -> Dict[str, Any]:
        """提取关键信息"""
        key_info = {
            'emails': [],
            'phones': [],
            'dates': [],
            'urls': [],
            'money_amounts': [],
            'ips': []
        }
        
        # 使用正则表达式提取
        for key, pattern in self.patterns.items():
            matches = pattern.findall(text)
            if matches:
                # 去重
                if isinstance(matches[0], tuple):
                    # 如果匹配结果是元组（包含分组），取第一个分组
                    key_info[key] = list(set([m[0] if m else '' for m in matches]))
                else:
                    key_info[key] = list(set(matches))
        
        # 移除空值
        key_info = {k: [v for v in vals if v] for k, vals in key_info.items()}
        
        return key_info
    
    def _perform_ai_analysis(self, text: str) -> Dict[str, Any]:
        """执行AI分析"""
        ai_result = {}
        
        try:
            # 实体识别
            entities = self.model_manager.extract_entities(text[:2000])  # 限制长度
            if entities:
                # 整理实体
                entity_dict = {}
                for entity in entities:
                    label = entity['entity']
                    word = entity['word']
                    
                    if label not in entity_dict:
                        entity_dict[label] = []
                    
                    if word not in entity_dict[label]:
                        entity_dict[label].append(word)
                
                ai_result['entities'] = entity_dict
            
        except Exception as e:
            logger.error(f"Error in AI analysis: {e}")
        
        return ai_result
    
    def _generate_summary(self, text: str) -> Dict[str, Any]:
        """生成摘要"""
        summary_result = {}
        
        try:
            # 生成摘要
            summary = self.model_manager.summarize_text(text[:3000])  # 限制输入长度
            
            summary_result = {
                'text': summary,
                'length': len(summary) if summary else 0,
                'compression_ratio': len(summary) / len(text) if text else 0
            }
            
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            summary_result = {
                'text': text[:200] + '...' if len(text) > 200 else text,
                'error': str(e)
            }
        
        return summary_result
    
    def batch_analyze(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """批量分析文档"""
        results = []
        
        for doc in documents:
            try:
                result = self.analyze_document(doc)
                results.append(result)
            except Exception as e:
                logger.error(f"Error analyzing document {doc.get('file_path')}: {e}")
                results.append({'error': str(e), 'file_path': doc.get('file_path')})
        
        return results
