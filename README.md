# arxiv-daily-paper

<p align="center">
  <img src="https://img.shields.io/badge/Claude%20Code-Skill-blue.svg" alt="Claude Code Skill">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/arXiv-Crawler-orange.svg" alt="arXiv Crawler">
</p>

## 简介

**arXiv每日论文爬取与分析助手** —— 根据用户输入的主题关键词，自动爬取当天arXiv上与该主题相关的全部论文，获取每篇论文的URL和元数据，解析论文PDF并生成结构化分析报告，合并汇总报告和单篇报告，并转换为PDF格式输出。

## 功能概述

1. **关键词搜索**: 根据用户提供的主题关键词搜索 arXiv
2. **论文爬取**: 获取当天所有相关论文的元数据（标题、作者、摘要、PDF URL等）
3. **论文解析**: 使用 MinerU API 解析每篇论文的 PDF 为 Markdown
4. **报告生成**: 基于三遍阅读法为每篇论文生成结构化分析报告
5. **汇总总结**: 生成包含所有论文的综合分析汇总报告
6. **报告合并**: 将汇总报告和所有单篇论文报告合并为一个完整的 Markdown 文件
7. **PDF 转换**: 将合并后的报告转换为 PDF 格式

## 安装

### 前提条件

- [Claude Code](https://claude.ai/code) 已安装并配置
- Python 3.8+（可选，用于直接运行脚本）
- GitHub CLI (`gh`) 已安装和认证（可选）

### 从 GitHub 安装

```bash
# 直接克隆到 Claude Code skills 目录
git clone https://github.com/chenbingxiayu/arxiv-daily-paper.git user_path
cp -r user_path/arxiv-daily-paper ~/.claude/skills/arxiv-daily-paper

# 或使用 gh CLI
gh repo clone chenbingxiayu/arxiv-daily-paper user_path
cp -r user_path/arxiv-daily-paper ~/.claude/skills/arxiv-daily-paper
```

### 验证安装

```bash
# 检查 skill 是否可用
ls ~/.claude/skills/arxiv-daily-paper/SKILL.md
```

### 安装 Python 依赖（可选）

```bash
pip install -r requirements.txt
```

### 配置 API 密钥

在 `arxiv-daily-paper/scripts/` 目录下创建 `.env` 文件：

```bash
# MinerU API 密钥（用于 PDF 解析）
MINERU_API_KEY="your_mineru_api_key"

# NVIDIA API 密钥（用于图像分析，可选）
NVIDIA_API_KEY="your_nvidia_api_key"
```

## 使用方法

安装后，可以通过提及以下关键词来调用此 skill：

- **爬取论文**
- **arxiv**
- **每日论文**
- **论文爬取**
- **paper crawler**
- **today's papers**

### 快速开始

```
用户: 请爬取最近三天关于 multi-agent 的论文

Claude: 我将帮您爬取最近三天关于 multi-agent 的论文...
[自动执行工作流程生成报告]
```

## 工作流程

此 skill 遵循结构化的 13 步工作流程：

### 步骤 1: 获取用户输入

确认用户需求：
- 搜索主题关键词（如 "agent", "LLM", "RAG" 等）
- 搜索天数范围（默认最近1天）
- 最大论文数量（默认50篇）
- 是否需要分析论文图像（默认跳过）

### 步骤 2: 扩展关键词（可选）

根据用户提供的主要关键词，建议扩展相关关键词。

### 步骤 3: 爬取 arXiv 论文

**必须使用 crawler.py 脚本爬取论文：**

```bash
cd ~/.claude/skills/arxiv-daily-paper

python3 scripts/crawler.py search \
    --keywords "keyword1" "keyword2" \
    --days 3 \
    --max-results 50 \
    --output ./data/{user_query}_{date}_papers.json
```

参数说明：
- `--keywords, -k`: 搜索关键词（必填，支持多个）
- `--days, -d`: 搜索最近几天的论文（默认: 1）
- `--max-results, -m`: 最大返回论文数（默认: 50）
- `--output, -o`: 输出 JSON 文件路径（可选）

### 步骤 4: 显示论文列表并确认

向用户展示找到的论文列表，等待确认是否继续处理。

### 步骤 5: 创建输出目录

```bash
mkdir -p ~/.claude/skills/arxiv-daily-paper/data/reports/$(date +%Y_%m)
```

### 步骤 6: 解析论文 PDF

使用 `parser.py` 解析 PDF：

```bash
python3 scripts/parser.py "PDF_URL"
```

输出包括：
- `markdown`: 论文的完整 markdown 内容
- `images`: 论文中包含的所有图像文件路径列表
- `paper_dir`: 论文备份目录路径

### 步骤 7: 询问图像分析偏好

使用 AskUserQuestion 询问用户是否需要分析论文中的图像。

### 步骤 8-10: 生成单篇论文分析报告

基于**三遍阅读法**生成结构化分析报告：

#### 第一遍：鸟瞰与筛选 (10-20分钟)
- 读标题、摘要和引言
- 读结论
- 浏览章节标题了解框架
- 决定是否继续阅读

#### 第二遍：抓取逻辑与细节 (1-2小时)
- 理解论文的核心内容和逻辑流
- **可选：图像分析** - 使用 `analyze_images.py` 系统化分析所有图表

```bash
python3 analyze_images.py \
    --paper-dir "$PAPER_DIR" \
    --output "$PAPER_DIR/image_analysis.json" \
    --model kimi
```

#### 第三遍：虚拟复现 (数小时至数天)
- 彻底掌握，达到可以审稿或基于此做研究的程度
- 虚拟重构：在看作者的解决方案之前，先自己想一遍解决方案

### 步骤 11: 生成汇总报告

完成所有单篇论文分析后，生成综合汇总报告。

### 步骤 12: 合并报告文件

将汇总报告和所有单篇论文分析报告合并为一个完整的 Markdown 文件：

```bash
python3 scripts/merge_reports.py \
    --summary-path ./data/summary/daily_summary_{query}_{date}.md \
    --reports-dir ./data/reports/{year}_{month}/ \
    --output ./data/combined_report_{query}_{date}.md
```

### 步骤 13: 转换为 PDF

使用 `md_to_pdf.py` 将合并后的 Markdown 文件转换为 PDF：

```bash
python3 scripts/md_to_pdf.py \
    --input ./data/combined_report_{query}_{date}.md \
    --output ./data/combined_report_{query}_{date}.pdf
```

## 目录结构

```
arxiv-daily-paper/
├── SKILL.md                              # Skill 主定义文件
├── references/
│   └── expert_guidance.md               # 论文阅读方法论
├── scripts/                              # 核心脚本
│   ├── crawler.py                       # arXiv 论文爬虫
│   ├── parser.py                        # PDF 解析器 (MinerU)
│   ├── analyze_images.py                # 图像分析 (VLM)
│   ├── generate_summary.py              # 汇总报告生成
│   ├── merge_reports.py                 # 报告合并
│   ├── md_to_pdf.py                     # Markdown 转 PDF
│   ├── report_style.css                 # PDF 样式
│   └── requirements_pdf.txt             # PDF 生成依赖
└── data/                                 # 输出目录（运行时生成）
    ├── papers.json                       # 爬取的论文列表
    ├── reports/{year}_{month}/           # 单篇论文报告
    └── summary/                          # 汇总报告
```

### 关键文件

| 文件 | 描述 |
|------|------|
| `SKILL.md` | Skill 主定义和说明 |
| `references/expert_guidance.md` | 论文阅读方法论（三遍阅读法、沈向洋十个问题等） |
| `scripts/crawler.py` | arXiv 论文爬虫 |
| `scripts/parser.py` | PDF 解析为 Markdown |
| `scripts/analyze_images.py` | 使用视觉语言模型分析论文图像 |
| `scripts/generate_summary.py` | 生成汇总报告 |
| `scripts/merge_reports.py` | 合并多个报告 |
| `scripts/md_to_pdf.py` | Markdown 转 PDF |

## 环境要求

- Claude Code CLI 或桌面应用
- 已启用 Skills 功能
- Python 3.8+（可选，用于直接运行脚本）
- MinerU API 密钥（用于 PDF 解析）
- NVIDIA API 密钥（可选，用于图像分析）

## 添加到 Claude Code

### 方法 1: 直接克隆（推荐）

```bash
git clone https://github.com/chenbingxiayu/arxiv-daily-paper.git user_path
cp -r user_path/arxiv-daily-paper ~/.claude/skills/arxiv-daily-paper
```

### 方法 2: 从本地目录复制

```bash
# 如果你有本地 skill
cp -r /path/to/arxiv-daily-paper/arxiv-daily-paper ~/.claude/skills/arxiv-daily-paper
```

## 论文阅读方法论

本 skill 整合了多位专家的论文阅读建议：

- **三遍阅读法**: 快速浏览 → 理解内容 → 精通细节
- **沈向洋/华刚的十个问题**: 系统化论文分析框架
- **Michael Nielsen 的有效研究原则**: 平衡自我发展与创造性研究

详见 `references/expert_guidance.md`

## 重要约束

**禁止使用 Claude Code 自带的 WebSearch 或 WebFetch 工具进行论文搜索。**

必须使用本 skill 提供的 `scripts/crawler.py` 脚本通过 arXiv API 爬取论文：

```bash
# ✅ 正确方式
python3 scripts/crawler.py search -k "keyword" -d 1 -m 50 -o ./data/papers.json

# ❌ 错误方式
WebSearch("arxiv keyword latest papers")  # 禁止使用
```

## 输出目录结构

运行 skill 后，输出结构如下：

```
~/.claude/skills/arxiv-daily-paper/
├── data/
│   ├── papers.json                           # 爬取的论文列表
│   ├── reports/{year}_{month}/               # 单篇论文报告目录
│   │   ├── {arxiv_id}/                       # 论文解析内容
│   │   │   ├── paper.md                      # 论文 Markdown 内容
│   │   │   └── images/                       # 论文图像
│   │   ├── {arxiv_id}_report.md              # 单篇论文分析报告
│   │   └── {arxiv_id}_image_analysis.json    # 图像分析结果（可选）
│   ├── summary/                              # 汇总报告目录
│   │   └── daily_summary_{date}.md
│   ├── combined_report_{query}_{date}.md     # 合并后的完整报告
│   └── combined_report_{query}_{date}.pdf    # PDF 格式完整报告
```

## 故障排除

### Skill 无法加载

1. 验证 `SKILL.md` 是否存在于 skill 根目录
2. 检查 YAML frontmatter 格式是否正确
3. 确保 skill 目录直接在 `~/.claude/skills/` 下
4. 重启 Claude Code 重新加载 skills

### 找不到论文

- 关键词过于具体，建议使用更通用的关键词
- 当天没有相关论文发布，可以增加 `--days` 参数

### PDF 解析失败

- 检查 PDF URL 是否有效
- 检查 MinerU API 配置是否正确
- 可以手动下载 PDF 后重试

### 图像分析不工作

- 验证 NVIDIA_API_KEY 是否已在 `.env` 中配置
- 检查论文图像是否存在于 `images/` 目录
- 确保网络连接正常以便调用 API

## 使用示例

### 示例 1：搜索最近3天 agent 相关论文

```
用户: 请爬取最近三天关于 agent 的论文，生成10篇分析报告

执行步骤：
1. python3 scripts/crawler.py search -k "agent" "LLM agent" -d 3 -m 30 -o ./data/papers_agent.json
2. 显示论文列表，用户选择10篇
3. 并行解析 PDF
4. 生成单篇分析报告
5. 生成汇总报告
6. 合并报告文件
7. 转换为 PDF
```

### 示例 2：搜索特定主题并分析图像

```
用户: 请爬取今天关于 RAG 的论文，需要分析图像

执行步骤：
1. python3 scripts/crawler.py search -k "RAG" "retrieval augmented" -d 1 -m 20
2. 解析 PDF
3. 对每篇论文执行图像分析
4. 生成包含图表分析的完整报告
5. 合并报告文件
6. 转换为 PDF
```

### 示例 3：完整流程（包含 PDF 输出）

```
用户: 请爬取今天关于 LLM reasoning 的论文，生成完整报告并转换为 PDF

执行步骤：
1. 爬取论文：
   python3 scripts/crawler.py search -k "LLM reasoning" "chain of thought" -d 1 -m 10

2. 解析 PDF（并行处理）

3. 生成单篇论文分析报告

4. 生成汇总报告：
   保存到 data/summary/daily_summary_llm_reasoning_20260228.md

5. 合并报告：
   python3 scripts/merge_reports.py \
       -s data/summary/daily_summary_llm_reasoning_20260228.md \
       -r data/reports/2026_02/ \
       -o data/combined_report_llm_reasoning_20260228.md

6. 转换为 PDF：
   python3 scripts/md_to_pdf.py \
       -i data/combined_report_llm_reasoning_20260228.md \
       -o data/combined_report_llm_reasoning_20260228.pdf

输出文件：
- data/combined_report_llm_reasoning_20260228.md  (合并的 Markdown 报告)
- data/combined_report_llm_reasoning_20260228.pdf (PDF 格式报告)
```

## 注意事项

1. **PDF 解析时间**: 使用 MinerU API 解析 PDF 约需 30-60 秒/篇
2. **图像分析时间**: 如果启用图像分析，每张图像约需 5-10 秒
3. **批量处理建议**: 处理大量论文时建议分批进行，每批 5-10 篇

## 并行处理

为提高效率，可以并行解析多篇论文：

```bash
# 并行调用 MinerU API 解析多篇论文（后台运行）
# 在 Claude Code 中使用多个并行的 Task 工具调用

# 示例：使用 Task 工具并行处理
# Task 1: 解析论文 2602.xxxxx
# Task 2: 解析论文 2602.yyyyy
# Task 3: 解析论文 2602.zzzzz
```

## 配置选项

| 选项 | 说明 | 默认值 |
|------|------|--------|
| `--days` | 搜索最近几天的论文 | 1 |
| `--max-results` | 最大返回论文数 | 50 |
| `analyze_images` | 是否分析论文图像 | False |
| `skip_confirm` | 是否跳过确认直接处理 | False |
| `generate_pdf` | 是否生成 PDF 报告 | True |
| `merge_reports` | 是否合并报告文件 | True |

## 许可证

MIT License - 详见 [LICENSE](LICENSE)

---

*为 Claude Code Skill: arxiv-daily-paper 生成*
*此 README 基于 SKILL.md 自动生成*

> **注意**: 此 README 是根据 skill 的 SKILL.md 自动生成的中文文档。详细使用说明请参考 `arxiv-daily-paper/SKILL.md` 文件。
