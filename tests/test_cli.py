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
