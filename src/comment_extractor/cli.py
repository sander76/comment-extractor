import argparse
from pathlib import Path

from comment_extractor.commentor import llm_comments_from_file


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Manage #LLM comments in Python files."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    get_comments_parser = subparsers.add_parser(
        "get-comments", help="Extract #LLM comments from Python files in a folder"
    )
    get_comments_parser.add_argument(
        "folder", type=Path, help="Folder to search recursively"
    )

    subparsers.add_parser("delete-comments", help="Delete #LLM comments")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.command == "delete-comments":
        raise NotImplementedError

    if not args.folder.is_dir():
        raise SystemExit(f"Not a folder: {args.folder}")

    for file_path in sorted(args.folder.rglob("*.py")):
        fl, line_numbers = llm_comments_from_file(file_path)
        if line_numbers:
            print(f"{fl}:{line_numbers}")


if __name__ == "__main__":
    main()
