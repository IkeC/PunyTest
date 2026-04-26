# PunyTest

`PunyTest` is a reusable pytest helper library for PunyInform text-adventure games.

## Install

From a game repository located next to this repo (for example `C:\Source\MyPunyGame`):

```powershell
cd C:\Source\MyPunyGame
python -m pip install -e ..\PunyTest
```

## Quick start

```powershell
python -m pytest
python -m pytest -k "room"
```

## Package layout

| Path | Purpose |
|---|---|
| `punytest/runner.py` | Compiles `.inf` sources (optional) and runs games through `dfrotz` |
| `punytest/asserts.py` | Assertion helpers (`assert_output_contains`, `assert_at_room`, ...) |
| `punytest/conftest_base.py` | Shared fixtures and pytest markers |
| `punytest/tools.py` | Finds `dfrotz`, `glulxe`, and `inform6` from env vars, `Tools/`, or PATH |
| `punytest/bootstrap_tools.py` | Downloads Windows binaries into the selected `Tools/` directory |
| `punytest/generate_golden.py` | Generates command-by-command golden transcripts |

## Tool resolution

`PunyTest` checks these locations in order:

1. Environment variable overrides (`DFROTZ`, `GLULXE`, `INFORM6`)
2. `Tools/` discovered from `PUNYTEST_TOOLS_DIR`, `PUNYTEST_WORKSPACE`, current working directory, and their parent folders
3. Executables available on `PATH`

You can force a tools folder with:

```powershell
$env:PUNYTEST_TOOLS_DIR = "C:\Source\PunyTest\Tools"
```
