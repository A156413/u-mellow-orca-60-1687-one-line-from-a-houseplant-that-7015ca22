#!/usr/bin/env python3
"""One line from a houseplant that has quietly given up.

Writes the entry line to /output/entry.txt as UTF-8, one line only.
"""

import argparse
import os
import stat
import sys

# The plant is done asking. The dust, at least, is consistent.
LINE = (
    "It's fine, forget the watering can — I've made friends with the dust "
    "on my leaves, and honestly it shows up more often than you do."
)

OUTPUT_PATH = "/output/entry.txt"
MIN_CHARS = 1
MAX_CHARS = 160


def validate(line: str) -> str:
    """Return the line unchanged, or raise ValueError if it breaks a rule."""
    if not line:
        raise ValueError("entry line is empty")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be exactly one line")
    if line != line.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise ValueError(
            f"entry is {len(line)} characters; must be {MIN_CHARS}-{MAX_CHARS}"
        )
    line.encode("utf-8")  # raises if it cannot be written as UTF-8
    return line


def write_entry(path: str) -> None:
    line = validate(LINE)
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    # Collectors read outputs as another user, so the file itself must be
    # world-readable. The output directory is left exactly as found.
    os.chmod(path, 0o644)


def check_entry(path: str) -> str:
    """Read an entry file back and verify every rule, including its mode."""
    with open(path, encoding="utf-8") as fh:
        raw = fh.read()
    lines = raw.splitlines()
    if len(lines) != 1:
        raise ValueError(f"expected one line in {path}, found {len(lines)}")
    line = validate(lines[0])
    mode = stat.S_IMODE(os.stat(path).st_mode)
    if mode != 0o644:
        raise ValueError(f"{path} has mode {mode:04o}, expected 0644")
    return line


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        default=OUTPUT_PATH,
        help=f"where to write the entry (default: {OUTPUT_PATH})",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="write, then read the file back and verify it before exiting",
    )
    args = parser.parse_args(argv)

    try:
        write_entry(args.out)
        if args.check:
            line = check_entry(args.out)
            print(f"ok: {len(line)} characters -> {args.out}")
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
