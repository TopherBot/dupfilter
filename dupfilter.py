#!/usr/bin/env python3
"""dupfilter – Detect duplicate files in a directory.

Features:
- Recursive scan
- SHA‑256 hash comparison
- Graceful error handling
- Idempotent, concise output
"""

import hashlib
import os
import sys
from collections import defaultdict
from pathlib import Path

def compute_hash(file_path: Path, chunk_size: int = 8192) -> str:
    """Return SHA‑256 hex digest of a file.
    Handles I/O errors and returns an empty string on failure.
    """
    try:
        hasher = hashlib.sha256()
        with file_path.open('rb') as f:
            for chunk in iter(lambda: f.read(chunk_size), b''):
                hasher.update(chunk)
        return hasher.hexdigest()
    except (OSError, PermissionError) as e:
        print(f"[WARN] Unable to read '{file_path}': {e}", file=sys.stderr)
        return ""

def gather_files(root: Path) -> list[Path]:
    """Collect regular files under *root* recursively.
    Skips broken symlinks and inaccessible directories.
    """
    files = []
    for dirpath, dirnames, filenames in os.walk(root, onerror=lambda e: print(f"[WARN] {e}", file=sys.stderr)):
        for name in filenames:
            fp = Path(dirpath) / name
            if fp.is_file():
                files.append(fp)
            else:
                print(f"[WARN] Skipping non‑file '{fp}'", file=sys.stderr)
    return files

def find_duplicates(file_paths: list[Path]) -> dict[str, list[Path]]:
    """Group files by identical hash. Returns {hash: [paths...] } for groups >1.
    """
    hash_map = defaultdict(list)
    for fp in file_paths:
        h = compute_hash(fp)
        if h:
            hash_map[h].append(fp)
    # Keep only hashes with more than one file (actual duplicates)
    return {h: pts for h, pts in hash_map.items() if len(pts) > 1}

def main():
    if len(sys.argv) != 2:
        print("Usage: python dupfilter.py <directory>", file=sys.stderr)
        sys.exit(1)

    root = Path(sys.argv[1])
    if not root.is_dir():
        print(f"[ERROR] '{root}' is not a directory or cannot be accessed.", file=sys.stderr)
        sys.exit(2)

    print(f"[INFO] Scanning directory: {root}")
    files = gather_files(root)
    print(f"[INFO] Found {len(files)} regular files.")

    duplicates = find_duplicates(files)
    if not duplicates:
        print("[INFO] No duplicate files detected.")
        return

    total_dupes = sum(len(g) for g in duplicates.values())
    print(f"[INFO] Detected {len(duplicates)} duplicate groups ({total_dupes} files).")
    for idx, (h, paths) in enumerate(duplicates.items(), start=1):
        print(f"\nGroup {idx} (hash={h[:8]}…):")
        for p in paths:
            print(f"  - {p}")

if __name__ == "__main__":
    main()
