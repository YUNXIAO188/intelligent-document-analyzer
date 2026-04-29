"""
文档加载器模块
支持多种文档格式的加载：PDF, DOCX, TXT, MD等
"""

import os
import re
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class BaseDocumentLoader(ABC):
    """文档加载器基类"""
    
    @abstractmethod
    def load(self, file_path: str) -> Dict[str, Any]:
        """
        加载文档并返回结构化数据
        
        Args:
            file_path: 文档路径
            
        Returns:
            包含文档内容、元数据等的字典
        """
        pass
    
    @abstractmethod
    def supports(self, file_path: str) -> bool:
        """检查是否支持该文件格式"""
        pass


class PDFLoader(BaseDocumentLoader):
    """PDF文档加载器"""
    
    def __init__(self):
        try:
            import PyPDF2
            self.available = True
        except ImportError:
            logger.warning("PyPDF2 not installed. PDF loading will be limited.")
            self.available = False
    
    def load(self, file_path: str) -> Dict[str, Any]:
        """加载PDF文档"""
        if not self.available:
            raise ImportError("PyPDF2 is required for PDF loading")
        
        import PyPDF2
        
        content = []
        metadata = {}
        
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                # 提取元数据
                if pdf_reader.metadata:
                    metadata = dict(pdf_reader.metadata)
                
                # 提取文本
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    text = page.extract_text()
                    if text.strip():
                        content.append({
                            'page_number': page_num,
                            'text': text,
                            'char_count': len(text)
                        })
                
                metadata['page_count'] = len(pdf_reader.pages)
                
        except Exception as e:
            logger.error(f"Error loading PDF {file_path}: {e}")
            raise
        
        return {
            'content': content,
            'metadata': metadata,
            'file_type': 'pdf',
            'file_path': file_path
        }
    
    def supports(self, file_path: str) -> bool:
        return file_path.lower().endswith('.pdf')


class DOCXLoader(BaseDocumentLoader):
    """Word文档加载器"""
    
    def __init__(self):
        try:
            import docx
            self.available = True
        except ImportError:
            logger.warning("python-docx not installed. DOCX loading will be unavailable.")
            self.available = False
    
    def load(self, file_path: str) -> Dict[str, Any]:
        """加载DOCX文档"""
        if not self.available:
            raise ImportError("python-docx is required for DOCX loading")
        
        from docx import Document
        
        try:
            doc = Document(file_path)
            
            content = []
            metadata = {}
            
            # 提取核心属性
            if doc.core_properties:
                metadata = {
                    'title': doc.core_properties.title,
                    'author': doc.core_properties.author,
                    'created': str(doc.core_properties.created) if doc.core_properties.created else None,
                    'modified': str(doc.core_properties.modified) if doc.core_properties.modified else None,
                }
            
            # 提取段落
            for para_num, paragraph in enumerate(doc.paragraphs, 1):
                if paragraph.text.strip():
                    content.append({
                        'paragraph_number': para_num,
                        'text': paragraph.text,
                        'style': paragraph.style.name if paragraph.style else 'Normal'
                    })
            
            # 提取表格
            tables = []
            for table_num, table in enumerate(doc.tables, 1):
                table_data = []
                for row in table.rows:
                    row_data = [cell.text for cell in row.cells]
                    table_data.append(row_data)
                tables.append({
                    'table_number': table_num,
                    'data': table_data
                })
            
            if tables:
                metadata['tables'] = tables
                
        except Exception as e:
            logger.error(f"Error loading DOCX {file_path}: {e}")
            raise
        
        return {
            'content': content,
            'metadata': metadata,
            'file_type': 'docx',
            'file_path': file_path
        }
    
    def supports(self, file_path: str) -> bool:
        return file_path.lower().endswith('.docx')


class TXTLoader(BaseDocumentLoader):
    """纯文本文档加载器"""
    
    def __init__(self):
        self.encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1', 'cp1252']
    
    def load(self, file_path: str) -> Dict[str, Any]:
        """加载TXT文档"""
        content = None
        metadata = {'encoding': None}
        
        # 尝试不同的编码
        for encoding in self.encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as file:
                    text = file.read()
                    content = text
                    metadata['encoding'] = encoding
                    break
            except UnicodeDecodeError:
                continue
        
        if content is None:
            raise ValueError(f"Could not decode file: {file_path}")
        
        # 按行分割
        lines = content.split('\n')
        content_structured = [
            {'line_number': i+1, 'text': line}
            for i, line in enumerate(lines)
        ]
        
        metadata['line_count'] = len(lines)
        metadata['char_count'] = len(content)
        
        return {
            'content': content_structured,
            'raw_text': content,
            'metadata': metadata,
            'file_type': 'txt',
            'file_path': file_path
        }
    
    def supports(self, file_path: str) -> bool:
        return file_path.lower().endswith(('.txt', '.md', '.log', '.csv'))


class DocumentLoader:
    """统一文档加载器"""
    
    def __init__(self):
        self.loaders = [
            PDFLoader(),
            DOCXLoader(),
            TXTLoader(),
        ]
    
    def load(self, file_path: str) -> Dict[str, Any]:
        """
        加载文档
        
        Args:
            file_path: 文档路径
            
        Returns:
            文档数据字典
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # 找到合适的加载器
        for loader in self.loaders:
            if loader.supports(file_path):
                logger.info(f"Loading {file_path} with {loader.__class__.__name__}")
                return loader.load(file_path)
        
        raise ValueError(f"Unsupported file format: {file_path}")
    
    def batch_load(self, file_paths: List[str]) -> List[Dict[str, Any]]:
        """批量加载文档"""
        results = []
        for file_path in file_paths:
            try:
                doc = self.load(file_path)
                results.append(doc)
            except Exception as e:
                logger.error(f"Failed to load {file_path}: {e}")
                results.append({'error': str(e), 'file_path': file_path})
        
        return results
