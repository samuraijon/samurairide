#!/usr/bin/env python3
"""Shared manifest schema and checksum helpers for the raw-data mirror.

Both scripts/build_raw_mirror.py and scripts/mirror_raw.py use this module so
the manifest contract has one owner.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

SCHEMA = "raw-mirror-manifest-v1"
MANIFEST_REL = "data/derived/raw-mirror-manifest.json"
ARCHIVE_DIR_REL = "backups/mirror"


def die(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(4 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def full_sha256(value: object) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def load_manifest(path: Path) -> dict:
    if not path.is_file():
        die(f"manifest is missing: {path} (run scripts/build_raw_mirror.py)")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        die(f"manifest is not valid JSON: {exc}")
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        die(f"manifest schema is {data.get('schema') if isinstance(data, dict) else None!r}; expected {SCHEMA!r}")
    if not isinstance(data.get("source_file_count"), int) or data["source_file_count"] <= 0:
        die("manifest has an invalid source_file_count")
    if not isinstance(data.get("source_bytes"), int) or data["source_bytes"] <= 0:
        die("manifest has an invalid source_bytes")
    if not full_sha256(data.get("tree_sha256")):
        die("manifest has an invalid top-level tree_sha256")
    if not isinstance(data.get("scope"), str) or not re_scope(data["scope"]):
        die("manifest scope must state held raw data only and exclude LIM-016")
    archives = data.get("archives")
    if not isinstance(archives, list) or not 1 <= len(archives) <= 6:
        die("manifest must list 1 to 6 compressed archives")
    names = set()
    for entry in archives:
        if not isinstance(entry, dict):
            die("manifest archive entry is not an object")
        name = entry.get("name")
        if not isinstance(name, str) or "/" in name or "\\" in name or not name.endswith(".tar.zst") or name in names:
            die(f"manifest archive name is invalid: {name!r}")
        names.add(name)
        if not isinstance(entry.get("roots"), list) or not entry["roots"]:
            die(f"manifest archive {name} has no content roots")
        for key in ("file_count", "uncompressed_bytes", "size_bytes"):
            if not isinstance(entry.get(key), int) or entry[key] <= 0:
                die(f"manifest archive {name} has an invalid {key}")
        if not full_sha256(entry.get("sha256")):
            die(f"manifest archive {name} has an invalid sha256")
        if not full_sha256(entry.get("tree_sha256")):
            die(f"manifest archive {name} has an invalid tree_sha256")
    if data.get("archive_count") != len(archives):
        die("manifest archive_count does not match archives")
    if data.get("archive_bytes") != sum(entry["size_bytes"] for entry in archives):
        die("manifest archive_bytes does not match archive sizes")
    if data["source_file_count"] != sum(entry["file_count"] for entry in archives):
        die("manifest source_file_count does not match archive file counts")
    if data["source_bytes"] != sum(entry["uncompressed_bytes"] for entry in archives):
        die("manifest source_bytes does not match archive uncompressed bytes")
    return data


def re_scope(scope: str) -> bool:
    return "raw data" in scope.lower() and "LIM-016" in scope and "held" in scope.lower()
