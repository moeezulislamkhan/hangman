#!/usr/bin/env python3
"""Organize a cluttered folder (e.g. Downloads) into category subfolders.

Usage:
    python organizer.py                 # organizes ~/Downloads
    python organizer.py /path/to/dir    # organizes a specific folder
    python organizer.py --dry-run       # preview only, nothing is moved
    python organizer.py --other         # also move unknown types into /Others
"""

import argparse
import os
import shutil
import sys
from collections import Counter
from pathlib import Path

EXTENSION_MAP = {
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".xls",
                  ".xlsx", ".csv", ".ppt", ".pptx", ".md", ".epub"},
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp",
               ".tiff", ".ico", ".heic"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm", ".m4v"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz", ".tgz"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".java", ".c", ".cpp", ".h",
             ".cs", ".go", ".rs", ".php", ".rb", ".sh", ".json", ".xml",
             ".yaml", ".yml", ".sql", ".ipynb"},
}

# Flat lookup: extension -> category
LOOKUP = {ext: cat for cat, exts in EXTENSION_MAP.items() for ext in exts}

# Files still being downloaded; never touch these.
TEMP_SUFFIXES = {".crdownload", ".part", ".tmp", ".download", ".partial"}


def unique_path(dest: Path) -> Path:
    """Return a non-colliding path: 'file.pdf' -> 'file (1).pdf', 'file (2).pdf'..."""
    if not dest.exists():
        return dest
    n = 1
    while True:
        candidate = dest.with_name(f"{dest.stem} ({n}){dest.suffix}")
        if not candidate.exists():
            return candidate
        n += 1


def organize(folder: Path, dry_run: bool = False, use_other: bool = False):
    moved = Counter()
    skipped = []   # (name, reason)
    errors = []    # (name, error message)
    script_path = Path(__file__).resolve()

    try:
        entries = list(os.scandir(folder))
    except PermissionError:
        sys.exit(f"Permission denied: cannot read {folder}")
    except FileNotFoundError:
        sys.exit(f"Folder not found: {folder}")

    for entry in entries:
        path = Path(entry.path)

        # Only regular files; skip folders, symlinks, hidden files, this script.
        if not entry.is_file(follow_symlinks=False):
            continue
        if entry.name.startswith("."):
            skipped.append((entry.name, "hidden file"))
            continue
        if path.resolve() == script_path:
            continue

        ext = path.suffix.lower()
        if ext in TEMP_SUFFIXES:
            skipped.append((entry.name, "download in progress"))
            continue

        category = LOOKUP.get(ext)
        if category is None:
            if use_other:
                category = "Others"
            else:
                skipped.append((entry.name, "unknown type"))
                continue

        target_dir = folder / category
        dest = unique_path(target_dir / entry.name)

        if dry_run:
            print(f"[dry-run] {entry.name} -> {category}/{dest.name}")
            moved[category] += 1
            continue

        try:
            target_dir.mkdir(exist_ok=True)      # create category folder on demand
            shutil.move(str(path), str(dest))
            moved[category] += 1
            print(f"Moved: {entry.name} -> {category}/{dest.name}")
        except FileExistsError:
            errors.append((entry.name, "destination already exists"))
        except PermissionError:
            errors.append((entry.name, "permission denied (file in use or read-only)"))
        except OSError as exc:
            errors.append((entry.name, f"OS error: {exc.strerror or exc}"))

    return moved, skipped, errors


def print_summary(folder, moved, skipped, errors, dry_run):
    line = "=" * 46
    print(f"\n{line}")
    print(f" SUMMARY{' (DRY RUN)' if dry_run else ''}: {folder}")
    print(line)
    for category in sorted(moved):
        print(f" {category:<12} {moved[category]:>5}")
    print("-" * 46)
    print(f" {'Total moved':<12} {sum(moved.values()):>5}")
    print(f" {'Skipped':<12} {len(skipped):>5}")
    print(f" {'Errors':<12} {len(errors):>5}")
    if errors:
        print("\nErrors:")
        for name, msg in errors:
            print(f"  - {name}: {msg}")
    print(line)


def main():
    parser = argparse.ArgumentParser(description="Organize files by type.")
    parser.add_argument("folder", nargs="?", default=str(Path.home() / "Downloads"),
                        help="folder to organize (default: ~/Downloads)")
    parser.add_argument("--dry-run", action="store_true",
                        help="show what would happen without moving anything")
    parser.add_argument("--other", action="store_true",
                        help="move unrecognized file types into an 'Others' folder")
    args = parser.parse_args()

    folder = Path(args.folder).expanduser().resolve()
    if not folder.is_dir():
        sys.exit(f"Not a directory: {folder}")

    moved, skipped, errors = organize(folder, args.dry_run, args.other)
    print_summary(folder, moved, skipped, errors, args.dry_run)


if __name__ == "__main__":
    main()
