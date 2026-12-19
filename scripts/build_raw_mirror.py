#!/usr/bin/env python3
"""Build compressed archives and a checksum manifest for the held raw data.

The archives are local files under backups/mirror/ (gitignored). The manifest
is committed at data/derived/raw-mirror-manifest.json and records each archive
name, roots, size, SHA-256, file count, uncompressed bytes and content tree
hash. The manifest also records a single tree hash over every held raw file.

Archive paths are relative to data/raw, so extracting all archives into one
empty directory reproduces the original raw file set. The script extracts each
archive in a temporary directory and compares every extracted path, size and
SHA-256 against the source tree before it writes the manifest.

Usage:
  python3 scripts/build_raw_mirror.py                 build, verify and write manifest
  python3 scripts/build_raw_mirror.py --verify-only   verify archives + manifest against data/raw
  python3 scripts/build_raw_mirror.py --no-verify     build + manifest without extraction check

Requirements: Python 3, GNU tar and zstd.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tempfile
from datetime import date
from pathlib import Path

from raw_mirror_common import SCHEMA, die, load_manifest, sha256_file

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
ARCHIVE_DIR = ROOT / "backups" / "mirror"
MANIFEST = ROOT / "data" / "derived" / "raw-mirror-manifest.json"

TAR_MTIME = "2026-12-18 00:00:00Z"
ZSTD_LEVEL = "3"
TREE_RULE = "sha256 of sorted UTF-8 lines '<file_sha256>  <size_bytes>  <relative_path>\\n'"
SCOPE = "Held raw data only; excludes the accepted unheld GoldenCheetah timeseries table (LIM-016)."

# Four archives keep each output below 3 GB uncompressed and fit the 10 GB
# Backblaze B2 free tier. The last group takes every remaining top-level entry.
GROUPS = [
    {
        "name": "raw-goldencheetah-activities.tar.zst",
        "roots": [
            "goldencheetah/README.md",
            "goldencheetah/athletes.parquet",
            "goldencheetah/activities",
        ],
    },
    {
        "name": "raw-goldencheetah-raw-json.tar.zst",
        "roots": [
            "goldencheetah/raw_json",
            "goldencheetah/timeseries_exceptions",
        ],
    },
    {"name": "raw-bikebook.tar.zst", "roots": ["bikebook"]},
    {"name": "raw-other.tar.zst", "roots": None},
]


def tree_hash(entries: dict[str, tuple[int, str]]) -> str:
    digest = hashlib.sha256()
    for rel in sorted(entries):
        size, file_digest = entries[rel]
        digest.update(f"{file_digest}  {size}  {rel}\n".encode("utf-8"))
    return digest.hexdigest()


def scan_tree(root: Path, label: str) -> dict[str, tuple[int, str]]:
    """Return {relative POSIX path: (size, sha256)} for regular files."""
    entries: dict[str, tuple[int, str]] = {}
    for path in sorted(root.rglob("*"), key=lambda p: p.relative_to(root).as_posix()):
        rel = path.relative_to(root).as_posix()
        if path.is_symlink():
            die(f"{label} contains a symlink, which the mirror manifest does not support: {rel}")
        if path.is_dir():
            continue
        if not path.is_file():
            die(f"{label} contains a non-regular entry: {rel}")
        entries[rel] = (path.stat().st_size, sha256_file(path))
    return entries


def root_matches(rel: str, root: str) -> bool:
    return rel == root or rel.startswith(root + "/")


def resolve_groups(source: dict[str, tuple[int, str]]) -> list[tuple[dict, dict[str, tuple[int, str]]]]:
    if not RAW_DIR.is_dir():
        die(f"raw data directory is missing: {RAW_DIR}")
    top_level = sorted(p.name for p in RAW_DIR.iterdir())
    if "goldencheetah" not in top_level or "bikebook" not in top_level:
        die("data/raw must contain goldencheetah/ and bikebook/")
    other_roots = [name for name in top_level if name not in {"goldencheetah", "bikebook"}]
    groups: list[tuple[dict, dict[str, tuple[int, str]]]] = []
    seen: set[str] = set()
    for group in GROUPS:
        roots = group["roots"] if group["roots"] is not None else other_roots
        roots = sorted(roots)
        for root in roots:
            if not (RAW_DIR / root).exists():
                die(f"archive group {group['name']} names a missing root: {root}")
        members: dict[str, tuple[int, str]] = {}
        for root in roots:
            for rel, value in source.items():
                if root_matches(rel, root):
                    if rel in seen:
                        die(f"raw path is assigned to two archives: {rel}")
                    seen.add(rel)
                    members[rel] = value
        if not members:
            die(f"archive group {group['name']} has no files")
        groups.append(({"name": group["name"], "roots": roots}, members))
    missing = sorted(set(source) - seen)
    if missing:
        sample = ", ".join(missing[:5])
        die(f"{len(missing)} raw file(s) are not assigned to an archive (for example {sample})")
    return groups


def run_pipeline(producer: list[str], consumer: list[str], what: str) -> None:
    """Run producer | consumer and check both exit codes."""
    upstream = subprocess.Popen(producer, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert upstream.stdout is not None and upstream.stderr is not None
    downstream = subprocess.Popen(consumer, stdin=upstream.stdout, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    upstream.stdout.close()
    assert downstream.stdout is not None and downstream.stderr is not None
    down_out, down_err = downstream.communicate()
    up_err = upstream.stderr.read()
    up_rc = upstream.wait()
    if up_rc != 0:
        die(f"{what}: producer failed ({up_rc}): {up_err.decode(errors='replace').strip()}")
    if downstream.returncode != 0:
        detail = down_err.decode(errors="replace").strip() or down_out.decode(errors="replace").strip()
        die(f"{what}: consumer failed ({downstream.returncode}): {detail}")


def build_archive(name: str, roots: list[str], destination: Path) -> None:
    tar_cmd = [
        "tar",
        "--sort=name",
        "--format=gnu",
        f"--mtime={TAR_MTIME}",
        "--owner=0",
        "--group=0",
        "--numeric-owner",
        "-cf",
        "-",
        "-C",
        str(RAW_DIR),
        "--",
        *roots,
    ]
    zstd_cmd = ["zstd", "-q", f"-{ZSTD_LEVEL}", "-T0", "-f", "-o", str(destination)]
    run_pipeline(tar_cmd, zstd_cmd, f"build {name}")


def extract_archive(archive: Path, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    zstd_cmd = ["zstd", "-dc", "-q", str(archive)]
    tar_cmd = ["tar", "-xf", "-", "-C", str(destination)]
    run_pipeline(zstd_cmd, tar_cmd, f"extract {archive.name}")


def archive_entry(archive: Path, name: str, roots: list[str], members: dict[str, tuple[int, str]]) -> dict:
    return {
        "name": name,
        "roots": roots,
        "file_count": len(members),
        "uncompressed_bytes": sum(size for size, _ in members.values()),
        "tree_sha256": tree_hash(members),
        "size_bytes": archive.stat().st_size,
        "sha256": sha256_file(archive),
    }


def verify_archive(archive: Path, entry: dict, expected: dict[str, tuple[int, str]]) -> None:
    if not archive.is_file():
        die(f"archive is missing: {archive}")
    size = archive.stat().st_size
    if size != entry["size_bytes"]:
        die(f"{entry['name']} size {size} does not match manifest {entry['size_bytes']}")
    digest = sha256_file(archive)
    if digest != entry["sha256"]:
        die(f"{entry['name']} sha256 {digest} does not match manifest {entry['sha256']}")
    with tempfile.TemporaryDirectory(prefix="raw-mirror-verify-") as tmp:
        tmp_path = Path(tmp)
        extract_archive(archive, tmp_path)
        extracted = scan_tree(tmp_path, f"extracted {entry['name']}")
        if extracted != expected:
            missing = sorted(set(expected) - set(extracted))
            extra = sorted(set(extracted) - set(expected))
            changed = sorted(k for k in set(expected) & set(extracted) if expected[k] != extracted[k])
            detail = []
            if missing:
                detail.append(f"missing={missing[:3]}")
            if extra:
                detail.append(f"extra={extra[:3]}")
            if changed:
                detail.append(f"changed={changed[:3]}")
            die(f"{entry['name']} extracted file set differs from source: {'; '.join(detail)}")
        if len(extracted) != entry["file_count"]:
            die(f"{entry['name']} extracted {len(extracted)} files; manifest says {entry['file_count']}")
        total = sum(size for size, _ in extracted.values())
        if total != entry["uncompressed_bytes"]:
            die(f"{entry['name']} extracted bytes {total}; manifest says {entry['uncompressed_bytes']}")
        digest = tree_hash(extracted)
        if digest != entry["tree_sha256"]:
            die(f"{entry['name']} extracted tree hash {digest} does not match manifest {entry['tree_sha256']}")
    print(
        f"ok   {entry['name']}: {entry['file_count']:,} files, "
        f"{entry['uncompressed_bytes']:,} bytes, archive {entry['size_bytes']:,} bytes, sha256 {entry['sha256']}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Build and verify the held raw-data mirror archives.")
    parser.add_argument("--verify-only", action="store_true", help="verify existing archives and manifest against data/raw")
    parser.add_argument("--no-verify", action="store_true", help="build archives and manifest without extraction verification")
    parser.add_argument("--manifest", default=str(MANIFEST), help="manifest path (default: data/derived/raw-mirror-manifest.json)")
    parser.add_argument("--archive-dir", default=str(ARCHIVE_DIR), help="archive output directory (default: backups/mirror)")
    args = parser.parse_args()
    if args.verify_only and args.no_verify:
        die("--verify-only and --no-verify cannot be combined")

    manifest_path = Path(args.manifest).resolve()
    archive_dir = Path(args.archive_dir).resolve()
    if not RAW_DIR.is_dir():
        die(f"raw data directory is missing: {RAW_DIR}")
    print(f"hashing source tree {RAW_DIR} ...", flush=True)
    source = scan_tree(RAW_DIR, "data/raw")
    source_bytes = sum(size for size, _ in source.values())
    source_tree = tree_hash(source)
    print(
        f"source: {len(source):,} files, {source_bytes:,} bytes, tree_sha256 {source_tree}",
        flush=True,
    )

    if args.verify_only:
        data = load_manifest(manifest_path)
        if data["source_file_count"] != len(source):
            die(f"manifest says {data['source_file_count']} source files; data/raw has {len(source)}")
        if data["source_bytes"] != source_bytes:
            die(f"manifest says {data['source_bytes']} source bytes; data/raw has {source_bytes}")
        if data["tree_sha256"] != source_tree:
            die("manifest tree_sha256 does not match data/raw")
        groups = resolve_groups(source)
        by_name = {entry["name"]: (meta, members) for entry, (meta, members) in zip(data["archives"], groups)}
        if [entry["name"] for entry in data["archives"]] != [meta["name"] for meta, _ in groups]:
            die("manifest archive names/order do not match the build groups")
        for entry in data["archives"]:
            meta, members = by_name[entry["name"]]
            if entry["roots"] != meta["roots"]:
                die(f"{entry['name']} manifest roots do not match the build groups")
            verify_archive(archive_dir / entry["name"], entry, members)
        print(f"PASS: {len(source):,} files extract to the original data/raw file set; manifest checksums match.", flush=True)
        return 0

    groups = resolve_groups(source)
    archive_dir.mkdir(parents=True, exist_ok=True)
    temp_paths: list[Path] = []
    entries: list[dict] = []
    try:
        for meta, members in groups:
            name = meta["name"]
            archive = archive_dir / name
            tmp = archive_dir / f"{name}.tmp"
            temp_paths.append(tmp)
            if tmp.exists():
                tmp.unlink()
            print(f"building {name} ({len(members):,} files, {sum(s for s, _ in members.values()):,} bytes) ...", flush=True)
            build_archive(name, meta["roots"], tmp)
            entry = archive_entry(tmp, name, meta["roots"], members)
            entries.append(entry)
            if not args.no_verify:
                verify_archive(tmp, entry, members)
        manifest = {
            "schema": SCHEMA,
            "created": date.today().isoformat(),
            "source": "data/raw",
            "source_report": f"{len(source):,} files, {source_bytes:,} bytes (scanned {date.today().isoformat()})",
            "source_file_count": len(source),
            "source_bytes": source_bytes,
            "tree_sha256_rule": TREE_RULE,
            "tree_sha256": source_tree,
            "archive_format": f"GNU tar (sorted, fixed mtime {TAR_MTIME}, owner/group 0) + zstd level {ZSTD_LEVEL}; paths relative to data/raw",
            "archive_dir": "backups/mirror",
            "archive_count": len(entries),
            "archive_bytes": sum(entry["size_bytes"] for entry in entries),
            "archives": entries,
            "restore_command": 'mkdir -p restore && for a in backups/mirror/*.tar.zst; do tar --zstd -xf "$a" -C restore; done',
            "scope": SCOPE,
        }
        for tmp in temp_paths:
            tmp.replace(archive_dir / tmp.name.removesuffix(".tmp"))
        temp_paths.clear()
        tmp_manifest = manifest_path.with_suffix(manifest_path.suffix + ".tmp")
        tmp_manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        tmp_manifest.replace(manifest_path)
        print(
            f"wrote {manifest_path}: {len(entries)} archives, {manifest['archive_bytes']:,} archive bytes; "
            f"source {len(source):,} files, {source_bytes:,} bytes",
            flush=True,
        )
        if not args.no_verify:
            print("PASS: archives extract to the original data/raw file set; manifest checksums verified.", flush=True)
    finally:
        for tmp in temp_paths:
            if tmp.exists():
                tmp.unlink()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
