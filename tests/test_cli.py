from textwrap import dedent

import pytest

from comment_extractor.cli import main


def test_get_comments_accepts_multiple_folders(tmp_path, monkeypatch, capsys):
    folders = [tmp_path / "first", tmp_path / "second"]
    for folder in folders:
        folder.mkdir()
        (folder / "example.py").write_text("# LLM process this\n")

    monkeypatch.chdir(tmp_path)
    main(["get-comments", "first", "second"])

    assert capsys.readouterr().out.splitlines() == [
        "first/example.py:[1]",
        "second/example.py:[1]",
    ]


@pytest.mark.parametrize(
    ("source_text", "expected_text"),
    [
        (
            """\
            # LLM remove this
            print('keep')
            """,
            """\
            print('keep')
            """,
        ),
        (
            """\
            #LLM! remove this
            """,
            "",
        ),
        (
            """\
            value = 1  # LLM remove this

            """,
            dedent("value = 1  \n\n"),
        ),
        (
            """\
            # LLM remove this block
            # continuation
            print('keep')
            """,
            """\
            print('keep')
            """,
        ),
        (
            """\
            # ordinary comment
            # another ordinary comment
            print('keep')
            """,
            """\
            # ordinary comment
            # another ordinary comment
            print('keep')
            """,
        ),
        (
            """\
            # ordinary comment
            # another ordinary comment
            print('keep')#LLM remove
            """,
            """\
            # ordinary comment
            # another ordinary comment
            print('keep')
            """,
        ),
    ],
)
def test_delete_comments_removes_only_llm_blocks(tmp_path, source_text, expected_text):
    source = tmp_path / "example.py"
    source.write_text(dedent(source_text))

    main(["delete-comments", str(tmp_path)])

    assert source.read_text() == dedent(expected_text)
