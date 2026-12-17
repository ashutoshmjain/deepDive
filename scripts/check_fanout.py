#!/usr/bin/env python3
"""Post-mirror drift gate for the Step-3 fan-out (see GEMINI.md Step 3).

Recomputes every workbench -> standalone pair from the Step-1 mirror list
and blob-compares them with `git hash-object`. Exit 0 = every copy is an
exact mirror (safe to commit/push). Any NON-ZERO exit (unmirrored or
modified copy) means STOP: do not commit, do not push, re-mirror first.
"""
import hashlib
import os
import subprocess
import sys
from pathlib import Path

WORKBENCH = Path(os.environ.get("DEEPDIVE_DIR", "")).resolve() if os.environ.get("DEEPDIVE_DIR") else Path(__file__).resolve().parent.parent
MDINGEST = Path(os.environ.get("MDINGEST_DIR", "")).resolve() if os.environ.get("MDINGEST_DIR") else WORKBENCH.parent / "mdIngest"

# Merged structure (Batch 9): the standalone ddma repo is archived and gone
# from this protocol. Every file under mdIngest/ingest/ and mdIngest/ddma/
# (except the live settings.json) must byte-match its deepDive counterpart.
SKIP_DIRS = {".git", "__pycache__", "node_modules", "target", "book", "personal_beats"}
SKIP_FILES = {"settings.json", "generated_archetypes.json"}


def mirror_tree_files(sub):
    base = MDINGEST / sub
    # Issue 253: prefer git-tracked files in mdIngest so gitignored runtime caches
    # (e.g. ddma/clips/*.mp3, ddma/previews/*.mp3, ddma/scratch/ep*_equations*.json)
    # never trigger false-positive fan-out drift on Windows or WSL.
    try:
        res = subprocess.run(
            ["git", "-C", str(MDINGEST), "ls-files", "-z", "--", sub],
            capture_output=True, check=True,
        )
        raw = [p for p in res.stdout.decode("utf-8", errors="replace").split("\0") if p]
        files = []
        prefix = sub.rstrip("/") + "/"
        for rel in sorted(raw):
            if not rel.startswith(prefix):
                continue
            inner = rel[len(prefix):]
            parts = inner.split("/")
            if any(part in SKIP_DIRS for part in parts[:-1]):
                continue
            fn = parts[-1]
            if fn in SKIP_FILES or fn.endswith(".pyc"):
                continue
            if (MDINGEST / rel).is_file():
                files.append(inner)
        if files:
            return files
    except Exception:
        pass
    files = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for fn in sorted(filenames):
            if fn in SKIP_FILES or fn.endswith(".pyc"):
                continue
            files.append(Path(dirpath, fn).relative_to(base).as_posix())
    return files


PAIRS = (
    [(WORKBENCH / "ingest" / f, MDINGEST / "ingest" / f) for f in mirror_tree_files("ingest")]
    + [(WORKBENCH / "ddma" / f, MDINGEST / "ddma" / f) for f in mirror_tree_files("ddma")]
    + [(WORKBENCH / "rclone" / f, MDINGEST / "rclone" / f) for f in (
        "bisync-filters.txt", "disable-sync.sh", "sync-gdrive.sh", "sync-lease.sh",
    )]
    + [(WORKBENCH / "scripts" / "verify_post_push.py", MDINGEST / "scripts" / "verify_post_push.py")]
    + [(WORKBENCH / "scripts" / "smoke_regression.py", MDINGEST / "scripts" / "smoke_regression.py")]
    + [(WORKBENCH / "requirements.txt", MDINGEST / "requirements.txt")]
    + [(WORKBENCH / "settings.template.json", MDINGEST / "settings.template.json")]
)


def blob_sha(path: Path) -> str:
    try:
        out = subprocess.run(
            ["git", "hash-object", str(path)],
            capture_output=True, text=True, check=True,
        )
        return out.stdout.strip()
    except Exception:
        data = path.read_bytes()
        return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main() -> int:
    failures = 0
    if (MDINGEST / "ddma" / "personal_beats").exists():
        print("FAIL (deepDive-only directory present in mdIngest): mdIngest/ddma/personal_beats")
        failures += 1
    for src, dst in PAIRS:
        label = f"{src.relative_to(WORKBENCH)} -> {dst.parent.name}/{dst.name}"
        if not src.exists():
            print(f"FAIL (workbench source missing -- spec drift): {label}")
            failures += 1
        elif not dst.exists():
            print(f"FAIL (unmirrored -- destination missing): {label}")
            failures += 1
        elif blob_sha(src) != blob_sha(dst):
            print(f"FAIL (modified copy -- blob mismatch): {label}")
            failures += 1
        else:
            print(f"ok: {label}")
    if failures:
        print(f"{failures} pair(s) out of sync -- STOP, do not commit or push.")
        return 1
    print("All pairs in sync.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
