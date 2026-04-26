"""Compile and run PunyInform games via subprocess."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from .tools import find_dfrotz, find_inform6


@dataclass
class CompileResult:
    z_file: Path
    warnings: list[str] = field(default_factory=list)
    ok: bool = True


def compile_story(
    source: Path,
    *,
    include_paths: list[Path] | None = None,
    z_version: int = 5,
    extra_flags: str = "-SD -e -c -E1",
    output: Path | None = None,
) -> CompileResult:
    """Compile an Inform 6 source file and return the z-code output path."""
    inform6 = find_inform6()
    if inform6 is None:
        raise RuntimeError("inform6 compiler not found - set INFORM6 or place it in Tools/")

    source = Path(source).resolve()
    if output is None:
        output = source.with_suffix(f".z{z_version}")
    output = Path(output).resolve()

    cmd_parts: list[str] = [str(inform6)]

    if include_paths:
        for i, p in enumerate(include_paths):
            prefix = "+" if i == 0 else "++"
            cmd_parts.append(f"{prefix}{p}")

    cmd_parts.append(f"-v{z_version}")
    if extra_flags:
        cmd_parts.extend(extra_flags.split())
    cmd_parts.append(str(source))
    cmd_parts.append(str(output))

    result = subprocess.run(
        cmd_parts,
        capture_output=True,
        text=True,
        cwd=str(source.parent),
        timeout=60,
    )

    warnings = [
        line for line in result.stdout.splitlines()
        if "Warning" in line or "warning" in line
    ]

    if "Error" in result.stdout or "Fatal" in result.stdout or result.returncode != 0:
        raise RuntimeError(
            f"inform6 compilation failed:\n{result.stdout}\n{result.stderr}"
        )

    return CompileResult(z_file=output, warnings=warnings)


@dataclass
class GameOutput:
    """Raw and cleaned transcript from a single dfrotz session."""

    raw: str
    lines: list[str] = field(default_factory=list)
    commands: list[str] = field(default_factory=list)
    quit_after: bool = True

    def __post_init__(self) -> None:
        if not self.lines:
            self.lines = self.raw.splitlines()

    @property
    def text(self) -> str:
        return "\n".join(self.lines)

    def contains(self, needle: str) -> bool:
        return needle.lower() in self.text.lower()

    @property
    def last_command(self) -> str | None:
        if not self.commands:
            return None
        return self.commands[-1]

    def format_commands(self) -> str:
        if not self.commands:
            return "(no game commands sent)"
        return "\n".join(
            f"{index}. {command}" for index, command in enumerate(self.commands, start=1)
        )


class GameSession:
    """Drive a Z-machine game through dfrotz and capture output."""

    def __init__(
        self,
        story_file: Path,
        *,
        dfrotz: Path | None = None,
        width: int = 80,
        height: int = 400,
        seed: int | None = None,
    ) -> None:
        self.story_file = Path(story_file).resolve()
        self.dfrotz = dfrotz or find_dfrotz()
        if self.dfrotz is None:
            raise RuntimeError("dfrotz not found - set DFROTZ or place it in Tools/")
        self.width = width
        self.height = height
        self.seed = seed

    def run(self, commands: list[str], *, quit_after: bool = True) -> GameOutput:
        """Send *commands* to the game and return the full transcript."""
        entered_commands = list(commands)
        cmds = list(entered_commands)
        if quit_after:
            cmds.extend(["quit", "y"])

        input_text = "\n".join(cmds) + "\n"

        cmd: list[str] = [
            str(self.dfrotz),
            "-w", str(self.width),
            "-h", str(self.height),
            "-p",
        ]
        if self.seed is not None:
            cmd.extend(["-s", str(self.seed)])
        cmd.append(str(self.story_file))

        result = subprocess.run(
            cmd,
            input=input_text,
            capture_output=True,
            text=True,
            timeout=30,
        )

        raw = result.stdout
        lines = raw.splitlines()
        cleaned: list[str] = []
        for line in lines:
            if "Are you sure you want to quit?" in line:
                break
            cleaned.append(line)

        return GameOutput(
            raw=raw,
            lines=cleaned,
            commands=entered_commands,
            quit_after=quit_after,
        )
