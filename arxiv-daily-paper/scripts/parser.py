#!/usr/bin/env python3
"""MinerU PDF 解析脚本

使用 MinerU API 将 PDF 解析为 Markdown 格式
"""

import os
import sys
import json
import requests
import zipfile
import time
import tempfile
import hashlib
import re
from datetime import datetime
from pathlib import Path


def extract_arxiv_id(pdf_url):
    """从 arXiv URL 中提取 arxiv_id

    支持的 URL 格式:
    - https://arxiv.org/pdf/2602.12852v1
    - https://arxiv.org/pdf/2602.12852v1.pdf
    - https://arxiv.org/abs/2602.12852v1
    - https://arxiv.org/abs/2602.12852

    Args:
        pdf_url: PDF 或 abs 页面的 URL

    Returns:
        str: arxiv_id（不含版本号），如果无法提取则返回 None
    """
    # 匹配 arxiv.org/pdf/ 或 arxiv.org/abs/ 后面的 ID
    match = re.search(r'arxiv\.org/(?:pdf|abs)/(\d{4}\.\d{4,5})(?:v\d+)?', pdf_url)
    if match:
        return match.group(1)

    # 尝试匹配旧格式的 arxiv_id (如 cs/0701001)
    match = re.search(r'arxiv\.org/(?:pdf|abs)/([a-z-]+/\d+)(?:v\d+)?', pdf_url)
    if match:
        return match.group(1)

    return None


def get_paper_id(pdf_url):
    """从 PDF URL 生成唯一的论文 ID

    对于 arXiv URL，使用 arxiv_id
    对于其他 URL，使用 MD5 哈希

    Args:
        pdf_url: PDF 文件 URL

    Returns:
        str: 唯一的论文 ID
    """
    # 首先尝试提取 arxiv_id
    arxiv_id = extract_arxiv_id(pdf_url)
    if arxiv_id:
        return arxiv_id

    # 如果不是 arXiv URL，使用 MD5 哈希
    url_path = pdf_url.rstrip('/')
    filename = url_path.split('/')[-1]
    name_without_ext = filename.rsplit('.', 1)[0] if '.' in filename else url_path
    hash_obj = hashlib.md5(name_without_ext.encode('utf-8'))
    return hash_obj.hexdigest()[:64]


def read_api_key():
    """从 .env 文件读取 API key"""
    env_path = Path(__file__).parent / '.env'
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line.startswith('MINERU_API_KEY'):
                key = line.split('=', 1)[1].strip().strip('"\'')
                return key
    raise ValueError("MINERU_API_KEY not found in .env file")


def submit_task(pdf_url, api_key):
    """提交 PDF 解析任务到 MinerU API，返回 task_id"""
    url = "https://mineru.net/api/v4/extract/task"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {
        "url": pdf_url,
        "model_version": "vlm"
    }

    try:
        print(f"正在提交解析任务: {pdf_url}", file=sys.stderr)
        response = requests.post(url, headers=headers, json=data, timeout=300)
        response.raise_for_status()

        result = response.json()
        print(f"任务提交响应: {json.dumps(result, indent=2)}", file=sys.stderr)

        if 'data' in result and 'task_id' in result['data']:
            return result['data']['task_id']
        elif 'task_id' in result:
            return result['task_id']
        else:
            print("API Response structure:", json.dumps(result, indent=2), file=sys.stderr)
            raise ValueError("task_id not found in API response")

    except requests.exceptions.RequestException as e:
        print(f"提交任务失败: {e}", file=sys.stderr)
        raise


def check_task_status(task_id, api_key):
    """检查任务状态，返回状态信息"""
    url = f"https://mineru.net/api/v4/extract/task/{task_id}"
    headers = {
        "Authorization": f"Bearer {api_key}"
    }

    try:
        response = requests.get(url, headers=headers, timeout=300)
        response.raise_for_status()
        result = response.json()
        return result
    except requests.exceptions.RequestException as e:
        print(f"检查任务状态失败: {e}", file=sys.stderr)
        raise


def wait_for_completion(task_id, api_key, check_interval=30):
    """等待任务完成，返回任务结果"""
    print(f"开始轮询任务状态，task_id: {task_id}", file=sys.stderr)

    while True:
        try:
            result = check_task_status(task_id, api_key)

            if 'data' in result:
                status_info = result['data']
            else:
                status_info = result

            status = status_info.get('state', '')
            print(f"任务状态: {status}", file=sys.stderr)

            if status == 'done':
                print("任务已完成", file=sys.stderr)
                return status_info
            elif status == 'failed':
                error_msg = status_info.get('error', 'Unknown error')
                raise ValueError(f"任务失败: {error_msg}")

            # 继续轮询
            print(f"等待 {check_interval} 秒后重新检查...", file=sys.stderr)
            time.sleep(check_interval)

        except requests.exceptions.RequestException as e:
            print(f"轮询时出错: {e}，将在 {check_interval} 秒后重试", file=sys.stderr)
            time.sleep(check_interval)


def download_and_extract_zip(full_zip_url, api_key, pdf_url=None, output_dir=None, save_content=True):
    """下载 ZIP 文件并提取 Markdown 内容和图像路径

    Args:
        full_zip_url: ZIP 文件下载 URL
        api_key: API 密钥
        pdf_url: 原始 PDF URL，用于生成唯一论文 ID
        output_dir: 可选，保存文件的目录（已弃用，保留兼容性）
        save_content: 是否保存内容到文件

    Returns:
        dict: 包含文件路径信息的字典
    """
    headers = {
        "Authorization": f"Bearer {api_key}"
    }

    # 获取 skill 根目录
    skill_root = Path(__file__).parent.parent

    # 为每篇论文创建独立的报告目录
    # 路径格式: data/reports/{year}_{month}/{arxiv_id}/
    if pdf_url:
        paper_id = get_paper_id(pdf_url)
    else:
        paper_id = get_paper_id(full_zip_url)

    # 生成年月目录名
    current_date = datetime.now()
    year_month = current_date.strftime("%Y_%m")

    # 创建报告目录
    reports_dir = skill_root / 'data' / 'reports' / year_month
    reports_dir.mkdir(parents=True, exist_ok=True)

    # 论文目录
    paper_dir = reports_dir / paper_id
    paper_dir.mkdir(parents=True, exist_ok=True)
    print(f"论文保存目录: {paper_dir} (ID: {paper_id})", file=sys.stderr)

    import shutil

    with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as tmp_zip:
        tmp_zip_path = tmp_zip.name

    try:
        print(f"正在下载解析结果: {full_zip_url}", file=sys.stderr)
        response = requests.get(full_zip_url, headers=headers, stream=True)
        response.raise_for_status()

        # 写入临时文件
        with open(tmp_zip_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)

        # 解压 ZIP 文件
        print("正在解压 ZIP 文件...", file=sys.stderr)
        with zipfile.ZipFile(tmp_zip_path, 'r') as zip_ref:
            # 提取到临时目录
            with tempfile.TemporaryDirectory() as tmp_dir:
                zip_ref.extractall(tmp_dir)

                # 查找 Markdown 文件
                md_files = list(Path(tmp_dir).rglob('*.md'))
                if not md_files:
                    raise ValueError("ZIP 文件中未找到 Markdown 文件")

                # 通常是主要的 markdown 文件
                md_file = md_files[0]
                print(f"找到 Markdown 文件: {md_file}", file=sys.stderr)

                # 查找所有图像文件
                image_extensions = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.webp'}
                image_files = [
                    img for img in Path(tmp_dir).rglob('*')
                    if img.is_file() and img.suffix.lower() in image_extensions
                ]

                print(f"找到 {len(image_files)} 个图像文件", file=sys.stderr)

                # 创建论文专用的 images 目录
                images_dir = paper_dir / 'images'
                images_dir.mkdir(parents=True, exist_ok=True)

                # 清空该论文的图像目录
                if images_dir.exists():
                    for item in images_dir.iterdir():
                        if item.is_file():
                            item.unlink()
                        elif item.is_dir():
                            shutil.rmtree(item)

                # 复制图像文件到论文目录
                for img_file in image_files:
                    relative_path = img_file.relative_to(tmp_dir)
                    dest_path = images_dir / relative_path
                    dest_path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(img_file, dest_path)

                # 复制 md 文件到论文目录
                paper_md_file = paper_dir / 'paper.md'
                shutil.copy2(md_file, paper_md_file)

                print(f"已保存论文 {paper_id} 到: {paper_dir}", file=sys.stderr)
                print(f"- Markdown: {paper_md_file}", file=sys.stderr)
                print(f"- 图像: {images_dir} ({len(image_files)} 个文件)", file=sys.stderr)

                # 从论文目录读取 markdown 内容
                with open(paper_md_file, 'r', encoding='utf-8') as f:
                    markdown_content = f.read()

                # 获取图像相对于论文目录的路径列表
                image_paths = [
                    str(img.relative_to(images_dir))
                    for img in images_dir.rglob('*')
                    if img.is_file() and img.suffix.lower() in image_extensions
                ]

                # 返回路径信息
                return {
                    "paper_id": paper_id,
                    "markdown_file": str(paper_md_file),
                    "images_dir": str(images_dir),
                    "image_files": [str(images_dir / p) for p in image_paths],
                    "paper_dir": str(paper_dir),
                    "markdown_content": markdown_content
                }

    finally:
        # 清理临时文件
        if os.path.exists(tmp_zip_path):
            os.unlink(tmp_zip_path)


def parse_pdf(pdf_url, api_key):
    """调用 MinerU API 解析 PDF（支持异步任务）

    Args:
        pdf_url: PDF 文件 URL
        api_key: API 密钥

    Returns:
        dict: 包含论文解析结果的字典，包括:
            - paper_id: 论文 ID (arxiv_id 或 MD5 哈希)
            - markdown_file: markdown 文件路径
            - images_dir: 图像目录路径
            - image_files: 图像文件路径列表
            - paper_dir: 论文目录路径
            - markdown_content: markdown 内容
    """
    # 1. 提交任务
    task_id = submit_task(pdf_url, api_key)

    # 2. 等待任务完成（每30秒检查一次）
    task_result = wait_for_completion(task_id, api_key, check_interval=30)

    # 3. 下载并提取结果
    full_zip_url = task_result.get('full_zip_url')
    if not full_zip_url:
        raise ValueError("任务结果中未找到 full_zip_url")

    result = download_and_extract_zip(full_zip_url, api_key, pdf_url)

    return result


def main():
    if len(sys.argv) < 2:
        print("Usage: python parser.py <PDF_URL>", file=sys.stderr)
        print("Example: python parser.py https://arxiv.org/pdf/2602.12852v1", file=sys.stderr)
        sys.exit(1)

    pdf_url = sys.argv[1]
    api_key = read_api_key()

    try:
        result = parse_pdf(pdf_url, api_key)

        # 以 JSON 格式输出结果
        output = {
            "paper_id": result['paper_id'],
            "markdown": result['markdown_content'],
            "images": result['image_files'],
            "paper_dir": result['paper_dir']
        }

        print(json.dumps(output, ensure_ascii=False, indent=2))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
