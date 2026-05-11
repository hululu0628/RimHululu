"""Build RimHululu into a standalone executable using PyInstaller."""
import os
import subprocess
import sys
from pathlib import Path


def build():
    root = Path(__file__).parent.parent
    main_path = root / "src" / "main.py"

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", "RimHululu",
        "--windowed",
        "--onefile",
        "--clean",
        "--add-data", f"{root / 'DESIGN.md'};.",
        str(main_path),
    ]

    print(f"Building from: {root}")
    print(f"Command: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=str(root))
    if result.returncode == 0:
        print("Build successful!")
    else:
        print(f"Build failed with code {result.returncode}")
        sys.exit(result.returncode)


if __name__ == "__main__":
    build()
