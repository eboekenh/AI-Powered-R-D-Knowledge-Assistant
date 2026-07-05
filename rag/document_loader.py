"""Loads and chunks the Markdown R&D reports for embedding/indexing."""

from __future__ import annotations

import glob
import os
import re
from dataclasses import dataclass

from langchain_text_splitters import RecursiveCharacterTextSplitter

from utils import config


@dataclass
class DocChunk:
    text: str
    report_id: str
    project_name: str
    category: str
    source_file: str


def _extract_field(pattern: str, text: str, default: str = "") -> str:
    match = re.search(pattern, text)
    return match.group(1).strip() if match else default


def load_reports() -> list[dict]:
    """Load every markdown report into memory with parsed metadata."""
    reports = []
    for file_path in sorted(glob.glob(os.path.join(config.REPORTS_DIR, "*.md"))):
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()

        report_id = _extract_field(r"\*\*Report ID:\*\*\s*(.+)", text, os.path.basename(file_path))
        category = _extract_field(r"\*\*Category:\*\*\s*(.+)", text, "Unknown")
        title_match = re.search(r"^# Report [\w-]+: (.+)$", text, re.MULTILINE)
        project_name = title_match.group(1).strip() if title_match else report_id

        reports.append(
            {
                "report_id": report_id,
                "project_name": project_name,
                "category": category,
                "text": text,
                "source_file": os.path.basename(file_path),
            }
        )
    return reports


def chunk_reports(reports: list[dict]) -> list[DocChunk]:
    """Split each report into overlapping chunks, preserving metadata."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        separators=["\n## ", "\n### ", "\n\n", "\n", " "],
    )

    chunks: list[DocChunk] = []
    for report in reports:
        for piece in splitter.split_text(report["text"]):
            chunks.append(
                DocChunk(
                    text=piece,
                    report_id=report["report_id"],
                    project_name=report["project_name"],
                    category=report["category"],
                    source_file=report["source_file"],
                )
            )
    return chunks
