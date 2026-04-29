# 智能文档分析系统 - 使用指南

## 系统概述

这是一个基于深度学习和自然语言处理的智能文档分析系统，能够自动化地处理大量文档，提取关键数据并生成报告。

## 核心功能

### 1. 多格式文档支持
- **PDF文档** (.pdf)
- **Word文档** (.docx)
- **纯文本** (.txt, .md, .log)
- **网页文件** (.html, .htm)

### 2. 智能分析能力
- **文档结构识别**: 自动识别文档的章节、段落、表格等结构
- **关键信息提取**: 提取邮箱、电话、日期、金额、URL等关键信息
- **命名实体识别**: 识别人物、组织、地点等实体
- **智能摘要**: 使用AI模型生成高质量的文档摘要

### 3. 报告生成
支持多种格式的分析报告：
- **JSON格式**: 结构化数据，便于程序处理
- **HTML格式**: 网页格式，便于浏览和分享
- **Markdown格式**: 轻量级标记语言，便于编辑

## 安装步骤

### 1. 安装Python依赖

```bash
cd intelligent-document-analyzer
pip install -r requirements.txt
```

### 2. 下载AI模型（可选）

系统首次运行时会自动下载所需的AI模型。如果想提前下载，可以运行：

```python
from transformers import pipeline

# 下载摘要生成模型
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

# 下载NER模型
ner = pipeline("ner", model="dbmdz/bert-large-cased-finetuned-conll03-english")
```

## 使用方法

### 方法一：命令行使用

#### 分析单个文档

```bash
# 基本使用
python main.py --input document.pdf

# 指定输出格式
python main.py --input document.pdf --format html

# 指定输出文件
python main.py --input document.pdf --output report.html
```

#### 批量分析文件夹

```bash
# 分析整个文件夹
python main.py --input ./documents/ --batch

# 递归分析子文件夹
python main.py --input ./documents/ --batch --recursive

# 指定输出格式
python main.py --input ./documents/ --batch --format markdown
```

#### 命令行参数说明

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `--input` | `-i` | 输入文件或文件夹路径 | 必需 |
| `--output` | `-o` | 输出文件路径或目录 | None |
| `--format` | `-f` | 输出格式 (json/html/markdown) | json |
| `--batch` | `-b` | 批量处理模式 | False |
| `--recursive` | `-r` | 递归处理子文件夹 | False |
| `--no-report` | | 不生成报告文件 | False |

### 方法二：Python代码调用

#### 基本使用

```python
from main import IntelligentDocumentAnalyzer

# 初始化分析器
analyzer = IntelligentDocumentAnalyzer()

# 分析单个文档
result = analyzer.analyze_single_document(
    file_path='document.pdf',
    output_format='json',
    generate_report=True
)

# 打印结果摘要
from utils.helpers import print_analysis_summary
print_analysis_summary(result)
```

#### 批量分析

```python
# 分析文件夹
results = analyzer.analyze_folder(
    folder_path='./documents/',
    output_format='html',
    generate_report=True,
    recursive=True
)

# 打印批量分析摘要
from utils.helpers import batch_print_summary
batch_print_summary(results)
```

#### 自定义配置

```python
# 自定义配置
custom_config = {
    'model': {
        'summary': {
            'model_name': 'facebook/bart-large-cnn',
            'max_length': 200,
            'min_length': 50
        }
    },
    'processing': {
        'device': 'cuda'  # 使用GPU加速
    },
    'output': {
        'output_dir': 'my_outputs',
        'default_format': 'html'
    }
}

# 使用自定义配置
analyzer = IntelligentDocumentAnalyzer(config=custom_config)
```

## 输出说明

### 分析报告内容

分析报告包含以下部分：

1. **文档信息**
   - 文件路径
   - 文件类型
   - 分析时间

2. **统计信息**
   - 字符数
   - 词数
   - 句子数
   - 段落数

3. **文档摘要**
   - AI生成的文档摘要

4. **关键信息**
   - 邮箱地址
   - 电话号码
   - 日期
   - 金额
   - URL
   - IP地址

5. **AI分析结果**
   - 命名实体识别结果
   - 实体类型统计

6. **文档结构**
   - 页面数（PDF）
   - 标题列表（Word）
   - 表格数量

### JSON输出示例

```json
{
  "document_info": {
    "file_path": "document.pdf",
    "file_type": "pdf",
    "analysis_time": "2024-01-15T10:30:00"
  },
  "statistics": {
    "character_count": 5000,
    "word_count": 800,
    "sentence_count": 50,
    "paragraph_count": 10
  },
  "summary": {
    "text": "本文档主要讨论了...",
    "length": 150,
    "compression_ratio": 0.3
  },
  "key_info": {
    "emails": ["example@email.com"],
    "dates": ["2024-01-15"],
    "phones": ["+86 138 0000 0000"]
  },
  "ai_analysis": {
    "entities": {
      "PER": ["张三", "李四"],
      "ORG": ["ABC公司"]
    }
  }
}
```

## 高级功能

### 1. 使用GPU加速

如果系统安装了CUDA和GPU版本的PyTorch，可以自动使用GPU加速模型推理：

```python
import torch
print(f"Using device: {'CUDA' if torch.cuda.is_available() else 'CPU'}")
```

### 2. 自定义模型

可以替换默认的AI模型：

```python
# 使用中文摘要模型
analyzer = IntelligentDocumentAnalyzer()
analyzer.model_manager.get_summarization_pipeline(
    model_name='uer/pegasus-chinese-title-generation'
)
```

### 3. 批量处理优化

对于大量文档，可以调整批处理大小：

```python
# 在config.py中修改
PROCESSING_CONFIG = {
    'batch_size': 16,  # 增大批处理大小
    'device': 'cuda'
}
```

## 常见问题

### Q1: 模型下载失败怎么办？

A: 可以设置代理或使用国内镜像：

```bash
export HF_ENDPOINT=https://hf-mirror.com
```

### Q2: 内存不足怎么办？

A: 可以：
1. 使用较小的模型
2. 减小批处理大小
3. 使用CPU模式（速度较慢但内存占用小）

### Q3: 中文文档支持如何？

A: 系统支持中文文档，但需要下载中文模型：

```python
# 在config.py中修改
MODEL_CONFIG = {
    'summary': {
        'model_name': 'uer/pegasus-chinese-title-generation'
    }
}
```

## 性能优化建议

1. **使用GPU**: 如果有NVIDIA GPU，安装CUDA版本PyTorch可显著提升速度
2. **批处理**: 批量处理多个文档比逐个处理更高效
3. **模型缓存**: 首次下载的模型会缓存，后续使用无需重新下载
4. **选择合适的模型**: 根据需求选择速度和精度平衡的模型

## 技术支持

如有问题，请查看：
- 日志文件（控制台输出）
- GitHub Issues
- 文档和注释

## 许可证

MIT License - 可自由使用和修改
