#!/usr/bin/env python3
"""Generate a summary report from multiple paper analysis reports.

This script reads individual paper reports and generates a comprehensive
summary report using the paper analysis results.
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path


def read_report(report_path: str) -> dict:
    """Read a single paper report and extract key information.

    Args:
        report_path: Path to the report markdown file

    Returns:
        Dictionary with extracted information
    """
    with open(report_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Extract basic info
    info = {
        "path": report_path,
        "content": content,
    }

    # Try to extract title
    lines = content.split("\n")
    for line in lines:
        if line.startswith("# ") and not info.get("title"):
            info["title"] = line[2:].strip()
            break

    # Extract arXiv ID from content
    for line in lines:
        if "**arXiv ID:**" in line:
            info["arxiv_id"] = line.split("**arXiv ID:**")[-1].strip()
            break

    # Extract summary (look for "## 1. Abstract" section)
    in_abstract = False
    abstract_lines = []
    for line in lines:
        if "## 1. Abstract" in line:
            in_abstract = True
            continue
        if in_abstract and line.startswith("## "):
            break
        if in_abstract:
            abstract_lines.append(line)
    info["abstract"] = "\n".join(abstract_lines).strip()

    return info


def generate_summary_report(reports: list, topic: str, output_path: str) -> str:
    """Generate a summary report from multiple paper reports.

    Args:
        reports: List of report info dictionaries
        topic: The search topic
        output_path: Path to save the summary report

    Returns:
        Path to the generated summary report
    """
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")

    report_lines = [
        f"# arXiv 每日论文汇总报告",
        "",
        f"**搜索主题**: {topic}",
        f"**搜索日期**: {date_str}",
        f"**论文数量**: {len(reports)}",
        "",
        "---",
        "",
        "## 论文概览",
        "",
        "| 序号 | arXiv ID | 标题 |",
        "|------|----------|------|",
    ]

    for i, report in enumerate(reports, 1):
        arxiv_id = report.get("arxiv_id", "N/A")
        title = report.get("title", "Unknown Title")
        # Truncate title if too long
        if len(title) > 60:
            title = title[:57] + "..."
        report_lines.append(f"| {i} | {arxiv_id} | {title} |")

    report_lines.extend([
        "",
        "---",
        "",
        "## 论文详情",
        "",
    ])

    for i, report in enumerate(reports, 1):
        arxiv_id = report.get("arxiv_id", "N/A")
        title = report.get("title", "Unknown Title")
        abstract = report.get("abstract", "No abstract available")

        report_lines.extend([
            f"### {i}. {title}",
            "",
            f"**arXiv ID**: {arxiv_id}",
            "",
            f"**摘要**: {abstract[:500]}{'...' if len(abstract) > 500 else ''}",
            "",
            "---",
            "",
        ])

    report_lines.extend([
        "## 综合分析",
        "",
        "### 主要研究方向",
        "",
        "[请根据上述论文内容，分析并总结主要研究方向]",
        "",
        "### 技术趋势",
        "",
        "[请分析论文中反映的技术趋势]",
        "",
        "### 关键发现",
        "",
        "[请总结论文中的关键发现]",
        "",
        "### 推荐阅读",
        "",
        "[请推荐值得优先阅读的论文并说明理由]",
        "",
        "---",
        "",
        f"*报告生成时间: {now.strftime('%Y-%m-%d %H:%M:%S')}*",
    ])

    # Save report
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    content = "\n".join(report_lines)
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(content)

    return str(output_file)


def main():
    parser = argparse.ArgumentParser(
        description="Generate summary report from paper reports"
    )

    parser.add_argument(
        "--reports-dir", "-r",
        required=True,
        help="Directory containing paper reports"
    )
    parser.add_argument(
        "--topic", "-t",
        default="arXiv Papers",
        help="Search topic for the summary"
    )
    parser.add_argument(
        "--output", "-o",
        required=True,
        help="Output file path for summary report"
    )

    args = parser.parse_args()

    # Find all report files
    reports_dir = Path(args.reports_dir)
    report_files = list(reports_dir.glob("*_report.md"))

    print(f"Found {len(report_files)} reports in {reports_dir}")

    # Read all reports
    reports = []
    for report_file in sorted(report_files):
        print(f"Reading: {report_file}")
        info = read_report(str(report_file))
        reports.append(info)

    # Generate summary
    output_path = generate_summary_report(
        reports=reports,
        topic=args.topic,
        output_path=args.output
    )

    print(f"Summary report saved to: {output_path}")


if __name__ == "__main__":
    main()