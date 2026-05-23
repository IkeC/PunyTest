"""Download dfrotz.exe and inform6.exe into a Tools directory.

Run once from your game repository root, or set PUNYTEST_TOOLS_DIR:

    python -m punytest.bootstrap_tools
"""

from __future__ import annotations

import io
import json
import os
import urllib.request
import zipfile
from pathlib import Path


def _tools_dir() -> Path:
    explicit = os.environ.get("PUNYTEST_TOOLS_DIR")
    if explicit:
        return Path(explicit)
    return Path.cwd() / "Tools"


def _download(url: str, label: str) -> bytes:
    print(f"  Downloading {label} ...")
    req = urllib.request.Request(url, headers={"User-Agent": "Python/punytest-bootstrap"})
    resp = urllib.request.urlopen(req, timeout=60)
    data = resp.read()
    print(f"  Downloaded {len(data)} bytes")
    return data


def ensure_dfrotz(tools_dir: Path) -> Path:
    dest = tools_dir / "dfrotz.exe"
    if dest.is_file():
        print(f"dfrotz already present: {dest}")
        return dest
    url = "https://ifarchive.org/if-archive/infocom/interpreters/frotz/dfrotz.zip"
    data = _download(url, "dfrotz.zip")
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        zf.extract("dfrotz.exe", tools_dir)
    print(f"Installed dfrotz -> {dest}")
    return dest


def ensure_inform6(tools_dir: Path) -> Path:
    dest = tools_dir / "inform6.exe"
    if dest.is_file():
        print(f"inform6 already present: {dest}")
        return dest

    api_url = "https://api.github.com/repos/DavidKinder/Inform6/releases"
    req = urllib.request.Request(api_url, headers={"User-Agent": "Python/punytest-bootstrap"})
    resp = urllib.request.urlopen(req, timeout=15)
    releases = json.loads(resp.read())
    for rel in releases:
        for asset in rel.get("assets", []):
            if "win32" in asset["name"]:
                data = _download(asset["browser_download_url"], asset["name"])
                with zipfile.ZipFile(io.BytesIO(data)) as zf:
                    zf.extract("inform6.exe", tools_dir)
                print(f"Installed inform6 -> {dest}")
                return dest
    raise RuntimeError("Could not find a win32 inform6 release on GitHub")


def main() -> None:
    tools_dir = _tools_dir()
    os.makedirs(tools_dir, exist_ok=True)
    print(f"Tools directory: {tools_dir}\n")
    ensure_dfrotz(tools_dir)
    print()
    ensure_inform6(tools_dir)
    print("\nDone. You can now run: python -m pytest")


if __name__ == "__main__":
    main()
