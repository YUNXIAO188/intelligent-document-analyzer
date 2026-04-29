"""
演示脚本 - 智能文档分析系统
用于演示系统功能和生成示例报告
"""

import os
import sys
import logging

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import IntelligentDocumentAnalyzer
from utils.helpers import print_analysis_summary, batch_print_summary

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def demo_single_document():
    """演示1: 分析单个文档"""
    print("\n" + "="*70)
    print("演示1: 单个文档分析")
    print("="*70 + "\n")
    
    # 初始化分析器
    logger.info("正在初始化智能文档分析系统...")
    analyzer = IntelligentDocumentAnalyzer()
    
    # 示例文档路径
    example_file = os.path.join('examples', 'sample_document.txt')
    
    if not os.path.exists(example_file):
        print(f"❌ 示例文件不存在: {example_file}")
        print("请先创建示例文档")
        return
    
    print(f"📄 正在分析文档: {example_file}\n")
    
    try:
        # 分析文档 - JSON格式
        print("1. 生成JSON格式报告...")
        result_json = analyzer.analyze_single_document(
            file_path=example_file,
            output_format='json',
            generate_report=True
        )
        if 'output_path' in result_json:
            print(f"   ✓ JSON报告已保存: {result_json['output_path']}\n")
        
        # 分析文档 - HTML格式
        print("2. 生成HTML格式报告...")
        result_html = analyzer.analyze_single_document(
            file_path=example_file,
            output_format='html',
            generate_report=True
        )
        if 'output_path' in result_html:
            print(f"   ✓ HTML报告已保存: {result_html['output_path']}\n")
        
        # 分析文档 - Markdown格式
        print("3. 生成Markdown格式报告...")
        result_md = analyzer.analyze_single_document(
            file_path=example_file,
            output_format='markdown',
            generate_report=True
        )
        if 'output_path' in result_md:
            print(f"   ✓ Markdown报告已保存: {result_md['output_path']}\n")
        
        # 显示分析摘要
        print_analysis_summary(result_json)
        
    except Exception as e:
        print(f"❌ 分析失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        analyzer.cleanup()


def demo_text_processing():
    """演示2: 文本处理功能"""
    print("\n" + "="*70)
    print("演示2: 文本处理功能")
    print("="*70 + "\n")
    
    from processors.text_processor import TextProcessor
    
    processor = TextProcessor(language='chinese')
    
    # 测试文本
    test_text = """智能文档分析系统是一个基于深度学习和自然语言处理的强大工具。
    它可以自动处理大量文档，提取关键信息并生成高质量的摘要报告。"""
    
    print(f"原始文本:\n{test_text}\n")
    
    # 1. 清洗文本
    print("1. 文本清洗:")
    cleaned = processor.clean_text(test_text)
    print(f"   清洗后: {cleaned}\n")
    
    # 2. 句子分割
    print("2. 句子分割:")
    sentences = processor.extract_sentences(test_text)
    for i, sent in enumerate(sentences, 1):
        print(f"   句子{i}: {sent}")
    print()
    
    # 3. 中文分词
    print("3. 中文分词:")
    tokens = processor.tokenize(test_text)
    print(f"   分词结果（前15个）: {tokens[:15]}\n")
    
    # 4. 关键词提取
    print("4. 关键词提取:")
    keywords = processor.extract_keywords_simple(test_text, top_n=10)
    print("   关键词排名:")
    for word, freq in keywords:
        print(f"   - {word}: {freq}次")
    print()


def demo_key_info_extraction():
    """演示3: 关键信息提取"""
    print("\n" + "="*70)
    print("演示3: 关键信息提取")
    print("="*70 + "\n")
    
    from analyzers.document_analyzer import DocumentAnalyzer
    
    analyzer = DocumentAnalyzer()
    
    # 测试文本
    test_text = """
    联系方式:
    邮箱: zhangsan@example.com, lisi@company.com
    电话: 138-0000-0000, +86 10 8888 8888
    日期: 2024-01-15, 2024年6月30日
    网址: https://www.example.com
    金额: ¥500,000元, $10,000
    """
    
    print(f"测试文本:\n{test_text}\n")
    print("提取的关键信息:")
    
    key_info = analyzer._extract_key_info(test_text)
    
    for category, items in key_info.items():
        if items:
            print(f"\n{category.upper()}:")
            for item in items:
                print(f"  - {item}")
    
    print("\n")


def demo_system_info():
    """显示系统信息"""
    print("\n" + "="*70)
    print("智能文档分析系统 - 功能演示")
    print("="*70 + "\n")
    
    print("📊 系统组件:")
    print("  1. 文档加载器 (DocumentLoader)")
    print("     - 支持格式: PDF, DOCX, TXT, MD")
    print("     - 自动编码检测和文本提取")
    print("  2. 文本处理器 (TextProcessor)")
    print("     - 中文分词 (jieba)")
    print("     - 文本清洗和标准化")
    print("     - 句子分割和关键词提取")
    print("  3. 模型管理器 (ModelManager)")
    print("     - 摘要生成 (BART, T5)")
    print("     - 命名实体识别 (BERT)")
    print("     - GPU加速支持")
    print("  4. 文档分析器 (DocumentAnalyzer)")
    print("     - 文档结构分析")
    print("     - 关键信息提取")
    print("     - AI智能分析")
    print("  5. 报告生成器 (ReportGenerator)")
    print("     - JSON格式报告")
    print("     - HTML格式报告")
    print("     - Markdown格式报告")
    
    print("\n📋 使用方法:")
    print("  命令行模式:")
    print("    python main.py --input document.pdf --format html")
    print("    python main.py --input ./documents/ --batch")
    print("  Python API:")
    print("    from main import IntelligentDocumentAnalyzer")
    print("    analyzer = IntelligentDocumentAnalyzer()")
    print("    result = analyzer.analyze_single_document('doc.pdf')")
    
    print("\n📁 输出目录:")
    output_dir = os.path.join(os.path.dirname(__file__), 'outputs')
    if os.path.exists(output_dir):
        files = os.listdir(output_dir)
        if files:
            print(f"  已生成的报告({len(files)}个):")
            for f in files[:5]:
                print(f"    - {f}")
            if len(files) > 5:
                print(f"    ... 还有{len(files)-5}个文件")
        else:
            print("  暂无生成的报告")
    else:
        print("  输出目录尚未创建")
    
    print("\n" + "="*70 + "\n")


def main():
    """主演示函数"""
    try:
        # 显示系统信息
        demo_system_info()
        
        # 运行演示
        print("请选择要演示的功能:")
        print("  1. 单个文档分析")
        print("  2. 文本处理功能")
        print("  3. 关键信息提取")
        print("  4. 运行所有演示")
        print("  5. 退出")
        
        choice = input("\n请选择 (1-5): ").strip()
        
        if choice == '1':
            demo_single_document()
        elif choice == '2':
            demo_text_processing()
        elif choice == '3':
            demo_key_info_extraction()
        elif choice == '4':
            demo_text_processing()
            demo_key_info_extraction()
            demo_single_document()
        elif choice == '5':
            print("\n👋 感谢使用智能文档分析系统！")
            return
        else:
            print("\n❌ 无效选择")
        
        print("\n✅ 演示完成！")
        print("请查看 outputs/ 文件夹中的分析报告\n")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  演示被用户中断")
    except Exception as e:
        print(f"\n❌ 演示过程中出现错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
