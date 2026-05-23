"""Assertion helpers for PunyInform game testing."""

from __future__ import annotations

from .runner import GameOutput


def _failure_details(output: GameOutput, headline: str) -> str:
    """Return a detailed failure message with command context."""
    lines = [headline]
    if output.last_command is not None:
        lines.append(f"Last command: {output.last_command!r}")
    lines.append("--- Commands sent ---")
    lines.append(output.format_commands())
    lines.append("--- Actual output ---")
    lines.append(output.text)
    return "\n".join(lines)


def assert_output_contains(output: GameOutput, text: str, msg: str = "") -> None:
    """Assert that *text* appears somewhere in the game output (case-insensitive)."""
    if not output.contains(text):
        ctx = msg or f"Expected output to contain: {text!r}"
        raise AssertionError(_failure_details(output, ctx))


def assert_output_not_contains(output: GameOutput, text: str, msg: str = "") -> None:
    """Assert that *text* does NOT appear in the game output."""
    if output.contains(text):
        ctx = msg or f"Expected output NOT to contain: {text!r}"
        raise AssertionError(_failure_details(output, ctx))


def assert_at_room(output: GameOutput, room_name: str) -> None:
    """Assert the transcript indicates the player is in *room_name*."""
    if not output.contains(room_name):
        raise AssertionError(_failure_details(output, f"Expected to be in room {room_name!r}"))
