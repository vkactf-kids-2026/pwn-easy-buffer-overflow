"""Build and package the Linux x86-64 player attachment."""
import os
from pathlib import Path
import platform
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]

if platform.system() != "Linux" or platform.machine() != "x86_64":
    raise SystemExit("Build on Linux x86-64 (WSL is supported).")

give = ROOT / "give"
give.mkdir(exist_ok=True)
deploy = ROOT / "deploy"
deploy.mkdir(exist_ok=True)
subprocess.run([
    os.environ.get("CC", "gcc"), "-std=c11", "-O0", "-Wall", "-Wextra",
    "-fstack-protector-strong", "-fPIE", "-pie",
    "-Wl,-z,relro,-z,now,-z,noexecstack",
    str(ROOT / "dev" / "seventh_face.c"), "-o", str(give / "seventh_face"),
], check=True)
shutil.copyfile(ROOT / "dev" / "seventh_face.c", give / "seventh_face.c")
shutil.copyfile(ROOT / "dev" / "player_README.md", give / "README.md")
shutil.copyfile(ROOT / "dev" / "seventh_face.c", deploy / "seventh_face.c")
shutil.copyfile(deploy / "Dockerfile", give / "Dockerfile")
shutil.copyfile(ROOT / "dev" / "player_compose.yaml", give / "compose.yaml")
(give / "flag.txt").write_text("vka{fake_flag_for_local_testing}\n", encoding="utf-8")
with zipfile.ZipFile(give / "seventh_face_players.zip", "w", zipfile.ZIP_DEFLATED) as archive:
    for name in ("seventh_face", "seventh_face.c", "README.md", "Dockerfile", "compose.yaml", "flag.txt"):
        archive.write(give / name, name)
print("Built give/seventh_face and give/seventh_face_players.zip")
