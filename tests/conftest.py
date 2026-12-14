"""Team product tests run offline: no key, no network, no cost."""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

FIXTURE_COURSE = Path(__file__).parent / "fixtures" / "course"

# Fake fixture students whose names and emails must never leave list_submissions.
ROSTER_SECRETS = ["Test Student", "@example.test"]

_tmp = tempfile.mkdtemp(prefix="grademate-tests-")
os.environ["GRADEMATE_OFFLINE"] = "1"
os.environ["GRADEMATE_USAGE_LOG"] = os.path.join(_tmp, "usage.jsonl")
os.environ["GRADEMATE_ANSWER_LOG"] = os.path.join(_tmp, "answers.jsonl")
os.environ.pop("GRADEMATE_MIN_SCORE", None)


@pytest.fixture
def course(tmp_path):
    """A copy of the committed fake course (tests/fixtures/course/README.md).

    Tests work on the copy so they can prove the source drop is never changed.
    """
    source = tmp_path / "course"
    shutil.copytree(FIXTURE_COURSE, source)
    return source


@pytest.fixture(scope="session")
def index():
    from src.chunk import load_corpus
    from src.index import build

    return build(load_corpus(ROOT / "data" / "corpus"))


@pytest.fixture(scope="session")
def tmpdir_session():
    return Path(_tmp)
