"""Enforce the maximum size for a Census collection artifact directory."""

import sys
from pathlib import Path

from refresh_public_sources import MAX_ARTIFACT_BYTES


def directory_bytes(path):
    root = Path(path)
    if not root.is_dir():
        raise FileNotFoundError("Candidate output directory does not exist: {}".format(root))
    return sum(item.stat().st_size for item in root.rglob("*") if item.is_file())


def check_directory(path):
    size = directory_bytes(path)
    if size > MAX_ARTIFACT_BYTES:
        raise ValueError(
            "Candidate artifact is {} bytes; the per-run limit is {} bytes".format(
                size, MAX_ARTIFACT_BYTES
            )
        )
    return size


def main():
    if len(sys.argv) != 2:
        print("Usage: check_public_data_storage.py <candidate-directory>", file=sys.stderr)
        return 2
    try:
        size = check_directory(sys.argv[1])
    except (OSError, ValueError) as error:
        print("::error::{}".format(error), file=sys.stderr)
        return 1
    print("Candidate artifact size: {} bytes (limit: {} bytes)".format(size, MAX_ARTIFACT_BYTES))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
