"""Find and process # LLM comments in Python source."""

import io
import re
import tokenize
from collections.abc import Generator, Sequence
from io import TextIOBase
from pathlib import Path

ai_comment = re.compile(r"#\s{0,2}[Ll][Ll][Mm].+")


def _llm_comment_blocks(source: str) -> list[list[tokenize.TokenInfo]]:
    """Group each `# LLM` comment with immediately following comment-only lines.

    Tokenization distinguishes real comments from `#` characters in strings.
    A tagged inline comment stands alone; a tagged full-line comment absorbs
    consecutive comment-only lines until a blank line or code line intervenes.
    """
    lines = source.splitlines(keepends=True)
    comments = [
        token
        for token in tokenize.generate_tokens(io.StringIO(source).readline)
        if token.type == tokenize.COMMENT
    ]
    blocks: list[list[tokenize.TokenInfo]] = []
    index = 0

    while index < len(comments):
        comment = comments[index]
        if not ai_comment.match(comment.string):
            index += 1
            continue

        block = [comment]
        index += 1
        prefix = lines[comment.start[0] - 1][: comment.start[1]]
        if prefix.strip():
            blocks.append(block)
            continue

        previous = comment
        while index < len(comments):
            following = comments[index]
            row_prefix = lines[following.start[0] - 1][: following.start[1]]
            if following.start[0] != previous.end[0] + 1 or row_prefix.strip():
                break
            block.append(following)
            previous = following
            index += 1

        blocks.append(block)

    return blocks


def extract_llm_comment_blocks(source: str) -> list[str]:
    return [
        "\n".join(comment.string for comment in block)
        for block in _llm_comment_blocks(source)
    ]


def remove_llm_comment_blocks(source: str) -> str:
    """Delete tagged comment-only lines and strip tagged inline comments."""
    lines = source.splitlines(keepends=True)
    removed_rows: set[int] = set()
    for block in _llm_comment_blocks(source):
        for comment in block:
            row, start = comment.start
            _, end = comment.end
            line_index = row - 1
            line = lines[line_index]
            if not line[:start].strip():
                removed_rows.add(line_index)
            else:
                lines[line_index] = line[:start] + line[end:]
    return "".join(
        line for index, line in enumerate(lines) if index not in removed_rows
    )


def delete_llm_comments_from_folders(folders: Sequence[Path]) -> None:
    for file in walk_files(folders):
        with file.open("r", encoding="utf-8", newline="") as source_file:
            source = source_file.read()
        if not extract_llm_comment_blocks(source):
            continue

        cleaned_source = remove_llm_comment_blocks(source)
        with file.open("w", encoding="utf-8", newline="") as source_file:
            source_file.write(cleaned_source)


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
