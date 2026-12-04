# file-organizer

A tiny zero-dependency Python CLI that sorts the files in a folder into subfolders by file type — Images, Documents, Videos, Audio, Archives, Code, Spreadsheets, and Others.

## Usage

```bash
# Preview what would happen (no files are moved)
python file_organizer.py ~/Downloads --dry-run

# Organize a folder
python file_organizer.py ~/Downloads

# Undo the last run (moves everything back)
python file_organizer.py ~/Downloads --undo

# Also organize dotfiles
python file_organizer.py ~/Downloads --include-hidden
```

## How it works

- Only files directly inside the target folder are moved (non-recursive).
- Files are grouped by extension; unknown extensions go to `Others`.
- Name collisions are handled by appending `(1)`, `(2)`, … before the extension.
- Every run writes `.file-organizer-undo.json` into the folder, recording each move so `--undo` can restore the original layout. Empty category folders are removed on undo.

## Requirements

Python 3.8 or newer. No third-party packages.
