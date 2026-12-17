import argparse
from collections.abc import Sequence
from pathlib import Path

from comment_extractor.commentor import (
    delete_llm_comments_from_folders,
    llm_comments_from_folders,
)


def parse_args(args: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract or remove # LLM comments in Python files."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    get_comments_parser = subparsers.add_parser(
        "get-comments", help="Extract #LLM comments from Python files in a folder"
    )
    get_comments_parser.add_argument(
        "folders",
        nargs="*",
        type=Path,
        help="Folders to search recursively",
    )

    delete_comments_parser = subparsers.add_parser(
        "delete-comments", help="Delete #LLM comments from Python files in a folder"
    )
    delete_comments_parser.add_argument(
        "folders",
        nargs="*",
        type=Path,
        help="Folders to search recursively",
    )

    return parser.parse_args(args)


def main(args: Sequence[str] | None = None) -> None:
    args = parse_args(args)
    folders = args.folders or [Path.cwd()]
    for folder in folders:
        if not folder.is_dir():
            raise SystemExit(f"Not a folder: {folder}")

    if args.command == "delete-comments":
        delete_llm_comments_from_folders(folders)
    elif args.command == "get-comments":
        files_with_llm_comments = llm_comments_from_folders(Path.cwd(), folders)

        for fl, line_numbers in files_with_llm_comments:
            print(f"{fl}:{line_numbers}")


if __name__ == "__main__":
    main()
