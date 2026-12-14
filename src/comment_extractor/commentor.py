"""Print #LLM comments found in Python files under a folder."""

import re
from collections.abc import Generator, Sequence
from io import TextIOBase
from pathlib import Path

ai_comment = re.compile(r"#\s{0,2}[Ll][Ll][Mm].+")


def extract_llm_comments(text: TextIOBase) -> Generator[int]:
    for line_nr, line in enumerate(text):
        if ai_comment.search(line):
            yield line_nr + 1


def llm_comments_from_file(file: Path) -> list[int]:
    with open(file) as fl:
        lines = list(extract_llm_comments(fl))

    return lines


def walk_files(folders: Sequence[str] | Sequence[Path]) -> Generator[Path]:
    for folder in folders:
        yield from Path(folder).glob("*.py")

        for fldr in Path(folder).glob("*/"):
            if fldr.parts[-1].startswith("."):
                continue
            else:
                yield from walk_files((fldr,))


def llm_comments_from_folders(cwd: Path, folders: Path) -> list[tuple[Path, list[int]]]:
    files_with_comments: list[tuple[Path, list[int]]] = []

    rel_folders = [(fldr.resolve()).relative_to(cwd) for fldr in folders]
    for fl in walk_files(rel_folders):
        llm_comments = llm_comments_from_file(fl)
        if llm_comments:
            files_with_comments.append((fl, llm_comments))

    return files_with_comments
