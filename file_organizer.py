#!/usr/bin/env python3
"""file-organizer: sort the files in a folder into subfolders by type.

Usage:
    python file_organizer.py <directory> [--dry-run] [--include-hidden]
    python file_organizer.py <directory> --undo

Moves every regular file in <directory> (non-recursive) into a category
folder named after its type, e.g. Images, Documents, Videos, Audio,
Archives, Code, Spreadsheets, Others. A move log is written next to the
organized folder so `--undo` can put everything back.

Zero dependencies, Python 3.8+.
"""

import argparse
import json
import os
import shutil
import sys
from datetime import datetime

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg", ".ico", ".heic", ".tiff"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".rtf", ".odt", ".epub", ".ppt", ".pptx"},
    "Spreadsheets": {".xls", ".xlsx", ".csv", ".ods", ".tsv"},
    "Videos": {".mp4", ".mkv", ".mov", ".avi", ".webm", ".flv", ".wmv"},
    "Audio": {".mp3", ".wav", ".flac", ".ogg", ".m4a", ".aac"},
    "Archives": {".zip", ".tar", ".gz", ".rar", ".7z", ".xz", ".bz2"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".json", ".java", ".c", ".cpp", ".go", ".rs", ".sh", ".yaml", ".yml", ".sql"},
}

UNDO_FILENAME = ".file-organizer-undo.json"


def category_for(filename):
    ext = os.path.splitext(filename)[1].lower()
    for name, exts in CATEGORIES.items():
        if ext in exts:
            return name
    return "Others"


def unique_path(path):
    """If path exists, append (1), (2), ... before the extension."""
    if not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    n = 1
    while True:
        candidate = f"{base} ({n}){ext}"
        if not os.path.exists(candidate):
            return candidate
        n += 1


def collect(directory, include_hidden):
    entries = []
    for name in sorted(os.listdir(directory)):
        full = os.path.join(directory, name)
        if not os.path.isfile(full):
            continue
        if name in (UNDO_FILENAME, os.path.basename(__file__)):
            continue
        if name.startswith(".") and not include_hidden:
            continue
        entries.append(name)
    return entries


def plan_moves(directory, include_hidden):
    moves = []
    for name in collect(directory, include_hidden):
        dest_dir = os.path.join(directory, category_for(name))
        dest = unique_path(os.path.join(dest_dir, name))
        moves.append((os.path.join(directory, name), dest))
    return moves


def organize(directory, dry_run, include_hidden):
    moves = plan_moves(directory, include_hidden)
    if not moves:
        print("Nothing to organize.")
        return 0
    log = []
    for src, dest in moves:
        label = f"{os.path.basename(src)} -> {os.path.relpath(dest, directory)}"
        if dry_run:
            print(f"[dry-run] {label}")
            continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.move(src, dest)
        print(f"Moved {label}")
        log.append({"src": src, "dest": dest})
    if not dry_run:
        log_path = os.path.join(directory, UNDO_FILENAME)
        with open(log_path, "w", encoding="utf-8") as f:
            json.dump({"created": datetime.now().isoformat(), "moves": log}, f, indent=2)
        print(f"\nDone: {len(log)} file(s) organized. Undo log saved to {UNDO_FILENAME}.")
    else:
        print(f"\nDry run: {len(moves)} file(s) would be moved.")
    return 0


def undo(directory):
    log_path = os.path.join(directory, UNDO_FILENAME)
    if not os.path.exists(log_path):
        print(f"No undo log found in {directory}. Nothing to undo.")
        return 1
    with open(log_path, encoding="utf-8") as f:
        data = json.load(f)
    restored = 0
    for move in data.get("moves", []):
        src, dest = move["dest"], move["src"]
        if not os.path.exists(src):
            print(f"Skipped (missing): {src}")
            continue
        target = unique_path(dest)
        shutil.move(src, target)
        print(f"Restored {os.path.basename(src)}")
        restored += 1
    # Remove category folders left empty by the restore.
    for name in os.listdir(directory):
        full = os.path.join(directory, name)
        if os.path.isdir(full) and not os.listdir(full):
            os.rmdir(full)
    os.remove(log_path)
    print(f"\nDone: {restored} file(s) restored.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Sort files in a folder into subfolders by file type."
    )
    parser.add_argument("directory", help="folder to organize")
    parser.add_argument("--dry-run", action="store_true",
                        help="show what would move, without moving anything")
    parser.add_argument("--include-hidden", action="store_true",
                        help="also organize dotfiles")
    parser.add_argument("--undo", action="store_true",
                        help="restore files using the last undo log")
    args = parser.parse_args(argv)

    directory = os.path.abspath(args.directory)
    if not os.path.isdir(directory):
        print(f"Error: not a directory: {directory}", file=sys.stderr)
        return 2

    if args.undo:
        return undo(directory)
    return organize(directory, args.dry_run, args.include_hidden)


if __name__ == "__main__":
    sys.exit(main())
