#!/usr/bin/env python3
"""
合并报告脚本
将汇总报告和所有单篇论文报告合并为一个完整的 Markdown 文件。

使用方法：
    python merge_reports.py --summary-path summary.md --reports-dir ./reports/ --output combined.md
"""

import argparse
import re
from datetime import datetime
from pathlib import Path
from typing import List, Optional


def extract_arxiv_id_from_filename(filename: str) -> Optional[str]:
    """从文件名中提取 arXiv ID"""
    # 匹配格式如 2502.12345_report.md
    match = re.match(r'(\d{4}\.\d{4,5})_report\.md', filename)
    if match:
        return match.group(1)
    return None


def get_report_files(reports_dir: Path) -> List[Path]:
    """获取所有报告文件并按 arXiv ID 排序"""
    report_files = []

    for file in reports_dir.glob("*_report.md"):
        report_files.append(file)

    # 按文件名排序
    report_files.sort(key=lambda x: x.name)

    return report_files


def merge_reports(
    summary_path: Path,
    reports_dir: Path,
    output_path: Path,
    title: Optional[str] = None
) -> None:
    """
    合并报告文件

    Args:
        summary_path: 汇总报告路径
        reports_dir: 单篇报告目录
        output_path: 输出文件路径
        title: 可选的标题
    """
    print(f"Merging reports...")
    print(f"  Summary: {summary_path}")
    print(f"  Reports directory: {reports_dir}")
    print(f"  Output: {output_path}")

    # 读取汇总报告
    if not summary_path.exists():
        raise FileNotFoundError(f"Summary file not found: {summary_path}")

    with open(summary_path, "r", encoding="utf-8") as f:
        summary_content = f.read()

    # 获取所有单篇报告
    report_files = get_report_files(reports_dir)
    print(f"  Found {len(report_files)} report files")

    # 构建合并内容
    combined_parts = []

    # 添加元数据（用于 PDF 首页）
    if title:
        combined_parts.append(f"---")
        combined_parts.append(f"title: {title}")
        combined_parts.append(f"date: {datetime.now().strftime('%Y-%m-%d')}")
        combined_parts.append(f"---")
        combined_parts.append("")

    # 添加汇总报告
    combined_parts.append(summary_content)

    # 添加分页符和论文详细报告标题
    combined_parts.append("")
    combined_parts.append("\\page-break")
    combined_parts.append("")
    combined_parts.append("---")
    combined_parts.append("")
    combined_parts.append("# 论文详细报告")
    combined_parts.append("")

    # 添加每篇论文报告
    for i, report_file in enumerate(report_files, 1):
        arxiv_id = extract_arxiv_id_from_filename(report_file.name)
        print(f"  Processing [{i}/{len(report_files)}]: {report_file.name}")

        with open(report_file, "r", encoding="utf-8") as f:
            report_content = f.read()

        # 添加分页符（除了第一篇）
        if i > 1:
            combined_parts.append("")
            combined_parts.append("\\page-break")
            combined_parts.append("")

        # 添加分隔线
        combined_parts.append("---")
        combined_parts.append("")

        # 添加报告内容
        combined_parts.append(report_content)

    # 写入输出文件
    output_path.parent.mkdir(parents=True, exist_ok=True)
    combined_content = "\n".join(combined_parts)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(combined_content)

    print(f"Merge completed: {output_path}")
    print(f"  Total size: {len(combined_content)} characters")


def main():
    parser = argparse.ArgumentParser(
        description="Merge summary and individual reports into a single Markdown file",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    # 基本用法
    python merge_reports.py -s summary.md -r ./reports/ -o combined.md

    # 指定标题
    python merge_reports.py -s summary.md -r ./reports/ -o combined.md --title "arXiv 每日论文报告"

    # 完整路径
    python merge_reports.py \\
        --summary-path ~/.claude/skills/arxiv-daily-paper/data/summary/daily_summary_20260228.md \\
        --reports-dir ~/.claude/skills/arxiv-daily-paper/data/reports/2026_02/ \\
        --output ~/.claude/skills/arxiv-daily-paper/data/combined_report_20260228.md
        """
    )

    parser.add_argument(
        "-s", "--summary-path",
        required=True,
        help="Path to the summary markdown file"
    )

    parser.add_argument(
        "-r", "--reports-dir",
        required=True,
        help="Directory containing individual report files"
    )

    parser.add_argument(
        "-o", "--output",
        required=True,
        help="Output path for the combined markdown file"
    )

    parser.add_argument(
        "--title",
        default=None,
        help="Optional title for the combined report (used in PDF metadata)"
    )

    args = parser.parse_args()

    # 执行合并
    merge_reports(
        summary_path=Path(args.summary_path),
        reports_dir=Path(args.reports_dir),
        output_path=Path(args.output),
        title=args.title
    )


if __name__ == "__main__":
    main()