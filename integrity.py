import argparse
import hashlib
import json
import os
import sys

EXCLUDE_DIRS = {".git", "__pycache__", ".venv"}


def hash_file(path, chunk_size=65536):
    sha256 = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(chunk_size):
            sha256.update(chunk)
    return sha256.hexdigest()


def scan(folder, skip_path=None):
    """Return {relative_path: sha256} for every readable file in folder."""
    hashes = {}
    skip_path = os.path.abspath(skip_path) if skip_path else None
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for name in files:
            path = os.path.join(root, name)
            if skip_path and os.path.abspath(path) == skip_path:
                continue  # don't hash the baseline file itself
            try:
                rel = os.path.relpath(path, folder)
                hashes[rel] = hash_file(path)
            except (PermissionError, OSError):
                print(f"Skipped (cannot read): {path}")
    return hashes


def compare(old, new):
    added = sorted(set(new) - set(old))
    deleted = sorted(set(old) - set(new))
    modified = sorted(p for p in set(old) & set(new) if old[p] != new[p])
    return added, modified, deleted


def cmd_init(folder, baseline):
    hashes = scan(folder, skip_path=baseline)
    with open(baseline, "w", encoding="utf-8") as f:
        json.dump(hashes, f, indent=2)
    print(f"Baseline saved: {len(hashes)} files -> {baseline}")
    return 0


def cmd_check(folder, baseline):
    try:
        with open(baseline, encoding="utf-8") as f:
            old = json.load(f)
    except FileNotFoundError:
        print(f"No baseline found at {baseline}. Run 'init' first.")
        return 2
    new = scan(folder, skip_path=baseline)
    added, modified, deleted = compare(old, new)
    for label, items in (("ADDED", added), ("MODIFIED", modified), ("DELETED", deleted)):
        for item in items:
            print(f"{label}: {item}")
    if not (added or modified or deleted):
        print("No changes detected.")
        return 0
    return 1  # non-zero exit when something changed


def main():
    parser = argparse.ArgumentParser(description="Simple file integrity checker (SHA-256).")
    parser.add_argument("command", choices=["init", "check"])
    parser.add_argument("folder")
    parser.add_argument("--baseline", default="baseline.json",
                        help="where to store/read the baseline (default: baseline.json)")
    args = parser.parse_args()
    if not os.path.isdir(args.folder):
        print(f"Not a folder: {args.folder}")
        sys.exit(2)
    handler = cmd_init if args.command == "init" else cmd_check
    sys.exit(handler(args.folder, args.baseline))


if __name__ == "__main__":
    main()