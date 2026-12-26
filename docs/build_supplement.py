"""Build the Technical Supplement offline without touching the supplied PDF."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

DOCS = Path(__file__).resolve().parent
SOURCE = DOCS / "technical-supplement"


def main():
    version = subprocess.check_output(["pdflatex", "--version"], text=True)
    command = ["pdflatex", "-no-shell-escape", "-halt-on-error", "-interaction=nonstopmode", "main.tex"]
    if "MiKTeX" in version:
        command[1:2] = ["--disable-installer", "--no-shell-escape"]
    print(version.splitlines()[0])
    env = dict(os.environ, SOURCE_DATE_EPOCH="1798156800", openin_any="p", openout_any="p")
    with tempfile.TemporaryDirectory() as work:
        root = Path(work) / "source"
        shutil.copytree(SOURCE, root)
        for _ in range(3):
            run = subprocess.run(command, cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if run.returncode:
                raise RuntimeError(run.stdout[-2400:].decode(errors="replace"))
        log = (root / "main.log").read_text(errors="replace")
        if any(s in log for s in ("Overfull", "undefined references", "undefined citations", "Rerun to get")):
            raise RuntimeError("Inspect the final LaTeX warnings before using this build")
        pdf = (root / "main.pdf").read_bytes()
    if not pdf.startswith(b"%PDF-"):
        raise ValueError("Missing PDF signature")
    target = DOCS.parent / "build" / "technical-supplement.pdf"
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(pdf)
    print(target.name, hashlib.sha256(pdf).hexdigest())
    if pdf == (DOCS / target.name).read_bytes():
        print("Byte match with the supplied PDF")
    else:
        print("Bytes differ. Check the TeX distribution, extracted text and rendered pages.")


if __name__ == "__main__":
    main()
