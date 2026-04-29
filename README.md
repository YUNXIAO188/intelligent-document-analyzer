# 智能文档分析系统

一个基于深度学习和自然语言处理的智能文档分析系统，能够自动化处理大量文档，提取关键数据并生成报告。

## 功能特性

- 📄 **多格式支持**: PDF, DOCX, TXT, MD等文档格式
- 🔍 **智能分析**: 使用最新的AI模型识别文档结构
- 📊 **关键信息提取**: 自动提取实体、关键词、日期等重要信息
- 📝 **智能摘要**: 生成高质量的文章摘要
- 📋 **报告生成**: 自动生成结构化的分析报告
- 🚀 **批量处理**: 支持批量处理多个文档

## 技术栈

- **NLP模型**: Transformers (BERT, GPT, T5等)
- **文档处理**: PyPDF2, python-docx, NLTK
- **深度学习**: PyTorch/TensorFlow
- **报告生成**: Jinja2, Markdown

## 安装

```bash
pip install -r requirements.txt
```

## 使用方法

### 基本使用

```python
from main import DocumentAnalyzer

# 初始化分析器
analyzer = DocumentAnalyzer()

# 分析单个文档
result = analyzer.analyze("path/to/document.pdf")

# 批量分析
results = analyzer.batch_analyze("path/to/documents/folder")
```

### 命令行使用

```bash
# 分析单个文件
python main.py --input document.pdf --output report.json

# 批量分析
python main.py --input ./documents/ --output results/

# 生成详细报告
python main.py --input document.pdf --report --format html
```

## 项目结构

```
intelligent-document-analyzer/
├── main.py                     # 主程序入口
├── config.py                   # 配置文件
├── loaders/                    # 文档加载器
│   ├── document_loader.py
│   └── format_handlers.py
├── processors/                 # 文本处理器
│   ├── text_processor.py
│   └── preprocessor.py
├── analyzers/                  # 文档分析器
│   ├── document_analyzer.py
│   └── structure_analyzer.py
├── extractors/                 # 信息提取器
│   ├── key_info_extractor.py
│   └── entity_extractor.py
├── generators/                 # 生成器
│   ├── summary_generator.py
│   └── report_generator.py
├── utils/                      # 工具函数
│   ├── helpers.py
│   └── visualizer.py
├── models/                     # 模型相关
│   └── model_manager.py
├── outputs/                    # 输出目录
└── requirements.txt
```

## 配置

在 `config.py` 中配置：
- 模型选择（如 BERT, GPT-3, T5等）
- 处理参数
- 输出格式

## 输出示例

系统会生成包含以下内容的报告：
- 文档摘要
- 关键信息（实体、日期、金额等）
- 文档结构分析
- 关键词提取
- 情感分析
- 主题建模

## 许可证

MIT License
