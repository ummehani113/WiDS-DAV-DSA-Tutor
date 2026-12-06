"""Download the CP-Algorithms articles into data/raw/cp-algorithms.

Usage:  python scripts/fetch_corpus.py

CP-Algorithms (https://cp-algorithms.com) is licensed CC BY-SA 4.0. We download it
instead of copying it into this repo, and we pin one exact version (a "commit") so
that everyone in the course works with identical text.
"""
import _path  # noqa: F401
import shutil
import subprocess
import sys

from tutor import config

REPO = "https://github.com/cp-algorithms/cp-algorithms.git"
COMMIT = "9392ad98aabadd2bc2feab65b91881918dfe560e"  # pinned for reproducibility
DEST = config.RAW_DIR / "cp-algorithms"


def run(*args, cwd=None):
    subprocess.run(args, cwd=cwd, check=True)


def main():
    if shutil.which("git") is None:
        sys.exit("git is not installed. See setup/setup_guide.md.")
    if (DEST / "src").exists():
        print(f"Already downloaded: {DEST}")
    else:
        DEST.mkdir(parents=True, exist_ok=True)
        run("git", "init", "-q", cwd=DEST)
        run("git", "remote", "add", "origin", REPO, cwd=DEST)
        run("git", "fetch", "-q", "--depth", "1", "origin", COMMIT, cwd=DEST)
        run("git", "checkout", "-q", "FETCH_HEAD", cwd=DEST)
    articles = [p for p in (DEST / "src").rglob("*.md") if p.parent != DEST / "src"]
    print(f"OK: {len(articles)} articles in {DEST / 'src'}")
    print("License: CC BY-SA 4.0 (https://github.com/cp-algorithms/cp-algorithms/blob/main/LICENSE)")


if __name__ == "__main__":
    main()
