# 快速开始指南

## 安装

1. 进入项目目录:
```bash
cd intelligent-document-analyzer
```

2. 安装依赖:
```bash
pip install -r requirements.txt
```

## 快速使用

### 方法1: 运行演示脚本

```bash
python run_demo.py
```

演示脚本会：
- 显示系统信息
- 演示文本处理功能
- 演示关键信息提取
- 分析示例文档并生成报告

### 方法2: 命令行使用

分析单个文档:
```bash
python main.py --input examples/sample_document.txt --format html
```

批量分析文件夹:
```bash
python main.py --input examples/ --batch --format json
```

### 方法3: Python代码调用

```python
from main import IntelligentDocumentAnalyzer
from utils.helpers import print_analysis_summary

# 初始化分析器
analyzer = IntelligentDocumentAnalyzer()

# 分析文档
result = analyzer.analyze_single_document(
    file_path='examples/sample_document.txt',
    output_format='html',
    generate_report=True
)

# 显示结果
print_analysis_summary(result)

# 清理资源
analyzer.cleanup()
```

## 查看结果

生成的报告保存在 `outputs/` 文件夹中：
- JSON格式: `analysis_report_YYYYMMDD_HHMMSS.json`
- HTML格式: `analysis_report_YYYYMMDD_HHMMSS.html`
- Markdown格式: `analysis_report_YYYYMMDD_HHMMSS.md`

## 示例输出

分析报告包含：
✓ 文档基本信息（路径、类型、分析时间）
✓ 统计信息（字符数、词数、句子数等）
✓ 文档摘要（由AI生成）
✓ 关键信息（邮箱、电话、日期、金额等）
✓ AI分析结果（命名实体识别）
✓ 文档结构分析

## 常见问题

**Q: 首次运行很慢？**
A: 首次运行需要下载AI模型，请耐心等待。

**Q: 如何查看HTML报告？**
A: 用浏览器打开 `outputs/` 文件夹中的 `.html` 文件。

**Q: 支持中文文档吗？**
A: 支持。系统会自动处理中文文本。

## 下一步

- 查看 `USAGE.md` 了解详细使用方法
- 修改 `config.py` 自定义配置
- 将自己的文档放入 `examples/` 文件夹进行测试
