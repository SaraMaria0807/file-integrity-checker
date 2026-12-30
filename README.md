# file-integrity-checker

# File Integrity Checker

A command-line tool in Python that detects when files in a folder have been added, changed, or deleted. It works like a simple version of file integrity monitoring tools used in security, and it was built as a cybersecurity learning project.

## How it works

1. **`init`** scans a folder, computes a SHA-256 hash of every file, and saves the results to a baseline file (`baseline.json`).
2. **`check`** scans the folder again and compares it to the baseline. It reports every file that was:
   - **ADDED** (not in the baseline)
   - **MODIFIED** (the hash changed)
   - **DELETED** (in the baseline but no longer present)

If a single byte of a file changes, its hash changes, so even small edits are detected.

## Usage

```
python integrity.py init <folder>
python integrity.py check <folder>
```

Optional: choose where the baseline is stored.

```
python integrity.py init <folder> --baseline my_baseline.json
python integrity.py check <folder> --baseline my_baseline.json
```

### Example

```
$ python integrity.py init test_folder
Baseline saved: 4 files -> baseline.json

$ python integrity.py check test_folder
No changes detected.

# after editing notes.txt, deleting script.py, and adding docs/extra.txt:
$ python integrity.py check test_folder
ADDED: docs/extra.txt
MODIFIED: notes.txt
DELETED: script.py
```

### Exit codes

| Code | Meaning |
|------|---------|
| 0 | No changes detected, or baseline saved |
| 1 | Changes detected |
| 2 | Error (no baseline found, or folder does not exist) |

A non-zero exit code on changes means the tool can be used in scripts.

## Setup

Requires Python 3.8 or newer. There are no dependencies, because it uses only the standard library.

```
git clone https://github.com/SaraMaria0807/file-integrity-checker.git
cd file-integrity-checker
python3 integrity.py init some_folder
```

Only scan folders you own or have permission to monitor. Do not use it on folders with sensitive data you wouldn't want to hash.

## Running the tests

```
python3 -m pip install pytest
python3 -m pytest -v
```

The tests create temporary folders, so they don't touch your files.

## Design choices

- **SHA-256:** MD5 and SHA-1 have known collision weaknesses, so they aren't reliable for detecting tampering.
- **Chunked reading:** files are hashed in 64 KB chunks, so large files don't use much memory.
- **Relative paths:** the baseline stores paths relative to the scanned folder, so it still works if the folder is moved.
- **Skipped items:** `.git`, `__pycache__`, `.venv`, and the baseline file itself are ignored so they don't create noise.
- **Unreadable files:** files that can't be read (for example, due to permissions) are skipped with a message and don't crash the scan.

## Limitations

- **The baseline can be tampered with.** If an attacker can edit `baseline.json`, they can hide their changes. Real tools protect the baseline by making it read-only, storing it offline, or keeping it on a separate system.
- **It detects changes, not causes.** The tool can't tell whether a change was legitimate or malicious.
- **It only checks on demand.** It doesn't watch files in real time.
- **It compares contents only.** File permissions, ownership, and timestamps aren't tracked.
- **It is a learning project** and should not be relied on for real security monitoring.

## What I learned

- How cryptographic hashing works, and why SHA-256 is preferred over MD5 and SHA-1
- Reading and traversing files safely in Python
- Building a command-line tool with `argparse`
- Writing unit tests with pytest and temporary directories
- Why protecting the baseline matters in integrity monitoring

## Future improvements

- Track file size, permissions, and modification times
- Add an `--exclude` option for custom ignore patterns
- Sign or hash the baseline file to detect tampering with it
- Add timestamped logs and a watch mode for continuous monitoring

## License

MIT License