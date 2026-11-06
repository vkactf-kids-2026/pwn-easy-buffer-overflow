"""Verify the intended overwrite, ordinary input and attachment contents."""
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "solution"))
from solve import PAYLOAD

binary = ROOT / "give" / "seventh_face"
flag = b"vka{verification_only}"
with tempfile.TemporaryDirectory() as directory:
    Path(directory, "flag.txt").write_bytes(flag + b"\n")

    def run(data):
        return subprocess.run([str(binary)], input=data, cwd=directory,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=3, check=True).stdout

    for name in (b"Alice\n", b"\n", b"", b"A" * 32 + b"\n"):
        output = run(name)
        assert b"JACKPOT" not in output and flag not in output, output
        assert any(b"Your roll: " + str(n).encode() + b"\n" in output
                   for n in range(1, 7)), output

    for value in (0, 6, 8, 0xffffffff):
        output = run(b"A" * 32 + value.to_bytes(4, "little"))
        assert b"JACKPOT" not in output and flag not in output, output

    assert flag in run(PAYLOAD)
    assert flag in run(PAYLOAD + b"\n")
    # Every byte can arrive separately; the input routine must handle this.
    process = subprocess.Popen([str(binary)], cwd=directory,
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    for byte in PAYLOAD:
        process.stdin.write(bytes([byte]))
        process.stdin.flush()
    process.stdin.close()
    assert flag in process.stdout.read()
    assert process.wait(timeout=3) == 0

    result = subprocess.run([sys.executable, str(ROOT / "solution" / "solve.py"),
                             "--local", str(binary)], cwd=directory,
                            capture_output=True, timeout=5, check=True)
    assert flag in result.stdout

with zipfile.ZipFile(ROOT / "give" / "seventh_face_players.zip") as archive:
    assert set(archive.namelist()) == {
        "seventh_face", "seventh_face.c", "README.md", "Dockerfile", "compose.yaml", "flag.txt"
    }
    assert archive.read("flag.txt") == b"vka{fake_flag_for_local_testing}\n"
    for name in archive.namelist():
        for flag_file in (ROOT / "dev" / "flag.txt", ROOT / "deploy" / "flag.txt"):
            assert flag_file.read_bytes().strip() not in archive.read(name), (flag_file, name)
print("PASS: normal input, wrong rolls, overwrite, bytewise input, solver, archive")
