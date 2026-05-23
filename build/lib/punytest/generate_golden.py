"""Generate a golden transcript from a reference story file.

Works with both Z-machine (.z3/.z5/.z8) and Glulx (.gblorb/.ulx) games.

Usage::

    # From the original Inform 7 game (Glulx):
    python -m punytest.generate_golden \\
        Dust/Dust.materials/Release/Dust.gblorb \\
        PunyDust/tests/Dust.gblorb.walkthrough.txt \\
        PunyDust/tests/dust.golden.txt

    # From a PunyInform port (Z-machine):
    python -m punytest.generate_golden \\
        PunyDust/Build/dust.z5 \\
        PunyDust/tests/Dust.gblorb.walkthrough.txt \\
        PunyDust/tests/dust.golden.txt
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from .tools import find_dfrotz, find_glulxe

_GLULX_SUFFIXES = {".gblorb", ".ulx", ".blb", ".glx"}


def _load_commands(walkthrough: Path) -> list[tuple[str | None, str]]:
    """Return [(section_or_None, command)] pairs from walkthrough text."""

    def _is_room_header(text: str) -> bool:
        if "?" in text or "!" in text:
            return False
        if text.endswith("."):
            return False
        if "(" in text:
            return False
        if text == "End":
            return False
        return True

    entries: list[tuple[str | None, str]] = []
    current_section: str | None = None

    for raw in walkthrough.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            heading = line[1:].strip()
            if _is_room_header(heading):
                current_section = heading
        else:
            entries.append((current_section, line))

    return entries


def _split_transcript_glulxe(raw: str, commands: list[str]) -> list[tuple[str, str]]:
    parts = re.split(r"\n(?=>)", "\n" + raw)

    results: list[tuple[str, str]] = []
    for i, cmd in enumerate(commands):
        chunk_idx = i + 1
        if chunk_idx >= len(parts):
            break
        chunk = parts[chunk_idx]
        lines = chunk.splitlines()
        first = lines[0][1:].strip() if lines and lines[0].startswith(">") else ""
        rest = lines[1:] if len(lines) > 1 else []

        all_lines: list[str] = []
        if first and "Are you sure you want to quit?" not in first:
            all_lines.append(first)
        all_lines.extend(
            ln for ln in rest
            if ln.strip() and "Are you sure you want to quit?" not in ln
        )
        results.append((cmd, "\n".join(all_lines).strip()))
    return results


def _split_transcript(raw: str, commands: list[str]) -> list[tuple[str, str]]:
    parts = re.split(r"\n(?=> )", "\n" + raw.lstrip())
    results: list[tuple[str, str]] = []

    cmd_iter = iter(commands)
    for part in parts:
        if not part.strip():
            continue
        lines = part.splitlines()
        if not lines:
            continue
        first = lines[0]
        if first.startswith("> "):
            try:
                cmd = next(cmd_iter)
            except StopIteration:
                break
            first_text = first[2:].strip()
            all_lines = []
            if first_text and "Are you sure you want to quit?" not in first_text:
                all_lines.append(first_text)
            all_lines.extend(
                l for l in lines[1:] if l.strip() and "Are you sure you want to quit?" not in l
            )
            response = "\n".join(all_lines).strip()
            results.append((cmd, response))

    return results


def generate(
    story: Path,
    walkthrough: Path,
    output: Path,
    width: int = 80,
    height: int = 400,
) -> None:
    is_glulx = story.suffix.lower() in _GLULX_SUFFIXES

    entries = _load_commands(walkthrough)
    game_commands = [cmd for _, cmd in entries]
    section_at: dict[int, str] = {}
    for i, (section, _) in enumerate(entries):
        if section is not None:
            section_at[i] = section

    input_text = "\n".join(game_commands + ["quit", "y"]) + "\n"

    if is_glulx:
        interp = find_glulxe()
        if interp is None:
            raise RuntimeError("glulxe not found - build it or set GLULXE")
        proc_args = [str(interp), "-q", "-w", str(width), "-h", str(height), str(story)]
    else:
        interp = find_dfrotz()
        if interp is None:
            raise RuntimeError("dfrotz not found - set DFROTZ or run bootstrap_tools")
        proc_args = [str(interp), "-w", str(width), "-h", str(height), "-p", str(story)]

    result = subprocess.run(
        proc_args,
        input=input_text,
        capture_output=True,
        text=True,
        timeout=120,
    )

    pairs = _split_transcript_glulxe(result.stdout, game_commands) if is_glulx else _split_transcript(result.stdout, game_commands)

    with output.open("w", encoding="utf-8") as f:
        prev_section: str | None = None
        for i, (cmd, response) in enumerate(pairs):
            section = section_at.get(i)
            if section and section != prev_section:
                f.write(f"\n# {section}\n")
                prev_section = section
            f.write(f"> {cmd}\n")
            if response:
                for line in response.splitlines():
                    f.write(f"{line}\n")
            f.write("\n")

    print(f"Written {len(pairs)} command/response pairs to {output}")


def main() -> None:
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    story = Path(sys.argv[1])
    walkthrough = Path(sys.argv[2])
    output = Path(sys.argv[3]) if len(sys.argv) > 3 else walkthrough.with_suffix(".golden.txt")

    generate(story, walkthrough, output)


if __name__ == "__main__":
    main()
