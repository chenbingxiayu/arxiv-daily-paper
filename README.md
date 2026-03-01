# arxiv-daily-paper

<p align="center">
  <img src="https://img.shields.io/badge/Claude%20Code-Skill-blue.svg" alt="Claude Code Skill">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/arXiv-Crawler-orange.svg" alt="arXiv Crawler">
</p>

## Description

arXiv每日论文爬取与分析助手。根据用户输入的主题关键词，自动爬取当天arXiv上与该主题相关的全部论文，获取每篇论文的URL和元数据，解析论文PDF并生成结构化分析报告，合并汇总报告和单篇报告，并转换为PDF格式输出。

**Trigger Words**: 爬取论文、arxiv、每日论文、论文爬取、paper crawler、today's papers

## Installation

### Prerequisites

- [Claude Code](https://claude.ai/code) installed and configured
- Python 3.8+ (for running scripts directly)
- GitHub CLI (`gh`) installed and authenticated (optional)

### Install from GitHub

```bash
# Clone directly to Claude Code skills directory
git clone https://github.com/chenbingxiayu/arxiv-daily-paper.git ~/.claude/skills/arxiv-daily-paper

# Or clone via gh CLI
gh repo clone chenbingxiayu/arxiv-daily-paper ~/.claude/skills/arxiv-daily-paper
```

### Verify Installation

```bash
# Check skill is available
ls ~/.claude/skills/arxiv-daily-paper/SKILL.md
```

### Install Python Dependencies (Optional)

```bash
pip install -r requirements.txt
```

## Usage

Once installed, this skill can be invoked by mentioning keywords related to arXiv paper crawling, such as:
- "爬取论文"
- "arxiv"
- "每日论文"
- "论文爬取"
- "paper crawler"
- "today's papers"

### Quick Start

```
用户: 请爬取最近三天关于 multi-agent 的论文

Claude: 我将帮您爬取最近三天关于 multi-agent 的论文...
[自动执行 workflow 生成报告]
```

## Workflow

This skill follows a structured 13-step workflow:

### Step 1: Get User Input
Confirm user's requirements:
- Search topic keywords (e.g., "agent", "LLM", "RAG")
- Search date range (default: last 1 day)
- Maximum number of papers (default: 50)
- Whether to analyze paper images (default: skip)

### Step 2: Extend Keywords (Optional)
Suggest related keywords based on user's main keyword.

### Step 3: Crawl arXiv Papers
**Must use crawler.py script to fetch papers:**

```bash
cd ~/.claude/skills/arxiv-daily-paper

python3 scripts/crawler.py search \
    --keywords "keyword1" "keyword2" \
    --days 3 \
    --max-results 50 \
    --output ./data/{query}_{date}_papers.json
```

Parameters:
- `--keywords, -k`: Search keywords (required, supports multiple)
- `--days, -d`: Number of days to search back (default: 1)
- `--max-results, -m`: Maximum papers to return (default: 50)
- `--output, -o`: Output JSON file path (optional)

### Step 4: Display Paper List and Confirm
Show found papers to user and ask for confirmation.

### Step 5: Create Output Directory
```bash
mkdir -p ~/.claude/skills/arxiv-daily-paper/data/reports/$(date +%Y_%m)
```

### Step 6: Parse Paper PDF
Use `parser.py` to parse PDF to Markdown:

```bash
python3 scripts/parser.py "PDF_URL"
```

Output includes:
- `markdown`: Full markdown content of the paper
- `images`: List of image file paths
- `paper_dir`: Paper backup directory path

### Step 7: Ask for Image Analysis Preference
Use AskUserQuestion to ask if user wants to analyze paper images.

### Step 8: Read Paper Content
Read the parsed `paper.md` file.

### Step 9: Read Backup Directory (if applicable)
Access cached papers directly from backup directory.

### Step 10: Generate Individual Paper Analysis Report

Based on the **Three-Pass Reading Method**, generate structured analysis report for each paper:

#### First Pass: Scanning (5-10 minutes)
- Read title, abstract, introduction
- Read conclusions
- Browse section headings
- Decide whether to continue reading

#### Second Pass: Understanding (1-2 hours)
- Read core content
- **Optional: Image Analysis** - Systematically analyze all figures and charts using `analyze_images.py`

```bash
python3 analyze_images.py \
    --paper-dir "$PAPER_DIR" \
    --output "$PAPER_DIR/image_analysis.json" \
    --model kimi
```

#### Third Pass: Deep Dive (Hours to Days)
- Virtual reimplementation
- Compare author's approach with your own
- Identify implicit assumptions and experimental flaws

### Advanced Framework: Shen Xiangyang's "Ten Questions"

During deep reading (third pass), try to answer:

1. **Input/Output**: What problem does this article address?
2. **Novelty**: Is this a completely new problem or a new solution to an old problem?
3. **Importance**: Why is this problem still important today?
4. **Related Work**: Who are the key figures in this field? What related research exists?
5. **Solution**: What is the core technical solution proposed?
6. **Experiments**: How are the experiments designed? Are they well-designed?
7. **Data**: What datasets are used? Are they convincing?
8. **Validation**: Do the experimental results strongly support the initial hypothesis?
9. **Contribution**: What is the real contribution of this article?
10. **Next Step**: What can be done next?

### Step 11: Generate Summary Report
After completing all individual paper analyses, generate a comprehensive summary report.

### Step 12: Merge Report Files
Merge summary report and all individual paper analysis reports into a single complete Markdown file.

```bash
python3 scripts/merge_reports.py \
    --summary-path ./data/summary/daily_summary_{query}_{date}.md \
    --reports-dir ./data/reports/{year}_{month}/ \
    --output ./data/combined_report_{query}_{date}.md
```

### Step 13: Convert to PDF
Use `md_to_pdf.py` script to convert merged Markdown file to PDF.

```bash
python3 scripts/md_to_pdf.py \
    --input ./data/combined_report_{query}_{date}.md \
    --output ./data/combined_report_{query}_{date}.pdf
```

## Directory Structure

```
arxiv-daily-paper/
├── SKILL.md                              # Main skill definition
├── references/
│   └── expert_guidance.md               # Paper reading methodology
├── scripts/                              # Core scripts
│   ├── crawler.py                       # arXiv paper crawler
│   ├── parser.py                        # PDF parser (MinerU)
│   ├── analyze_images.py                # Image analysis with VLM
│   ├── generate_summary.py              # Summary report generator
│   ├── merge_reports.py                 # Report merger
│   ├── md_to_pdf.py                     # Markdown to PDF converter
│   ├── report_style.css                 # PDF styling
│   └── requirements_pdf.txt             # PDF generation dependencies
└── data/                                 # Output directory (generated)
    ├── reports/{year}_{month}/          # Individual paper reports
    └── summary/                         # Summary reports
```

### Key Files

| File | Description |
|------|-------------|
| `SKILL.md` | Main skill definition with instructions |
| `references/expert_guidance.md` | Paper reading methodology (Keshav's Three-Pass, Shen Xiangyang's Ten Questions) |
| `scripts/crawler.py` | arXiv paper crawler |
| `scripts/parser.py` | PDF to Markdown parser using MinerU API |
| `scripts/analyze_images.py` | Visual analysis of paper images using Kimi/Qwen |
| `scripts/generate_summary.py` | Generate summary reports |
| `scripts/merge_reports.py` | Merge multiple reports |
| `scripts/md_to_pdf.py` | Convert Markdown to PDF |

## Requirements

- Claude Code CLI or Desktop application
- Skills enabled in your Claude Code environment
- Python 3.8+ (optional, for direct script usage)
- MinerU API key (for PDF parsing)
- NVIDIA API key (optional, for image analysis)

## Adding to Claude Code

### Method 1: Direct Clone (Recommended)

```bash
git clone https://github.com/chenbingxiayu/arxiv-daily-paper.git ~/.claude/skills/arxiv-daily-paper
```

### Method 2: Copy from Local Directory

```bash
# If you have the skill locally
cp -r /path/to/arxiv-daily-paper ~/.claude/skills/arxiv-daily-paper
```

## Configuration

Create `.env` file in `scripts/` directory:

```bash
# MinerU API Key (for PDF parsing)
MINERU_API_KEY="your_mineru_api_key"

# NVIDIA API Key (for image analysis with Kimi/Qwen)
NVIDIA_API_KEY="your_nvidia_api_key"
```

## Important Constraints

**Do NOT use Claude Code's built-in WebSearch or WebFetch tools for paper searching.**

Must use the `scripts/crawler.py` script provided by this skill to fetch papers via arXiv API:

```bash
# ✅ Correct way
python3 scripts/crawler.py search -k "keyword" -d 1 -m 50 -o ./data/papers.json

# ❌ Wrong way
WebSearch("arxiv keyword latest papers")  # Forbidden
```

## Output Directory Structure

After running the skill, the output structure will be:

```
~/.claude/skills/arxiv-daily-paper/
├── data/
│   ├── papers.json                           # Crawled paper list
│   ├── reports/{year}_{month}/               # Individual paper reports
│   │   ├── {arxiv_id}/                       # Parsed paper content
│   │   │   ├── paper.md                      # Paper Markdown content
│   │   │   └── images/                       # Paper images
│   │   ├── {arxiv_id}_report.md              # Individual paper analysis
│   │   └── {arxiv_id}_image_analysis.json    # Image analysis results (optional)
│   ├── summary/                              # Summary reports
│   │   └── daily_summary_{date}.md
│   ├── combined_report_{query}_{date}.md     # Merged complete report
│   └── combined_report_{query}_{date}.pdf    # PDF format report
```

## Troubleshooting

### Skill Not Loading

1. Verify `SKILL.md` exists at the skill root
2. Check YAML frontmatter is valid
3. Ensure skill directory is directly under `~/.claude/skills/`
4. Restart Claude Code to reload skills

### PDF Parsing Failed

- Check PDF URL is valid
- Verify MinerU API configuration is correct
- Try manually downloading PDF and retrying

### Image Analysis Not Working

- Verify NVIDIA_API_KEY is configured in `.env`
- Check if paper images exist in the `images/` directory
- Ensure internet connection for API calls

### No Papers Found

- Keywords too specific, try more general keywords
- No relevant papers published on the selected date range, increase `--days` parameter

## Parallel Processing

For efficiency, you can parse multiple papers in parallel:

```bash
# Parallel calls to MinerU API (run in background)
# In Claude Code, use multiple parallel Task tool calls

# Task 1: Parse paper 2602.xxxxx
# Task 2: Parse paper 2602.yyyyy
# Task 3: Parse paper 2602.zzzzz
```

## Paper Reading Methodology

This skill integrates paper reading advice from multiple experts:

- **Keshav's Three-Pass Method**: Quick scan → Understand content → Master details
- **Shen Xiangyang & Hua Gang's Ten Questions**: Systematic paper analysis framework
- **Michael Nielsen's Principles of Effective Research**: Balance self-development and creative research

See `references/expert_guidance.md` for details.

## License

MIT License - See [LICENSE](LICENSE) for details.

---

*Generated for Claude Code Skill: arxiv-daily-paper*
*This README is auto-generated from the skill's SKILL.md. For detailed usage instructions, see the SKILL.md file in the `arxiv-daily-paper/` directory.*
