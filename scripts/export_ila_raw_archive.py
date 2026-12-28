#!/usr/bin/env python3
"""Offline, byte-preserving ILA CSV archive builder. No network or board access."""
import argparse
import csv
import hashlib
import io
import re
import sys
import zipfile
from pathlib import Path

def pair(value):
    key, sep, val = value.partition("=")
    if not sep or not re.fullmatch(r"[A-Za-z0-9_-]+", key) or not val:
        raise argparse.ArgumentTypeError("expected LABEL=VALUE")
    return key, val

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--group", action="append", type=pair, required=True,
                   help="LABEL=folder; recursively collect pilot_ila*.csv")
    p.add_argument("--expect", action="append", type=pair, default=[],
                   help="LABEL=exact expected count")
    p.add_argument("--minimum", action="append", type=pair, default=[],
                   help="LABEL=minimum expected count")
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    groups = dict(a.group)
    if len(groups) != len(a.group):
        p.error("duplicate group")
    expected = {k: int(v) for k, v in a.expect}
    minimum = {k: int(v) for k, v in a.minimum}
    if (set(expected) | set(minimum)) - set(groups):
        p.error("unknown group in count constraint")
    entries = []
    for label, root in groups.items():
        root = Path(root).resolve()
        if not root.is_dir():
            raise SystemExit(f"Missing directory: {root}")
        files = sorted(f for f in root.rglob("*.csv") if f.is_file()
                       and re.fullmatch(r"pilot_ila\d+_\d+\.csv", f.name, re.I))
        n = len(files)
        print(f"{label}: {n} raw CSV(s)")
        if not n or (label in expected and n != expected[label]) or (
                label in minimum and n < minimum[label]):
            raise SystemExit(f"Count check failed: {label}; no archive created")
        for f in files:
            if not f.resolve().is_relative_to(root):
                raise SystemExit(f"Path outside source: {f}")
            entries.append((label, f, f"{label}/{f.relative_to(root).as_posix()}"))
    a.output.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    # Open exclusively: never overwrite an earlier handoff.
    with a.output.open("xb") as dest:
        try:
            with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as z:
                for label, f, name in entries:
                    raw = f.read_bytes()
                    z.writestr(name, raw)
                    rows.append((label, name, len(raw), hashlib.sha256(raw).hexdigest(),
                                 "empty_retained" if not raw else "unmodified"))
                buf = io.StringIO()
                writer = csv.writer(buf)
                writer.writerow(["group", "archive_path", "bytes", "sha256", "status"])
                writer.writerows(rows)
                z.writestr("MANIFEST.csv", buf.getvalue())
            dest.flush()
        except BaseException:
            print("Incomplete archive; delete it before retrying.", file=sys.stderr)
            raise
    with zipfile.ZipFile(a.output) as z:
        if z.testzip() is not None:
            raise SystemExit("ZIP CRC validation failed")
        for _, name, size, sha, _ in rows:
            data = z.read(name)
            if len(data) != size or hashlib.sha256(data).hexdigest() != sha:
                raise SystemExit(f"Archive member verification failed: {name}")
    print(f"VERIFIED {len(rows)} files; {sum(r[4] == 'empty_retained' for r in rows)} empty retained")
    print(f"ARCHIVE={a.output.resolve()}")
    print(f"SHA256={hashlib.sha256(a.output.read_bytes()).hexdigest()}")

if __name__ == "__main__":
    main()
