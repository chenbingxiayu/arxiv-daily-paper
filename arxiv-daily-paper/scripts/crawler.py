#!/usr/bin/env python3
"""arXiv Daily Crawler Script

This script crawls arXiv for papers matching given keywords,
processes them using the paper-reader skill, and generates
individual and summary reports.

Uses the arxiv library directly without external project dependencies.
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

try:
    import arxiv
except ImportError:
    print("Please install arxiv: pip install arxiv", file=sys.stderr)
    sys.exit(1)


class ArxivPaper:
    """Simple paper data class."""

    def __init__(self, result: arxiv.Result):
        self.arxiv_id = result.entry_id.split("/")[-1]
        self.title = result.title
        self.authors = [author.name for author in result.authors]
        self.summary = result.summary
        self.published = result.published
        self.pdf_url = result.pdf_url
        self.categories = [cat for cat in result.categories] if result.categories else []
        self.primary_category = result.primary_category
        self.entry = result


def search_papers(keywords: list, days_back: int = 1, max_results: int = 50) -> list:
    """Search arXiv for papers matching keywords.

    Args:
        keywords: List of search keywords
        days_back: Number of days to search back
        max_results: Maximum number of results

    Returns:
        List of ArxivPaper objects
    """
    # Build query from keywords
    query = " OR ".join([f'all:"{kw}"' for kw in keywords])

    # Calculate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days_back)

    print(f"Searching arXiv with keywords: {keywords}")
    print(f"Date range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")

    # Search using arxiv library
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.SubmittedDate,
        sort_order=arxiv.SortOrder.Descending
    )

    papers = []
    try:
        for result in search.results():
            # Filter by date
            if result.published.replace(tzinfo=None) >= start_date:
                papers.append(ArxivPaper(result))
    except Exception as e:
        print(f"Error during search: {e}", file=sys.stderr)

    print(f"Found {len(papers)} papers")
    return papers


def get_paper_by_id(arxiv_id: str) -> Optional[ArxivPaper]:
    """Get a specific paper by arXiv ID.

    Args:
        arxiv_id: The arXiv ID

    Returns:
        ArxivPaper object or None
    """
    print(f"Fetching paper: {arxiv_id}")

    search = arxiv.Search(id_list=[arxiv_id])

    try:
        for result in search.results():
            return ArxivPaper(result)
    except Exception as e:
        print(f"Error fetching paper: {e}", file=sys.stderr)

    return None


def papers_to_json(papers: list) -> str:
    """Convert papers list to JSON string.

    Args:
        papers: List of ArxivPaper objects

    Returns:
        JSON string
    """
    data = []
    for paper in papers:
        data.append({
            "arxiv_id": paper.arxiv_id,
            "title": paper.title,
            "authors": paper.authors,
            "summary": paper.summary,
            "published": paper.published.isoformat() if paper.published else None,
            "pdf_url": paper.pdf_url,
            "categories": paper.categories,
            "primary_category": paper.primary_category,
        })
    return json.dumps(data, ensure_ascii=False, indent=2)


def main():
    parser = argparse.ArgumentParser(
        description="arXiv Daily Crawler - Search and analyze papers"
    )

    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Search command
    search_parser = subparsers.add_parser("search", help="Search for papers")
    search_parser.add_argument(
        "--keywords", "-k",
        nargs="+",
        required=True,
        help="Search keywords"
    )
    search_parser.add_argument(
        "--days", "-d",
        type=int,
        default=1,
        help="Days back to search (default: 1)"
    )
    search_parser.add_argument(
        "--max-results", "-m",
        type=int,
        default=50,
        help="Maximum results (default: 50)"
    )
    search_parser.add_argument(
        "--output", "-o",
        help="Output JSON file path"
    )

    # Get command
    get_parser = subparsers.add_parser("get", help="Get paper by ID")
    get_parser.add_argument(
        "--id", "-i",
        required=True,
        help="arXiv ID"
    )

    args = parser.parse_args()

    if args.command == "search":
        papers = search_papers(
            keywords=args.keywords,
            days_back=args.days,
            max_results=args.max_results
        )

        json_output = papers_to_json(papers)

        if args.output:
            Path(args.output).parent.mkdir(parents=True, exist_ok=True)
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(json_output)
            print(f"Saved {len(papers)} papers to {args.output}")
        else:
            print(json_output)

    elif args.command == "get":
        paper = get_paper_by_id(args.id)
        if paper:
            print(papers_to_json([paper]))
        else:
            print(f"Paper {args.id} not found", file=sys.stderr)
            sys.exit(1)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()