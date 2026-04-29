"""
主程序入口 - 智能文档分析系统
"""

import os
import sys
import logging
import argparse
from pathlib import Path
from typing import List, Dict, Any

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import MODEL_CONFIG, PROCESSING_CONFIG, OUTPUT_CONFIG
from loaders.document_loader import DocumentLoader
from processors.text_processor import TextProcessor
from models.model_manager import ModelManager
from analyzers.document_analyzer import DocumentAnalyzer
from generators.report_generator import ReportGenerator

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class IntelligentDocumentAnalyzer:
    """智能文档分析系统主类"""
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        初始化系统
        
        Args:
            config: 自定义配置
        """
        self.config = config or {
            'model': MODEL_CONFIG,
            'processing': PROCESSING_CONFIG,
            'output': OUTPUT_CONFIG
        }
        
        # 初始化各个组件
        logger.info("Initializing Intelligent Document Analyzer...")
        
        self.document_loader = DocumentLoader()
        self.text_processor = TextProcessor(language='chinese')
        
        # 初始化模型管理器（可选）
        try:
            self.model_manager = ModelManager(
                config=self.config['model'],
                cache_dir=os.path.join(os.path.dirname(__file__), 'models', 'cache')
            )
        except Exception as e:
            logger.warning(f"Failed to initialize model manager: {e}")
            self.model_manager = None
        
        self.document_analyzer = DocumentAnalyzer(
            model_manager=self.model_manager,
            text_processor=self.text_processor
        )
        
        self.report_generator = ReportGenerator(
            output_dir=self.config['output'].get('output_dir', 'outputs')
        )
        
        logger.info("System initialized successfully")
    
    def analyze_single_document(self, file_path: str, 
                               output_format: str = 'json',
                               generate_report: bool = True) -> Dict[str, Any]:
        """
        分析单个文档
        
        Args:
            file_path: 文档路径
            output_format: 输出格式
            generate_report: 是否生成报告
            
        Returns:
            分析结果
        """
        logger.info(f"Analyzing document: {file_path}")
        
        try:
            # 1. 加载文档
            document = self.document_loader.load(file_path)
            logger.info(f"Document loaded: {file_path}")
            
            # 2. 处理文本
            document = self.text_processor.process_document(document)
            logger.info("Text processing completed")
            
            # 3. 分析文档
            analysis_result = self.document_analyzer.analyze_document(document)
            logger.info("Document analysis completed")
            
            # 4. 生成报告
            if generate_report:
                output_path = self.report_generator.generate_report(
                    analysis_result, 
                    format=output_format
                )
                analysis_result['output_path'] = output_path
                logger.info(f"Report generated: {output_path}")
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error analyzing document {file_path}: {e}")
            return {'error': str(e), 'file_path': file_path}
    
    def analyze_batch(self, file_paths: List[str], 
                     output_format: str = 'json',
                     generate_report: bool = True) -> List[Dict[str, Any]]:
        """
        批量分析文档
        
        Args:
            file_paths: 文档路径列表
            output_format: 输出格式
            generate_report: 是否生成报告
            
        Returns:
            分析结果列表
        """
        logger.info(f"Batch analyzing {len(file_paths)} documents")
        
        results = []
        for file_path in file_paths:
            result = self.analyze_single_document(
                file_path, 
                output_format=output_format,
                generate_report=generate_report
            )
            results.append(result)
        
        # 生成汇总报告
        if generate_report and len(results) > 1:
            summary_path = self._generate_batch_summary(results, output_format)
            logger.info(f"Batch summary generated: {summary_path}")
        
        return results
    
    def analyze_folder(self, folder_path: str,
                      output_format: str = 'json',
                      generate_report: bool = True,
                      recursive: bool = True) -> List[Dict[str, Any]]:
        """
        分析文件夹中的所有文档
        
        Args:
            folder_path: 文件夹路径
            output_format: 输出格式
            generate_report: 是否生成报告
            recursive: 是否递归处理子文件夹
            
        Returns:
            分析结果列表
        """
        logger.info(f"Analyzing folder: {folder_path}")
        
        # 收集所有支持的文档文件
        supported_extensions = ['.pdf', '.docx', '.txt', '.md']
        file_paths = []
        
        if recursive:
            for root, dirs, files in os.walk(folder_path):
                for file in files:
                    if any(file.lower().endswith(ext) for ext in supported_extensions):
                        file_paths.append(os.path.join(root, file))
        else:
            for file in os.listdir(folder_path):
                if any(file.lower().endswith(ext) for ext in supported_extensions):
                    file_paths.append(os.path.join(folder_path, file))
        
        logger.info(f"Found {len(file_paths)} documents to analyze")
        
        # 批量分析
        return self.analyze_batch(file_paths, output_format, generate_report)
    
    def _generate_batch_summary(self, results: List[Dict], output_format: str) -> str:
        """生成批量分析汇总报告"""
        summary = {
            'total_documents': len(results),
            'successful': sum(1 for r in results if 'error' not in r),
            'failed': sum(1 for r in results if 'error' in r),
            'results': results
        }
        
        timestamp = __import__('datetime').datetime.now().strftime('%Y%m%d_%H%M%S')
        output_filename = f"batch_summary_{timestamp}.{output_format}"
        
        if output_format == 'json':
            output_path = os.path.join(self.report_generator.output_dir, output_filename)
            with open(output_path, 'w', encoding='utf-8') as f:
                import json
                json.dump(summary, f, ensure_ascii=False, indent=2)
            return output_path
        else:
            # 默认生成JSON
            output_path = os.path.join(self.report_generator.output_dir, f"batch_summary_{timestamp}.json")
            with open(output_path, 'w', encoding='utf-8') as f:
                import json
                json.dump(summary, f, ensure_ascii=False, indent=2)
            return output_path
    
    def cleanup(self):
        """清理资源"""
        if self.model_manager:
            self.model_manager.cleanup()
        logger.info("System cleaned up")


def main():
    """命令行入口"""
    parser = argparse.ArgumentParser(
        description='智能文档分析系统 - 基于深度学习和自然语言处理'
    )
    
    parser.add_argument(
        '--input', '-i',
        required=True,
        help='输入文件或文件夹路径'
    )
    
    parser.add_argument(
        '--output', '-o',
        default=None,
        help='输出文件路径或目录'
    )
    
    parser.add_argument(
        '--format', '-f',
        choices=['json', 'html', 'markdown', 'md'],
        default='json',
        help='输出格式'
    )
    
    parser.add_argument(
        '--batch', '-b',
        action='store_true',
        help='批量处理模式（输入为文件夹）'
    )
    
    parser.add_argument(
        '--recursive', '-r',
        action='store_true',
        help='递归处理子文件夹'
    )
    
    parser.add_argument(
        '--no-report',
        action='store_true',
        help='不生成报告文件'
    )
    
    args = parser.parse_args()
    
    # 初始化分析器
    analyzer = IntelligentDocumentAnalyzer()
    
    try:
        # 判断输入类型
        if os.path.isfile(args.input):
            # 单个文件
            logger.info(f"Processing single file: {args.input}")
            result = analyzer.analyze_single_document(
                args.input,
                output_format=args.format,
                generate_report=not args.no_report
            )
            
            # 输出结果摘要
            if 'error' not in result:
                print("\n" + "="*50)
                print("分析完成！")
                print("="*50)
                print(f"文件: {args.input}")
                if 'summary' in result and 'text' in result['summary']:
                    print(f"\n摘要:\n{result['summary']['text']}")
                if 'output_path' in result:
                    print(f"\n报告已保存至: {result['output_path']}")
            else:
                print(f"\n分析失败: {result['error']}")
        
        elif os.path.isdir(args.input):
            # 文件夹
            logger.info(f"Processing folder: {args.input}")
            results = analyzer.analyze_folder(
                args.input,
                output_format=args.format,
                generate_report=not args.no_report,
                recursive=args.recursive
            )
            
            # 输出汇总
            print("\n" + "="*50)
            print("批量分析完成！")
            print("="*50)
            print(f"总文档数: {len(results)}")
            print(f"成功: {sum(1 for r in results if 'error' not in r)}")
            print(f"失败: {sum(1 for r in results if 'error' in r)}")
        
        else:
            print(f"错误: 输入路径不存在: {args.input}")
            sys.exit(1)
    
    finally:
        # 清理资源
        analyzer.cleanup()
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
