"""Print #LLM comments found in Python files under a folder."""

import re
from io import TextIOBase
from pathlib import Path

ai_comment = re.compile(r"#\s{0,2}LLM.+")


def extract_llm_comments(text: TextIOBase) -> list[int]:
    lines = []
    for line_nr, line in enumerate(text):
        if ai_comment.search(line):
            lines.append(line_nr + 1)  # enumerate starts at zero. line numbers at 1
    return lines


def llm_comments_from_file(file: Path) -> tuple[Path, list[int]]:

    with open(file) as fl:
        lines = extract_llm_comments(fl)

    return file, lines
