import shutil
from io import StringIO
from pathlib import Path

import pytest

from comment_extractor.commentor import (
    extract_llm_comments,
    llm_comments_from_file,
    walk_files,
)
from tests import test_files


def commented_text():
    return """def go():
        # LLM implement this
        print('something')

    #LLM! make this cleaner.
    # remove all comments.
    # and replace with docstrings.

    # this is a comment that should not be removed.
    class Someclass:...  #LLM: this should be removed.

    # this comment must also be left alone.
    """


@pytest.fixture
def test_folder(tmp_path: Path):
    test_folder = Path(test_files.__file__).parent

    target_folder = tmp_path / "test_folder"
    shutil.copytree(test_folder, target_folder)
    return target_folder


def test_file(test_folder):
    fl = test_folder / "file_1.py"
    line_numbers = list(llm_comments_from_file(fl))
    assert line_numbers == [2, 6, 12]


def test_all_llm_comments():
    line_numbers = list(extract_llm_comments(StringIO(commented_text())))
    assert line_numbers == [2, 5, 10]


def test_llm_comments_are_case_insensitive():
    line_numbers = list(
        extract_llm_comments(StringIO("# llm handle this\n# Llm handle this\n"))
    )
    assert line_numbers == [1, 2]


def test_walk_repo_root(tmp_path):

    visible_file = tmp_path / "visible.py"
    visible_file.touch()
    (tmp_path / ".hidden" / "folder_inside_hidden").mkdir(exist_ok=True, parents=True)
    hidden_file = tmp_path / ".hidden" / "hidden.py"
    hidden_file.touch()
    hidden_file_2 = tmp_path / ".hidden" / "folder_inside_hidden" / "non-hidden.py"
    hidden_file_2.touch()

    fls = list(walk_files([tmp_path]))

    assert fls == [tmp_path / "visible.py"]
