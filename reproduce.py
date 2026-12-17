"""Build and run the original M4 host tests. No camera, firmware or ARM tools."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parent
gcc = shutil.which("gcc")
if not gcc:
    raise SystemExit("Install host GCC and add it to PATH (MSYS2 MinGW on Windows).")
with tempfile.TemporaryDirectory(prefix="apps-menu-") as folder:
    out = Path(folder) / ("menu-test.exe" if os.name == "nt" else "menu-test")
    subprocess.run([gcc, "-std=c11", "-Iinclude", "-Iext-loader", "ext-loader/ext_manifest.c",
                    "ext-loader/test_ext_manifest_host.c", "-o", out], cwd=root, check=True)
    subprocess.run([out], cwd=folder, check=True)
