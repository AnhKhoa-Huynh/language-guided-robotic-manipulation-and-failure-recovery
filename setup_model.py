"""Install only the checksum-pinned Panda files from the source repository."""

from hashlib import sha256
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

source = "https://github.com/AnhKhoa-Huynh/robot-arm-system-identification-control.git"
revision = "0c17a4c3f8650d1e95e668928ce01f23bebfc0a8"
with TemporaryDirectory() as tmp:
    for line in Path("MODEL.sha256").read_text().splitlines():
        digest, filename = line.split()
        target = Path(filename)
        if not target.exists():
            if not (Path(tmp) / ".git").exists():
                run(["git", "init", "-q", tmp], check=True)
                run(
                    ["git", "-C", tmp, "fetch", "--depth=1", source, revision],
                    check=True,
                )
            data = run(
                ["git", "-C", tmp, "show", revision + ":" + filename],
                capture_output=True,
                check=True,
            ).stdout
            if sha256(data).hexdigest() != digest:
                raise ValueError(filename)
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(data)
        if sha256(target.read_bytes()).hexdigest() != digest:
            raise ValueError(filename)
print("Verified Panda model")
