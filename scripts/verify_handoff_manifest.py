"""Read-only verification of a transferred evidence bundle (Python 3.10+).

Usage: python scripts/verify_handoff_manifest.py BUNDLE_DIRECTORY
Expected CSV: SHA256SUMS.csv, columns relative_path,bytes,sha256.
No hardware access, uploads, or changes to the bundle. Hash identity is not
measurement validation or authorization to publish the evidence.
"""
import argparse
import csv
import hashlib
import re
from pathlib import Path, PurePosixPath


def verify(root):
    root = Path(root).resolve(strict=True)
    manifest = root / "SHA256SUMS.csv"
    if manifest.is_symlink():
        raise ValueError("Manifest must not be a symlink")
    seen = set()
    count = 0
    with manifest.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["relative_path", "bytes", "sha256"]:
            raise ValueError("Unexpected manifest schema")
        for row in reader:
            name = row["relative_path"]
            p = PurePosixPath(name)
            if (not name or p.is_absolute() or ".." in p.parts or
                    "\\" in name or ":" in name or p.as_posix() != name or
                    name == "SHA256SUMS.csv" or name == "."):
                raise ValueError(f"Invalid relative path: {name!r}")
            key = name.casefold()
            if key in seen:
                raise ValueError(f"Duplicate path: {name}")
            seen.add(key)
            candidate = root
            for part in p.parts:
                candidate = candidate / part
                if candidate.is_symlink():
                    raise ValueError(f"Symlink not allowed: {name}")
            if not candidate.resolve(strict=True).is_relative_to(root) or not candidate.is_file():
                raise ValueError(f"Not a regular in-bundle file: {name}")
            if not re.fullmatch(r"[0-9]+", row["bytes"]) or not re.fullmatch(r"[0-9a-fA-F]{64}", row["sha256"]):
                raise ValueError(f"Invalid manifest values: {name}")
            digest = hashlib.sha256()
            size = 0
            with candidate.open("rb") as data:
                for chunk in iter(lambda: data.read(1024 * 1024), b""):
                    size += len(chunk)
                    digest.update(chunk)
            if size != int(row["bytes"]) or digest.hexdigest() != row["sha256"].lower():
                raise ValueError(f"Size or SHA-256 mismatch: {name}")
            count += 1
    if not count:
        raise ValueError("Empty manifest")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle_directory", type=Path)
    args = parser.parse_args()
    try:
        count = verify(args.bundle_directory)
    except (OSError, ValueError, TypeError, KeyError, csv.Error) as error:
        parser.exit(1, f"HANDOFF_VERIFY_FAIL: {error}\n")
    print(f"HANDOFF_LISTED_FILES_HASH_MATCH={count}")
    print("Manifest identity only; unlisted files and measurement validity are not verified.")


if __name__ == "__main__":
    main()
