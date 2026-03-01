#!/usr/bin/env python3
"""
Markdown to PDF Converter
基于 openleaf-markdown-pdf 简化实现，用于将 Markdown 报告转换为 PDF 格式。

功能特性：
- 支持目录生成（TOC）
- 支持页眉页脚
- 支持数学公式（KaTeX）
- 支持代码高亮（Pygments）
- 支持表格
- 支持分页控制

使用方法：
    python md_to_pdf.py --input report.md --output report.pdf
    python md_to_pdf.py --input report.md --output report.pdf --css custom_style.css
"""

import argparse
import codecs
from datetime import date
from pathlib import Path
from typing import Optional

import markdown
from bs4 import BeautifulSoup
from weasyprint import HTML


class MarkdownToPDFConverter:
    """Markdown 转 PDF 转换器"""

    def __init__(self):
        self.markdown_content: Optional[str] = None
        self.html_content: Optional[str] = None
        self.meta: dict = {}

    def load_markdown(self, path: str) -> "MarkdownToPDFConverter":
        """从文件路径加载 Markdown 内容"""
        with codecs.open(path, mode="r", encoding="utf-8") as f:
            self.markdown_content = f.read()
        return self

    def set_markdown(self, content: str) -> "MarkdownToPDFConverter":
        """直接设置 Markdown 内容"""
        self.markdown_content = content
        return self

    def preprocess_markdown(self) -> "MarkdownToPDFConverter":
        """预处理 Markdown 内容"""
        if not self.markdown_content:
            raise ValueError("No markdown content loaded")

        # 处理特殊标记
        self.markdown_content = self.markdown_content.replace("!!!", "\n!!!")

        # 日期替换
        self.markdown_content = self.markdown_content.replace(
            "\\today", date.today().strftime("%Y-%m-%d")
        )

        # 分页标记
        self.markdown_content = self.markdown_content.replace(
            "\\page-break", '<div class="page-break"></div>'
        )

        # 无页眉标记
        self.markdown_content = self.markdown_content.replace(
            "\\no-header", '<div class="no-header"></div>'
        )

        return self

    def convert_to_html(self) -> "MarkdownToPDFConverter":
        """将 Markdown 转换为 HTML"""
        if not self.markdown_content:
            raise ValueError("No markdown content loaded")

        # 配置 Markdown 扩展
        extensions = [
            "extra",           # 支持表格、代码块等
            "tables",          # 表格支持
            "fenced_code",     # 围栏代码块
            "codehilite",      # 代码高亮
            "toc",             # 目录生成
            "meta",            # 元数据支持
            "admonition",      # 提示框
            "attr_list",       # 属性列表
            "def_list",        # 定义列表
            "footnotes",       # 脚注
            "smarty",          # 智能排版
        ]

        # 尝试添加 KaTeX 支持（如果已安装）
        try:
            import markdown_katex
            extensions.append("markdown_katex")
        except ImportError:
            pass

        md = markdown.Markdown(extensions=extensions)
        html = md.convert(self.markdown_content)

        # 使用 BeautifulSoup 解析并构建完整 HTML 文档
        soup = BeautifulSoup(html, "html5lib")

        # 保存元数据
        self.meta = getattr(md, "Meta", {})

        # 添加元数据到 HTML
        self._add_meta_to_html(soup)

        self.html_content = str(soup)

        return self

    def _add_meta_to_html(self, soup: BeautifulSoup) -> None:
        """添加元数据到 HTML"""
        meta_string = ""

        for key, values in self.meta.items():
            for value in values:
                if key == "title":
                    meta_string += f"<title>{value}</title>"
                elif key == "author":
                    meta_string += f'<meta name="author" content="{value}">'
                elif key == "date":
                    meta_string += f'<meta name="date" content="{value}">'
                else:
                    meta_string += f'<meta name="{key}" content="{value}">'

        if meta_string:
            meta_html = BeautifulSoup(meta_string, "html5lib")
            soup.head.append(meta_html)

    def add_css(self, css_path: Optional[str] = None) -> "MarkdownToPDFConverter":
        """添加 CSS 样式"""
        if not self.html_content:
            raise ValueError("No HTML content generated")

        # 使用默认样式或自定义样式
        if not css_path:
            css_path = Path(__file__).parent / "report_style.css"

        if not Path(css_path).exists():
            # 如果样式文件不存在，使用内联默认样式
            css_text = self._get_default_css()
        else:
            with codecs.open(css_path, mode="r", encoding="utf-8") as f:
                css_text = f.read()

        soup = BeautifulSoup(self.html_content, "html5lib")
        style_tag = soup.new_tag("style", type="text/css")
        style_tag.string = css_text
        soup.head.append(style_tag)

        self.html_content = str(soup)

        return self

    def _get_default_css(self) -> str:
        """获取默认 CSS 样式"""
        return """
        /* 默认样式 */
        @import url('https://fonts.googleapis.com/css?family=Noto+Sans+SC&display=swap');

        @page {
            size: A4;
            margin: 25mm 20mm 20mm 20mm;
            @top-center {
                content: string(heading);
                font-size: 10pt;
                color: #666;
            }
            @bottom-center {
                content: counter(page);
                font-size: 10pt;
                color: #666;
            }
        }

        @page :first {
            @top-center { content: none; }
        }

        body {
            font-family: 'Noto Sans SC', 'SimSun', sans-serif;
            font-size: 11pt;
            line-height: 1.6;
            color: #333;
        }

        h1 {
            font-size: 24pt;
            color: #1a237e;
            margin-top: 30pt;
            margin-bottom: 20pt;
            page-break-before: always;
        }

        h1:first-of-type {
            page-break-before: avoid;
        }

        h2 {
            font-size: 18pt;
            color: #303f9f;
            margin-top: 20pt;
            margin-bottom: 12pt;
            string-set: heading content();
        }

        h3 {
            font-size: 14pt;
            color: #455a64;
            margin-top: 15pt;
            margin-bottom: 10pt;
        }

        h4 {
            font-size: 12pt;
            color: #546e7a;
            margin-top: 12pt;
            margin-bottom: 8pt;
        }

        p {
            margin: 8pt 0;
            text-align: justify;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin: 15pt 0;
            font-size: 10pt;
        }

        th, td {
            border: 1px solid #ddd;
            padding: 8pt;
            text-align: left;
        }

        th {
            background-color: #f5f5f5;
            font-weight: bold;
        }

        tr:nth-child(even) {
            background-color: #fafafa;
        }

        code {
            font-family: 'Consolas', 'Monaco', monospace;
            background-color: #f5f5f5;
            padding: 2pt 4pt;
            border-radius: 3pt;
            font-size: 9pt;
        }

        pre {
            background-color: #f5f5f5;
            padding: 12pt;
            border-radius: 5pt;
            overflow-x: auto;
            font-size: 9pt;
            line-height: 1.4;
        }

        pre code {
            background: none;
            padding: 0;
        }

        blockquote {
            margin: 15pt 0;
            padding: 10pt 15pt;
            border-left: 4pt solid #2196f3;
            background-color: #f5f5f5;
            color: #555;
        }

        a {
            color: #1976d2;
            text-decoration: none;
        }

        ul, ol {
            margin: 10pt 0;
            padding-left: 20pt;
        }

        li {
            margin: 5pt 0;
        }

        img {
            max-width: 100%;
            height: auto;
        }

        .page-break {
            page-break-after: always;
        }

        .toc {
            page-break-after: always;
            margin-bottom: 30pt;
        }

        .toc ul {
            list-style: none;
            padding-left: 0;
        }

        .toc li {
            margin: 8pt 0;
            padding-left: 15pt;
        }

        .toc a {
            color: inherit;
        }
        """

    def generate_pdf(self, output_path: str) -> "MarkdownToPDFConverter":
        """生成 PDF 文件"""
        if not self.html_content:
            raise ValueError("No HTML content generated")

        print(f"Generating PDF: {output_path}")

        # 替换本地文件链接为 https（安全措施）
        html = self.html_content.replace("file://", "https://")

        # 使用 WeasyPrint 生成 PDF
        HTML(string=html).write_pdf(output_path)

        print(f"PDF generated successfully: {output_path}")

        return self

    def convert(
        self,
        input_path: str,
        output_path: str,
        css_path: Optional[str] = None
    ) -> str:
        """
        完整转换流程

        Args:
            input_path: Markdown 文件路径
            output_path: PDF 输出路径
            css_path: 自定义 CSS 文件路径（可选）

        Returns:
            生成的 PDF 文件路径
        """
        return (
            self.load_markdown(input_path)
            .preprocess_markdown()
            .convert_to_html()
            .add_css(css_path)
            .generate_pdf(output_path)
            .html_content
        )


def main():
    parser = argparse.ArgumentParser(
        description="Convert Markdown to PDF",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    # 基本用法
    python md_to_pdf.py -i report.md -o report.pdf

    # 使用自定义样式
    python md_to_pdf.py -i report.md -o report.pdf -c custom_style.css

    # 指定输入输出目录
    python md_to_pdf.py -i ./data/report.md -o ./output/report.pdf
        """
    )

    parser.add_argument(
        "-i", "--input",
        required=True,
        help="Input markdown file path"
    )

    parser.add_argument(
        "-o", "--output",
        required=True,
        help="Output PDF file path"
    )

    parser.add_argument(
        "-c", "--css",
        default=None,
        help="Custom CSS style file path (optional)"
    )

    args = parser.parse_args()

    # 检查输入文件是否存在
    if not Path(args.input).exists():
        print(f"Error: Input file not found: {args.input}")
        return 1

    # 确保输出目录存在
    output_dir = Path(args.output).parent
    output_dir.mkdir(parents=True, exist_ok=True)

    # 执行转换
    converter = MarkdownToPDFConverter()
    converter.convert(
        input_path=args.input,
        output_path=args.output,
        css_path=args.css
    )

    return 0


if __name__ == "__main__":
    exit(main())