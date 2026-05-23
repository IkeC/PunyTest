"""Locate external tools (dfrotz, glulxe, inform6) used by punytest."""

from __future__ import annotations

import os
import shutil
from pathlib import Path


def _candidate_tools_dirs() -> list[Path]:
    dirs: list[Path] = []

    explicit_tools = os.environ.get("PUNYTEST_TOOLS_DIR")
    if explicit_tools:
        dirs.append(Path(explicit_tools))

    workspace = os.environ.get("PUNYTEST_WORKSPACE")
    if workspace:
        dirs.append(Path(workspace) / "Tools")

    cwd = Path.cwd().resolve()
    dirs.append(cwd / "Tools")
    dirs.extend(parent / "Tools" for parent in cwd.parents)

    unique: list[Path] = []
    seen: set[str] = set()
    for path in dirs:
        key = str(path.resolve())
        if key in seen:
            continue
        seen.add(key)
        unique.append(path)
    return unique


def _find(name: str, env_var: str, extra_names: list[str] | None = None) -> Path | None:
    env = os.environ.get(env_var)
    if env:
        p = Path(env)
        if p.is_file():
            return p

    candidates = [name]
    if extra_names:
        candidates.extend(extra_names)

    for tools_dir in _candidate_tools_dirs():
        for n in candidates:
            for suffix in ("", ".exe"):
                p = tools_dir / f"{n}{suffix}"
                if p.is_file():
                    return p

    for n in candidates:
        found = shutil.which(n)
        if found:
            return Path(found)

    return None


def find_dfrotz() -> Path | None:
    return _find("dfrotz", "DFROTZ")


def find_glulxe() -> Path | None:
    return _find("glulxe", "GLULXE")


def find_inform6() -> Path | None:
    return _find("inform6", "INFORM6", extra_names=["inform"])
