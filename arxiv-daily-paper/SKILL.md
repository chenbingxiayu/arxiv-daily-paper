---
name: arxiv-daily-paper
description: arXiv每日论文爬取与分析助手。根据用户输入的主题关键词，自动爬取当天arXiv上与该主题相关的全部论文，获取每篇论文的URL和元数据，解析论文PDF并生成结构化分析报告，合并汇总报告和单篇报告，并转换为PDF格式输出。触发词包括：爬取论文、arxiv、每日论文、论文爬取、paper crawler、today's papers。
---

# arXiv 每日论文爬取与分析助手

根据用户输入的主题关键词，自动爬取当天 arXiv 上与该主题相关的全部论文，解析 PDF 并生成综合分析报告。

## 功能概述

1. **关键词搜索**: 根据用户提供的主题关键词搜索 arXiv
2. **论文爬取**: 获取当天所有相关论文的元数据（标题、作者、摘要、PDF URL等）
3. **论文解析**: 使用 MinerU API 解析每篇论文的 PDF 为 Markdown
4. **报告生成**: 基于三遍阅读法为每篇论文生成结构化分析报告
5. **汇总总结**: 生成包含所有论文的综合分析汇总报告
6. **报告合并**: 将汇总报告和所有单篇论文报告合并为一个完整的 Markdown 文件
7. **PDF 转换**: 使用 openleaf-markdown-pdf 工具将合并后的报告转换为 PDF 格式

## ⚠️ 重要约束

**禁止使用 Claude Code 自带的 WebSearch 或 WebFetch 工具进行论文搜索。**

必须使用本 skill 提供的 `scripts/crawler.py` 脚本通过 arXiv API 爬取论文：

```
# ✅ 正确方式
python3 scripts/crawler.py search -k "keyword" -d 1 -m 50 -o ./data/papers.json

# ❌ 错误方式
WebSearch("arxiv keyword latest papers")  # 禁止使用
```

## 工作流程

### 1. 获取用户输入

首先确认用户的需求：

```
请告诉我：
1. 搜索主题关键词（如 "agent", "LLM", "RAG" 等）
2. 搜索天数范围（默认最近1天）
3. 最大论文数量（默认50篇）
4. 是否需要分析论文图像（默认跳过）
```

### 2. 扩展关键词（可选）

根据用户提供的主要关键词，建议扩展的相关关键词：

```python
# 示例：用户输入 "agent"
extended_keywords = [
    "agent",
    "LLM agent",
    "autonomous agent",
    "reasoning agent",
    "multi-agent"
]
```

### 3. 爬取 arXiv 论文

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

### 4. 显示论文列表并确认

向用户展示找到的论文列表：

```
找到 X 篇相关论文：

| 序号 | arXiv ID | 标题 | 作者 |
|------|----------|------|------|
| 1 | 2602.xxxxx | 论文标题 | Author et al. |
| ... | ... | ... | ... |

是否继续处理这些论文？(Y/n)
```

### 5. 创建输出目录

```bash
# 创建报告目录
mkdir -p ~/.claude/skills/arxiv-daily-paper/data/reports/$(date +%Y_%m)
```

### 6. 解析论文 PDF

**重要**: `parser.py` 已整合完整的 PDF 解析和图像提取功能。

#### 使用 parser.py 解析 PDF

将解析结果保存到：
```
~/.claude/skills/arxiv-daily-paper/data/reports/2026_02/{arxiv_id}/paper.md
~/.claude/skills/arxiv-daily-paper/data/reports/2026_02/{arxiv_id}/images/
```

`parser.py` 会自动：
1. 调用 MinerU API 解析 PDF
2. 生成本地唯一论文 ID（基于 MD5 哈希）
3. 保存论文 markdown 内容为 `paper.md`
4. 提取所有图像到 `images/` 目录

```bash
cd ~/.claude/skills/arxiv-daily-paper/scripts/
python3 parser.py "PDF_URL"
```

**返回的 JSON 格式**：

```json
{
  "markdown": "论文的 markdown 内容...",
  "images": ["图像文件路径列表"],
  "paper_dir": "/.claude/skills/arxiv-daily-paper/data/reports/2026_02/{arxiv_id}"
}
```

**输出说明**：
- `markdown`: 论文的完整 markdown 内容
- `images`: 论文中包含的所有图像文件路径列表
- `paper_dir`: 论文备份目录路径（包含 `paper.md` 和 `images/` 文件夹），可直接传给 `analyze_images.py` 的 `--paper-dir` 参数



### 7. 询问图像分析偏好

在开始深度阅读前，使用 AskUserQuestion 工具询问用户是否需要分析论文中的图像：

```
问题：是否需要分析论文中的图像内容？
选项：
- 分析图像（推荐）：系统化分析所有图表，生成完整的图像分析报告
- 跳过图像分析：跳过图像分析步骤，快速生成基于文本的论文摘要
```

**用户选择记录**: 记录用户的选择以指导后续流程（`analyze_images: true/false`）

### 8. 读取论文内容

根据输入方式使用 Read 工具读取论文内容：

- **PDF URL 解析后**: 读取 `~/.claude/skills/arxiv-daily-paper/data/reports/2026_02/{arxiv_id}/paper.md` 文件

### 9. 读取备份目录（如果适用）

当已有备份时，可以直接访问：

```bash
~/.claude/skills/arxiv-daily-paper/data/reports/2026_02/{arxiv_id}/paper.md
~/.claude/skills/arxiv-daily-paper/data/reports/2026_02/{arxiv_id}/images/
```

### 10. 生成单篇论文分析报告

### 核心理念：打破线性阅读

学术论文绝不应该从头读到尾（Start-to-end）：

- **非线性阅读**: 像剥洋葱一样，由表及里，分层次阅读
- **主动阅读**: 带着问题读，而不是被动接收信息
- **重构思维**: 读论文的最终目的是为了"写"和"创造"。不仅要理解作者做了什么，还要思考"如果是我，我会怎么做"

基于三遍阅读法，为每篇论文生成结构化分析报告：

#### 三遍阅读法

#### 第一遍：鸟瞰与筛选 (Scanning / 10-20分钟)

**目标**: 决定这篇论文是否值得读，通过分类（Category）、背景（Context）、正确性（Correctness）、贡献（Contribution）和清晰度（Clarity）来评估。

**动作**:
- 读标题、摘要和引言
- 读结论
- 浏览章节标题了解框架
- 扫视参考文献，看是否有你熟悉的经典工作

**决策输出**: 此时你应该能回答：
- 这篇论文在解决什么问题？
- 是不是新的问题？
- 我需要继续读吗？

#### 第二遍：抓取逻辑与细节 (Understanding / 1-2小时)

**目标**: 理解论文的核心内容和逻辑流，但忽略具体的数学证明或复杂的实验细节。

**核心方法：图像驱动深度理解（可选）**

根据用户在步骤 3 中的选择执行：

**如果用户选择"分析图像"**：
论文中的图表往往包含了最核心的信息。对于 PDF URL 解析的论文，使用以下流程系统化分析所有图像：

##### 2.1 获取论文备份路径

从缓存论文的目录中获取论文目录路径：

```bash
~/.claude/skills/arxiv-daily-paper/data/reports/2026_02/{arxiv_id}/paper.md

```

##### 2.2 图像分析

使用 `analyze_images.py` 对论文目录中的图像进行分析：

```bash
# 使用论文解析的 paper_dir 路径，通常为 ~/.claude/skills/arxiv-daily-paper/data/reports/2026_02/{arxiv_id}/
python3 analyze_images.py \
    --paper-dir "$PAPER_DIR" \
    --output "$PAPER_DIR/image_analysis.json"
```

**analyze_images.py 功能说明**：
- 自动解析论文目录，查找 `paper.md` 和 `images` 文件夹
- 从 markdown 内容中按顺序提取图像文件名，只保留实际存在的图像
- 自动定位每个图像在 markdown 中的上下文
- 使用 Kimi k2.5 进行多模态视觉分析
- 输出结构化的分析结果 JSON 文件

**输出格式**：
```json
{
  "total_images": 10,
  "analyzed_images": 8,
  "skipped_images": 2,
  "failed_images": 0,
  "results": [
    {
      "image_path": "...",
      "image_name": "figure1.jpg",
      "context_preview": "...",
      "context_found": true,
      "analysis": "### 图像类型识别\n...\n### 核心信息提取\n...",
      "progress": {
        "current": 1,
        "total": 10
      }
    }
  ]
}
```

**重要**: `analyze_images.py` 采用增量保存策略，每解析一个图像就立即将结果写入 JSON 文件。因此：
- 图像分析过程中，输出文件会不断更新
- 判断图像分析是否完成的方法：检查 `results` 数组中最后一个元素的 `progress.current` 是否等于 `total_images`
- 如果 `results[-1].progress.current == total_images`，说明所有图像都已解析完成

##### 2.3 图像分析框架

`analyze_images.py` 使用以下分析框架分析每个图像：

1. **图像类型识别**: 架构图、流程图、实验结果图、对比图、数据可视化等
2. **核心信息提取**:
   - 图表想要传达的关键结论
   - 坐标轴含义（X 轴和 Y 轴）
   - 对比图中最佳方法及提升幅度
3. **数据观察**:
   - 图中的趋势（上升、下降、收敛、波动等）
   - 显著的异常点或特殊情况
4. **与文字对应**:
   - 图中结论与上下文描述的一致性
   - 作者推论的合理性
5. **潜在问题**:
   - 图表误导性（如 Y 轴截断、刻度不合理等）
   - 误差线标注
   - 数据点密集度

##### 2.4 理解检查清单

完成所有图像分析后，检查是否能回答：

1. **方法理解**:
   - 论文提出的方法的核心架构是什么？（从架构图理解）
   - 各个模块之间的数据流如何交互？

2. **实验验证**:
   - 主要实验结果支持了哪些结论？
   - 与基线方法的对比优势在哪里？
   - 图表中的数据是否支撑作者声称的提升？

3. **关键洞察**:
   - 哪些图表最核心？为什么？
   - 是否有图表揭示了意外的发现？
   - 实验结果有什么局限性？

**输出**: 你应该能向别人简要介绍这篇论文的主旨、核心证据和初步优缺点。如果读不懂，可能需要补背景知识，或者该论文写得很烂。

**如果用户选择"跳过图像分析"**：
直接跳过上述图像分析步骤，继续进行以下文本理解检查：

##### 2.1 理解检查清单（无图像版本）

1. **问题理解**:
   - 论文标题、摘要和引言中定义了什么问题？
   - 作者声称的贡献是什么？

2. **方法理解**:
   - 从文字描述中理解方法的主要思路
   - 识别关键的创新点或技术方案

3. **实验验证**:
   - 主要实验结果支持了哪些结论？
   - 与基线方法的对比优势在哪里？
   - 实验设置和评估指标是什么？

4. **关键洞察**:
   - 最核心的发现是什么？
   - 实验结果有什么局限性？

**输出**: 你应该能向别人简要介绍这篇论文的主旨、核心证据和初步优缺点（仅基于文本内容）。

#### 第三遍：虚拟复现 (Deep Dive / 数小时至数天)

**目标**: 彻底掌握，达到可以审稿或基于此做研究的程度。

**核心技巧：虚拟重构 (Virtual Reimplementation)**

在看作者的解决方案之前，先自己想一遍解决方案：
- 假设你是作者，基于同样的已知条件，你会怎么设计实验？你会怎么证明？
- 将你的思路与作者的思路对比
  - 如果你想的和作者一样，说明你理解了
  - 如果不同，要么是作者极其高明（你学到了新东西），要么是作者有漏洞（你发现了切入点）

**输出**: 能够指出论文隐含的假设、实验的漏洞，并构思未来的工作方向

### 进阶思考框架：沈向洋/华刚的"十个问题"

在精读（第三遍阅读）时，尝试回答以下问题：

**关于问题本身**:
1. **Input/Output**: 这篇文章主要讲了什么问题？输入和输出是什么？
2. **Novelty**: 这个问题以前有过吗？是一个全新的问题，还是旧问题的新解法？
3. **Importance**: 为什么这个问题现在依然重要？

**关于解决方案与相关工作**:
4. **Related Work**: 这个领域有哪些关键人物？有哪些相关研究？
5. **Solution**: 文章提出的核心解决方案是什么？（Key technical solution）
6. **Experiments**: 实验是如何设计的？设计得好吗？

**关于验证与评价**:
7. **Data**: 用了什么数据集？是否令人信服？
8. **Validation**: 实验结果是否强有力地支持了最初的假设？

**关于总结与展望**:
9. **Contribution**: 这篇文章真正的贡献是什么？（不同于作者自吹的贡献，是你客观认为的贡献）
10. **Next Step**: 下一步可以做什么？（这是挖掘自己课题的关键）

### 博士生的四个段位 (Four Stages of Development)

时刻评估自己处于哪个阅读阶段：

**1. 消极阅读 (Passive Reading)**:
- **状态**: 像海绵一样被动吸收，只要是论文里写的就信以为真
- **对策**: 需要尽快脱离此阶段，即使是顶级期刊也可能存在偏见或错误

**2. 积极阅读 (Active Reading)**:
- **状态**: 开始思考"这些知识对我有什么用？"
- **动作**: 主动搜索相关文献，构建知识网络，搞清楚作者的意图

**3. 批判性阅读 (Critical Reading / Negative Thinking)**:
- **状态**: 像审稿人一样挑刺
- **特征**: 敢于挑战权威，寻找逻辑漏洞，问"Is this bullshit?"，这是科研思维成熟的标志

**4. 创造性阅读 (Creative Reading / Positive Thinking)**:
- **状态**: 在批判之后，能进行建设性的思考
- **特征**: 不仅发现别人的缺点，还能看到别人"失败"工作中的闪光点，将其转化为新的研究方向，这是学术大师的境界

### 格式化输出

根据阅读目标调整输出详略。完整的论文阅读报告应包含以下内容：

```markdown
# 论文阅读报告

## 基本信息
- 标题：
- 作者：
- 发表年份/期刊/会议：
- 论文ID：{paper_id}（从 backup 目录获得）
- 备份路径：backup/{paper_id}/

## 一句话总结
[核心贡献的一句话概括]

## 5C评估
- **Category**: 论文的类别/领域
- **Context**: 研究背景和动机
- **Correctness**: 论文的正确性评估
- **Contribution**: 核心贡献点
- **Clarity**: 论文表述的清晰程度

**注意**: 以下"图表分析"部分仅在用户选择"分析图像"时才会生成。

## 图表分析
[从 image_analysis.json 整理的图像分析内容 - 如果选择了图像分析]

### Figure 1: [图表标题]
- **图像文件**: images/{filename}
- **图表类型**: [类型]
- **核心结论**: ...
- **数据观察**: ...
- **上下文对应**: ...
- **潜在问题**: ...

... （其他图表的分析）

## 沈向洋/华刚十个问题分析

### 关于问题本身
1. **Input/Output**: 输入是什么？输出是什么？
2. **Novelty**: 全新问题还是旧问题的新解法？
3. **Importance**: 为什么这个问题现在依然重要？

### 关于解决方案与相关工作
4. **Related Work**: 关键人物和相关研究
5. **Solution**: 核心技术方案
6. **Experiments**: 实验设计和质量

### 关于验证与评价
7. **Data**: 数据集选择和可信度
8. **Validation**: 实验结果对假设的支持力度

### 关于总结与展望
9. **Contribution**: 客观认定的贡献（非作者自吹）
10. **Next Step**: 潜在的后续工作方向

## 核心贡献
1. ...
2. ...
3. ...

## 关键假设
- ...

## 方法概述
[方法的主要思路和步骤]

## 实验验证
[主要实验设置和结果评估]

## 局限性
- ...

## 虚拟重构对比
如果我是作者，我会：[你的方案]
作者实际方案：[作者的方案]
差异分析：[对比结果和发现]

## 个人思考
- 当前阅读阶段：[消极/积极/批判性/创造性]
- 阅读启发
- 可能的改进方向
- 与自身工作的联系

## 引用建议
[如需引用时的关键引用句]
```

### 生成图像分析部分的说明（条件执行）

在生成论文阅读报告时，根据用户在步骤 3 中的选择执行：

**如果用户选择"分析图像"**：
1. **分析图像**：使用 `analyze_images.py --paper-dir backup/{paper_id} --output backup/{paper_id}/image_analysis.json` 分析所有图像
2. **等待完成**：必须等待所有图像解析完成才能继续生成报告。判断方法如下：
   - 读取 `backup/{paper_id}/image_analysis.json` 文件
   - 检查 `results` 数组中最后一个元素的 `progress.current` 是否等于 `total_images`
   - 如果 `results[-1].progress.current == total_images`，说明所有图像都已解析完成
   - 如果不满足条件，等待片刻后重新检查，直到所有图像解析完成
3. **读取结果**：解析 `backup/{paper_id}/image_analysis.json` 文件
4. **格式化输出**：将分析结果转换为报告中的"图表分析"部分

**如果用户选择"跳过图像分析"**：
1. 跳过上述步骤
2. 不在报告中生成"图表分析"部分
3. 生成报告中添加说明："注：本次阅读未包含图像分析"

### 11. 生成汇总报告

完成所有单篇论文分析后，生成综合汇总报告：

```markdown
# arXiv 每日论文汇总报告

**搜索主题**: {用户输入的主题}
**搜索日期**: {当前日期}
**论文数量**: {处理论文总数}
**时间范围**: {起始日期} - {结束日期}

## 论文概览

| 序号 | arXiv ID | 标题 | 核心贡献 |
|------|----------|------|----------|
| 1 | 2602.xxxxx | 论文标题 | 一句话总结 |
| ... | ... | ... | ... |

## 论文详情

### 1. {论文标题}
- **arXiv ID**: 2602.xxxxx
- **一句话总结**: ...
- **核心贡献**: ...
- **详细报告**: [链接](./reports/2026_02/2602.xxxxx_report.md)

[继续其他论文...]

## 综合分析

### 主要研究方向
[分析论文中反映的主要研究方向和热点]

### 技术趋势
[分析论文中反映的技术发展趋势]

### 方法对比
[对比论文中提出的方法和模型]

### 关键发现
[总结论文中的重要发现和突破]

### 推荐阅读
根据创新性、实用性和影响力，推荐优先阅读的论文：

1. **{论文标题}** - 推荐理由：...
2. **{论文标题}** - 推荐理由：...

---
*报告生成时间: {timestamp}*
```

将汇总报告保存到：
```
~/.claude/skills/arxiv-daily-paper/data/summary/daily_summary_{user query}_{date}.md
```

### 12. 合并报告文件

将汇总报告和所有单篇论文分析报告合并为一个完整的 Markdown 文件，便于转换为 PDF。

#### 合并策略

1. **汇总报告在前**：包含论文概览表格、综合分析、推荐阅读等
2. **每篇论文详细报告在后**：按顺序追加每篇论文的完整分析报告
3. **使用分页标记**：在每篇论文报告之间添加分页符，确保 PDF 排版清晰

#### 合并命令

```bash
cd ~/.claude/skills/arxiv-daily-paper/scripts/
python3 merge_reports.py \
    --summary-path ./data/summary/daily_summary_{user_query}_{date}.md \
    --reports-dir ./data/reports/2026_02/ \
    --output ./data/combined_report_{user_query}_{date}.md
```

#### 合并后的 Markdown 文件结构

```markdown
# arXiv 每日论文汇总报告

[汇总报告内容...]

---

# 论文详细报告

## 1. {论文标题 1}

[第一篇论文的完整分析报告...]

---

## 2. {论文标题 2}

[第二篇论文的完整分析报告...]

---

[继续其他论文报告...]
```

### 13. 转换为 PDF

使用 `md_to_pdf.py` 脚本将合并后的 Markdown 文件转换为 PDF。

#### 安装依赖

首次使用前需要安装依赖：

```bash
pip install -r ~/.claude/skills/arxiv-daily-paper/scripts/requirements_pdf.txt
```

**注意**: WeasyPrint 需要系统级依赖，在 Ubuntu/Debian 上需要安装：
```bash
sudo apt-get install libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0 libffi-dev shared-mime-info
```

#### 转换命令

```bash
cd ~/.claude/skills/arxiv-daily-paper/scripts/

python3 md_to_pdf.py \
    --input ~/.claude/skills/arxiv-daily-paper/data/combined_report_{user_query}_{date}.md \
    --output ~/.claude/skills/arxiv-daily-paper/data/combined_report_{user_query}_{date}.pdf
```

#### 自定义样式（可选）

可以使用自定义 CSS 样式：

```bash
python3 md_to_pdf.py \
    --input ~/.claude/skills/arxiv-daily-paper/data/combined_report_{user_query}_{date}.md \
    --output ~/.claude/skills/arxiv-daily-paper/data/combined_report_{user_query}_{date}.pdf \
    --css custom_style.css
```

默认样式文件位于 `scripts/report_style.css`，支持以下特性：
- **目录生成**：自动生成带页码的目录
- **页眉页脚**：显示当前章节标题和页码
- **数学公式**：KaTeX 渲染 LaTeX 公式（需安装 markdown-katex）
- **代码高亮**：Pygments 语法高亮
- **表格支持**：支持 Markdown 表格
- **分页控制**：使用 `\page-break` 控制分页
- **中文字体**：使用 Noto Sans SC 字体

## 输出目录结构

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
│   │   └── daily_summary_{date}.md           # 汇总报告
│   ├── combined_report_{query}_{date}.md     # 合并后的完整报告
│   └── combined_report_{query}_{date}.pdf    # PDF 格式完整报告
├── scripts/
│   ├── crawler.py                            # arXiv 论文爬取脚本
│   ├── parser.py                             # PDF 解析脚本
│   ├── analyze_images.py                     # 图像分析脚本
│   ├── generate_summary.py                   # 汇总报告生成脚本
│   ├── merge_reports.py                      # 报告合并脚本
│   ├── md_to_pdf.py                          # Markdown 转 PDF 脚本
│   ├── report_style.css                      # PDF 默认样式
│   └── requirements_pdf.txt                  # PDF 生成依赖
└── references/                               # 参考资料目录
```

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

## 注意事项

1. **PDF 解析时间**: 使用 MinerU API 解析 PDF 约需 30-60 秒/篇
2. **图像分析时间**: 如果启用图像分析，每张图像约需 5-10 秒
3. **批量处理建议**: 处理大量论文时建议分批进行，每批 5-10 篇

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

## 常见问题

### Q: 为什么找不到论文？
- 关键词过于具体，建议使用更通用的关键词
- 当天没有相关论文发布，可以增加 `--days` 参数

### Q: PDF 解析失败怎么办？
- 检查 PDF URL 是否有效
- 检查 MinerU API 配置是否正确
- 可以手动下载 PDF 后重试

### Q: 如何只生成摘要不分析图像？
- 默认跳过图像分析
- 仅使用 MinerU API 解析文本内容即可

---