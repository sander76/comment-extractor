import shutil
from io import StringIO
from pathlib import Path

import pytest

from comment_extractor.commentor import (
    extract_llm_comments,
    llm_comments_from_file,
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
    line_numbers = llm_comments_from_file(fl)
    assert line_numbers == (fl, [2, 5, 10])


def test_all_llm_comments():
    line_numbers = extract_llm_comments(StringIO(commented_text()))
    assert line_numbers == [2, 5, 10]
