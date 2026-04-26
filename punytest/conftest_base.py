"""Shared pytest fixtures for PunyInform game testing.

Import these in your game's conftest.py::

    from punytest.conftest_base import *  # noqa: F401,F403
"""

from __future__ import annotations

from pathlib import Path

import pytest

from .runner import GameSession, compile_story
from .tools import find_dfrotz, find_inform6


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "room(name): mark test as belonging to a specific room")
    config.addinivalue_line("markers", "feature(name): mark test as belonging to a feature")
    config.addinivalue_line("markers", "needs_compile: test requires the inform6 compiler")


_has_dfrotz = find_dfrotz() is not None
_has_inform6 = find_inform6() is not None


@pytest.fixture(scope="session")
def story_source() -> Path:
    raise NotImplementedError("Define a 'story_source' fixture in your game's conftest.py")


@pytest.fixture(scope="session")
def story_z5() -> Path:
    raise NotImplementedError("Define a 'story_z5' fixture in your game's conftest.py")


@pytest.fixture(scope="session")
def include_paths() -> list[Path]:
    return []


@pytest.fixture(scope="session")
def compiled_game(story_source: Path, story_z5: Path | None, include_paths: list[Path]) -> Path:
    if story_z5 and story_z5.is_file():
        return story_z5

    if not _has_inform6:
        pytest.skip("inform6 not found and no pre-built .z5 available")

    result = compile_story(story_source, include_paths=include_paths)
    return result.z_file


@pytest.fixture
def game(compiled_game: Path) -> GameSession:
    if not _has_dfrotz:
        pytest.skip("dfrotz not found")
    return GameSession(compiled_game)
