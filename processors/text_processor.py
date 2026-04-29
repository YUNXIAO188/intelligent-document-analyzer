"""
文本处理器模块
负责文本预处理、清洗、分词等操作
"""

import re
import string
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class TextProcessor:
    """文本处理器"""
    
    def __init__(self, language: str = 'chinese'):
        """
        初始化文本处理器
        
        Args:
            language: 文本语言 ('chinese' 或 'english')
        """
        self.language = language
        self._init_tokenizer()
    
    def _init_tokenizer(self):
        """初始化分词器"""
        if self.language == 'chinese':
            try:
                import jieba
                self.tokenizer = jieba
                self.tokenize = self._tokenize_chinese
            except ImportError:
                logger.warning("jieba not installed. Chinese tokenization will be limited.")
                self.tokenize = self._tokenize_simple
        else:
            self.tokenize = self._tokenize_english
    
    def _tokenize_chinese(self, text: str) -> List[str]:
        """中文分词"""
        return list(self.tokenizer.cut(text))
    
    def _tokenize_english(self, text: str) -> List[str]:
        """英文分词"""
        # 简单的英文分词
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        return words
    
    def _tokenize_simple(self, text: str) -> List[str]:
        """简单分词（按空格和标点）"""
        # 移除标点符号
        text = text.translate(str.maketrans('', '', string.punctuation))
        return text.split()
    
    def clean_text(self, text: str, remove_punct: bool = True, 
                   remove_numbers: bool = False, 
                   lowercase: bool = True) -> str:
        """
        清洗文本
        
        Args:
            text: 原始文本
            remove_punct: 是否移除标点
            remove_numbers: 是否移除数字
            lowercase: 是否转为小写（英文）
            
        Returns:
            清洗后的文本
        """
        if not text:
            return ""
        
        # 移除多余空白
        text = re.sub(r'\s+', ' ', text)
        
        # 移除标点
        if remove_punct:
            if self.language == 'chinese':
                # 中文标点
                punct = '！？。，、；：""''（）【】《》〈〉…—～'
                for char in punct:
                    text = text.replace(char, '')
            text = text.translate(str.maketrans('', '', string.punctuation))
        
        # 移除数字
        if remove_numbers:
            text = re.sub(r'\d+', '', text)
        
        # 小写化
        if lowercase and self.language == 'english':
            text = text.lower()
        
        return text.strip()
    
    def extract_sentences(self, text: str) -> List[str]:
        """
        提取句子
        
        Args:
            text: 文本
            
        Returns:
            句子列表
        """
        if self.language == 'chinese':
            # 中文句子分割
            sentences = re.split(r'(?<=[。！？])\s*', text)
        else:
            # 英文句子分割
            sentences = re.split(r'(?<=[.!?])\s+', text)
        
        return [s.strip() for s in sentences if s.strip()]
    
    def chunk_text(self, text: str, chunk_size: int = 512, 
                   overlap: int = 50) -> List[str]:
        """
        将文本分块
        
        Args:
            text: 文本
            chunk_size: 块大小（字符数）
            overlap: 重叠字符数
            
        Returns:
            文本块列表
        """
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # 尝试在句子边界分割
            if end < len(text):
                # 找最后一个句号或换行
                last_break = max(
                    text.rfind('。', start, end),
                    text.rfind('.', start, end),
                    text.rfind('\n', start, end)
                )
                if last_break != -1 and last_break > start + chunk_size // 2:
                    end = last_break + 1
            
            chunks.append(text[start:end])
            start = end - overlap
        
        return chunks
    
    def extract_keywords_simple(self, text: str, top_n: int = 10) -> List[tuple]:
        """
        简单关键词提取（基于词频）
        
        Args:
            text: 文本
            top_n: 返回前N个关键词
            
        Returns:
            (关键词, 频率) 列表
        """
        import collections
        
        # 清洗和分词
        clean_text = self.clean_text(text, remove_punct=True, lowercase=True)
        tokens = self.tokenize(clean_text)
        
        # 移除停用词（简单版本）
        stop_words = self._get_stop_words()
        tokens = [t for t in tokens if t not in stop_words and len(t) > 1]
        
        # 统计词频
        counter = collections.Counter(tokens)
        return counter.most_common(top_n)
    
    def _get_stop_words(self) -> set:
        """获取停用词"""
        if self.language == 'chinese':
            # 常见中文停用词
            return {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', 
                    '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你'}
        else:
            # 常见英文停用词
            return {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 
                    'for', 'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were'}
    
    def process_document(self, document: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理整个文档
        
        Args:
            document: 文档数据（来自DocumentLoader）
            
        Returns:
            处理后的文档数据
        """
        processed_content = []
        
        if document['file_type'] == 'pdf':
            # 处理PDF
            for page in document['content']:
                text = page['text']
                sentences = self.extract_sentences(text)
                chunks = self.chunk_text(text)
                
                processed_content.append({
                    'page_number': page['page_number'],
                    'original_text': text,
                    'sentences': sentences,
                    'chunks': chunks,
                    'clean_text': self.clean_text(text)
                })
        
        elif document['file_type'] == 'docx':
            # 处理Word文档
            for para in document['content']:
                text = para['text']
                sentences = self.extract_sentences(text)
                chunks = self.chunk_text(text)
                
                processed_content.append({
                    'paragraph_number': para['paragraph_number'],
                    'original_text': text,
                    'sentences': sentences,
                    'chunks': chunks,
                    'style': para.get('style', 'Normal')
                })
        
        else:
            # 处理纯文本
            for line in document['content']:
                text = line['text']
                sentences = self.extract_sentences(text)
                chunks = self.chunk_text(text)
                
                processed_content.append({
                    'line_number': line['line_number'],
                    'original_text': text,
                    'sentences': sentences,
                    'chunks': chunks
                })
        
        # 更新文档数据
        document['processed_content'] = processed_content
        document['statistics'] = self._calculate_statistics(processed_content)
        
        return document
    
    def _calculate_statistics(self, processed_content: List[Dict]) -> Dict[str, Any]:
        """计算文档统计信息"""
        total_chars = sum(len(item['original_text']) for item in processed_content)
        total_sentences = sum(len(item['sentences']) for item in processed_content)
        total_chunks = sum(len(item['chunks']) for item in processed_content)
        
        return {
            'total_characters': total_chars,
            'total_sentences': total_sentences,
            'total_chunks': total_chunks,
            'average_sentence_length': total_chars / total_sentences if total_sentences > 0 else 0
        }
