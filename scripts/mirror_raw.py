#!/usr/bin/env python3
"""Check, dry-run, local-test and upload the held raw-data mirror archives.

The default target is Backblaze B2 through its S3-compatible API. The upload
logic is provider-agnostic: rclone uses the S3 endpoint, bucket, key id and
secret supplied through project secrets or environment variables. No secret is
written to disk, printed or committed.

Usage:
  python3 scripts/mirror_raw.py --check
  python3 scripts/mirror_raw.py --dry-run
  python3 scripts/mirror_raw.py --local-dir /tmp/raw-mirror-local-test
  python3 scripts/mirror_raw.py --upload [--deep-verify]

Required environment variables for --upload (never commit values):
  MIRROR_ENDPOINT  S3-compatible endpoint (Backblaze B2 example in mirror.env.example)
  MIRROR_BUCKET    private bucket name
  MIRROR_KEY_ID    application/access key id
  MIRROR_SECRET    application/access secret
Optional:
  MIRROR_PREFIX      object prefix (default: samurairide/raw/2026-12-18)
  MIRROR_PROVIDER    rclone S3 provider (default: Other; use Cloudflare for R2 if desired)
  MIRROR_REGION      optional S3 region (auto-derived for Backblaze B2 endpoints)
  RCLONE_BIN         path to rclone; if unset and rclone is not on PATH, a pinned
                     rclone v1.76.1 binary is downloaded to .cache/tools/rclone
                     with a SHA-256 check before --upload or --local-dir

The manifest is data/derived/raw-mirror-manifest.json. Archives are read from
backups/mirror/ by default and are not committed.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path
from urllib.parse import urlparse

from raw_mirror_common import die, load_manifest, sha256_file

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "data" / "derived" / "raw-mirror-manifest.json"
DEFAULT_PREFIX = "samurairide/raw/2026-12-18"
REQUIRED_ENV = ("MIRROR_ENDPOINT", "MIRROR_BUCKET", "MIRROR_KEY_ID", "MIRROR_SECRET")
RCLONE_VERSION = "v1.76.1"
RCLONE_ZIP_URL = "https://downloads.rclone.org/v1.76.1/rclone-v1.76.1-linux-amd64.zip"
RCLONE_ZIP_SHA256 = "76e009a1d5d9325eeec3f9e0f6140c48f7b06a8cc66cec4d8ce8f1024ffa6c31"
RCLONE_BINARY_SHA256 = "61cf690cecc327eb3d9cfa0fcb2555f1a068c580ab59ae2bbd87f15ddd9c2192"
RCLONE_CACHE = ROOT / ".cache" / "tools" / "rclone"


def fmt_bytes(value: int) -> str:
    if value >= 1_000_000_000:
        return f"{value / 1_000_000_000:.2f} GB"
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f} MB"
    if value >= 1_000:
        return f"{value / 1_000:.1f} kB"
    return f"{value} B"


def verify_local(manifest: dict, archive_dir: Path) -> None:
    if not archive_dir.is_dir():
        die(f"archive directory is missing: {archive_dir} (run scripts/build_raw_mirror.py)")
    print(f"manifest: {manifest.get('source_report', 'raw data')}")
    print(
        f"local archives: {manifest['archive_count']} archive(s), {manifest['archive_bytes']:,} bytes "
        f"({fmt_bytes(manifest['archive_bytes'])}), source {manifest['source_file_count']:,} files, "
        f"{manifest['source_bytes']:,} bytes"
    )
    for item in manifest["archives"]:
        path = archive_dir / item["name"]
        if not path.is_file():
            die(f"archive is missing: {path}")
        size = path.stat().st_size
        if size != item["size_bytes"]:
            die(f"{item['name']} size {size} does not match manifest {item['size_bytes']}")
        digest = sha256_file(path)
        if digest != item["sha256"]:
            die(f"{item['name']} sha256 {digest} does not match manifest {item['sha256']}")
        print(f"ok   {item['name']}: {item['file_count']:,} files, {fmt_bytes(item['size_bytes'])}, sha256 {digest[:16]}...")
    print("PASS: local archives match the manifest.")


def cached_rclone() -> str | None:
    if RCLONE_CACHE.is_file() and os.access(RCLONE_CACHE, os.X_OK):
        if sha256_file(RCLONE_CACHE) == RCLONE_BINARY_SHA256:
            return str(RCLONE_CACHE)
    return None


def bootstrap_rclone() -> str:
    if not (sys.platform.startswith("linux") and platform.machine().lower() in {"x86_64", "amd64"}):
        raise RuntimeError("automatic rclone bootstrap supports Linux x86_64 only; install rclone or set RCLONE_BIN")
    print(f"rclone not found; bootstrapping rclone {RCLONE_VERSION} into {RCLONE_CACHE} ...", flush=True)
    RCLONE_CACHE.parent.mkdir(parents=True, exist_ok=True)
    tmp_zip = RCLONE_CACHE.parent / "rclone-download.zip.tmp"
    member = f"rclone-{RCLONE_VERSION}-linux-amd64/rclone"
    try:
        request = urllib.request.Request(RCLONE_ZIP_URL, headers={"User-Agent": "samurairide-raw-mirror/1.0"})
        with urllib.request.urlopen(request, timeout=120) as response, tmp_zip.open("wb") as handle:
            shutil.copyfileobj(response, handle)
        zip_digest = sha256_file(tmp_zip)
        if zip_digest != RCLONE_ZIP_SHA256:
            raise RuntimeError(f"rclone zip sha256 {zip_digest} does not match pinned {RCLONE_ZIP_SHA256}")
        with zipfile.ZipFile(tmp_zip) as archive:
            if member not in archive.namelist():
                raise RuntimeError(f"rclone zip does not contain {member}")
            with archive.open(member) as source, RCLONE_CACHE.open("wb") as target:
                shutil.copyfileobj(source, target)
        RCLONE_CACHE.chmod(0o755)
        binary_digest = sha256_file(RCLONE_CACHE)
        if binary_digest != RCLONE_BINARY_SHA256:
            raise RuntimeError(f"rclone binary sha256 {binary_digest} does not match pinned {RCLONE_BINARY_SHA256}")
        print(f"rclone ready: {RCLONE_CACHE} ({RCLONE_VERSION}, sha256 verified)", flush=True)
        return str(RCLONE_CACHE)
    finally:
        if tmp_zip.exists():
            tmp_zip.unlink()
        if RCLONE_CACHE.exists() and sha256_file(RCLONE_CACHE) != RCLONE_BINARY_SHA256:
            RCLONE_CACHE.unlink()


def find_rclone(allow_bootstrap: bool = False, required: bool = False) -> str | None:
    override = (os.environ.get("RCLONE_BIN") or "").strip()
    if override:
        resolved = shutil.which(override) or override
        if not Path(resolved).is_file():
            die(f"RCLONE_BIN does not exist: {resolved}")
        return resolved
    system = shutil.which("rclone")
    if system:
        return system
    cached = cached_rclone()
    if cached:
        return cached
    if allow_bootstrap:
        try:
            return bootstrap_rclone()
        except Exception as exc:
            if required:
                die(f"rclone is required but the bootstrap failed: {exc}; install rclone or set RCLONE_BIN")
            print(f"rclone bootstrap failed ({exc}); continuing without rclone", flush=True)
    return None


def derive_region(endpoint: str, explicit: str) -> str:
    if explicit:
        return explicit
    host = urlparse(endpoint if "://" in endpoint else "https://" + endpoint).hostname or ""
    match = re.match(r"^s3\.([a-z0-9-]+)\.backblazeb2\.com$", host, re.I)
    return match.group(1) if match else ""


def cloud_settings(require: bool) -> dict:
    env = {name: (os.environ.get(name) or "").strip() for name in REQUIRED_ENV}
    missing = [name for name in REQUIRED_ENV if not env[name]]
    prefix = (os.environ.get("MIRROR_PREFIX") or "").strip().strip("/") or DEFAULT_PREFIX
    provider = (os.environ.get("MIRROR_PROVIDER") or "").strip() or "Other"
    region = derive_region(env["MIRROR_ENDPOINT"], (os.environ.get("MIRROR_REGION") or "").strip())
    if require and missing:
        die("missing required environment variable(s): " + ", ".join(missing) + " (see mirror.env.example)")
    bucket = env["MIRROR_BUCKET"]
    if "/" in bucket or any(ch.isspace() for ch in bucket):
        die("MIRROR_BUCKET must be a bucket name, not a path")
    return {
        "endpoint": env["MIRROR_ENDPOINT"],
        "bucket": bucket,
        "key_id": env["MIRROR_KEY_ID"],
        "secret": env["MIRROR_SECRET"],
        "prefix": prefix,
        "provider": provider,
        "region": region,
        "missing": missing,
    }


def remote_target(settings: dict) -> str:
    path = settings["bucket"]
    if settings["prefix"]:
        path += "/" + settings["prefix"]
    return "mirror:" + path


def rclone_s3_env(settings: dict) -> dict:
    env = os.environ.copy()
    env["RCLONE_CONFIG"] = os.devnull
    env.update(
        {
            "RCLONE_CONFIG_MIRROR_TYPE": "s3",
            "RCLONE_CONFIG_MIRROR_PROVIDER": settings["provider"],
            "RCLONE_CONFIG_MIRROR_ENDPOINT": settings["endpoint"],
            "RCLONE_CONFIG_MIRROR_ACCESS_KEY_ID": settings["key_id"],
            "RCLONE_CONFIG_MIRROR_SECRET_ACCESS_KEY": settings["secret"],
        }
    )
    if settings["region"]:
        env["RCLONE_CONFIG_MIRROR_REGION"] = settings["region"]
    return env


def run_rclone(command: list[str], env: dict | None = None, capture: bool = False) -> subprocess.CompletedProcess:
    shown = " ".join(command[:2]) + " ..."
    try:
        if capture:
            result = subprocess.run(command, env=env, text=True, capture_output=True)
        else:
            result = subprocess.run(command, env=env)
    except FileNotFoundError:
        die("rclone is not available; install rclone, set RCLONE_BIN, or allow the checksum-pinned bootstrap")
    if result.returncode != 0:
        detail = ""
        if capture:
            detail = (result.stderr or result.stdout or "").strip()
        die(f"rclone failed ({result.returncode}) during {shown}" + (f": {detail}" if detail else ""))
    return result


def upload_and_verify(
    manifest: dict,
    archive_dir: Path,
    dest: str,
    env: dict | None,
    rclone: str,
    deep_verify: bool,
    preflight_path: str | None = None,
) -> None:
    if preflight_path:
        print(f"preflight: check rclone access to {preflight_path} ...", flush=True)
        run_rclone([rclone, "lsf", preflight_path, "--dirs-only", "--max-depth", "1"], env=env)
    archives = manifest["archives"]
    for item in archives:
        src = archive_dir / item["name"]
        target = f"{dest}/{item['name']}"
        print(f"upload {item['name']} ({fmt_bytes(item['size_bytes'])}) ...", flush=True)
        run_rclone(
            [
                rclone,
                "copyto",
                str(src),
                target,
                "--checksum",
                "--retries",
                "3",
                "--low-level-retries",
                "10",
                "--stats-one-line",
                "--stats",
                "30s",
            ],
            env=env,
        )
    print("verify: rclone check --one-way" + (" --download" if deep_verify else "") + " ...", flush=True)
    check_cmd = [rclone, "check", str(archive_dir), dest, "--one-way"]
    for item in archives:
        check_cmd.extend(["--include", f"/{item['name']}"])
    if deep_verify:
        check_cmd.append("--download")
    run_rclone(check_cmd, env=env)
    listing = run_rclone([rclone, "lsjson", dest, "--files-only"], env=env, capture=True)
    try:
        items = json.loads(listing.stdout or "[]")
    except json.JSONDecodeError as exc:
        die(f"rclone lsjson returned invalid JSON: {exc}")
    by_name = {item["Name"]: item for item in items if not item.get("IsDir")}
    for item in archives:
        remote = by_name.get(item["name"])
        if remote is None:
            die(f"uploaded archive is missing from remote listing: {item['name']}")
        if int(remote.get("Size", -1)) != item["size_bytes"]:
            die(f"{item['name']} remote size {remote.get('Size')} does not match manifest {item['size_bytes']}")
    print(
        f"PASS: {len(archives)} archives uploaded to {dest} and verified "
        "(names, sizes, rclone check" + (" with --download" if deep_verify else "") + ")."
    )


def local_test(manifest: dict, archive_dir: Path, destination: Path, rclone: str | None, deep_verify: bool) -> None:
    destination = destination.resolve()
    if destination == archive_dir.resolve():
        die("--local-dir must differ from the archive directory")
    destination.mkdir(parents=True, exist_ok=True)
    if rclone:
        print(f"local test using rclone at {rclone}; destination {destination}", flush=True)
        env = os.environ.copy()
        env["RCLONE_CONFIG"] = os.devnull
        upload_and_verify(manifest, archive_dir, str(destination), env, rclone, deep_verify)
        return
    print(
        "rclone not found; local test uses built-in copy and SHA-256 verification "
        "(install rclone to test its copy/check path)",
        flush=True,
    )
    for item in manifest["archives"]:
        src = archive_dir / item["name"]
        dst = destination / item["name"]
        if src.resolve() != dst.resolve():
            shutil.copy2(src, dst)
        if dst.stat().st_size != item["size_bytes"]:
            die(f"local copy {item['name']} has the wrong size")
        digest = sha256_file(dst)
        if digest != item["sha256"]:
            die(f"local copy {item['name']} sha256 {digest} does not match manifest {item['sha256']}")
        print(f"ok   copied {item['name']} to {destination} and matched manifest sha256", flush=True)
    print(f"PASS: {len(manifest['archives'])} archives copied to {destination} and verified.")


def dry_run(manifest: dict, archive_dir: Path) -> None:
    print("Raw-data mirror dry run (no network and no upload)")
    verify_local(manifest, archive_dir)
    settings = cloud_settings(require=False)
    target = remote_target(settings) if not settings["missing"] else "mirror:<MIRROR_BUCKET>/<MIRROR_PREFIX>"
    print(f"default target: Backblaze B2 S3-compatible (endpoint from MIRROR_ENDPOINT)")
    print(f"planned endpoint: {settings['endpoint'] or '<MIRROR_ENDPOINT>'}")
    print(f"planned bucket: {settings['bucket'] or '<MIRROR_BUCKET>'}")
    print(f"planned prefix: {settings['prefix']}")
    print(f"planned provider: {settings['provider']}")
    print(f"planned region: {settings['region'] or '(provider default)'}")
    if settings["missing"]:
        print("missing project secrets/env vars: " + ", ".join(settings["missing"]))
        print("see mirror.env.example for the Backblaze B2 values; do not commit real keys")
    else:
        print("cloud environment variables: all four required values are set")
    rclone = find_rclone(allow_bootstrap=False)
    if rclone:
        print(f"rclone: {rclone}")
    else:
        print(
            f"rclone: not on PATH; --upload/--local-dir will bootstrap pinned rclone {RCLONE_VERSION} "
            "into .cache/tools/rclone with a SHA-256 check"
        )
    print("commands that --upload will run:")
    print(f"  rclone lsf mirror:{settings['bucket'] or '<MIRROR_BUCKET>'} --dirs-only --max-depth 1  # preflight access check")
    for item in manifest["archives"]:
        print(f"  rclone copyto backups/mirror/{item['name']} {target}/{item['name']} --checksum")
    includes = " ".join(f"--include /{item['name']}" for item in manifest["archives"])
    print(f"  rclone check backups/mirror {target} --one-way {includes}")
    print(f"  rclone lsjson {target} --files-only  # verify names and sizes from manifest")
    print("dry run complete; nothing was uploaded")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check, dry-run, local-test or upload the held raw-data mirror.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="verify local archives against the manifest")
    mode.add_argument("--dry-run", action="store_true", help="verify local archives and print the upload plan")
    mode.add_argument("--local-dir", metavar="DIR", help="copy archives to DIR and verify them after copy (no cloud)")
    mode.add_argument("--upload", action="store_true", help="upload to the configured S3-compatible bucket and verify")
    parser.add_argument("--deep-verify", action="store_true", help="with --upload or --local-dir, download remote files during rclone check")
    parser.add_argument("--archive-dir", default=None, help="archive directory (default: manifest archive_dir, backups/mirror)")
    parser.add_argument("--manifest", default=str(DEFAULT_MANIFEST), help="manifest path (default: data/derived/raw-mirror-manifest.json)")
    args = parser.parse_args()
    if args.deep_verify and not (args.upload or args.local_dir):
        die("--deep-verify is only valid with --upload or --local-dir")

    manifest = load_manifest(Path(args.manifest).resolve())
    if args.archive_dir:
        archive_dir = Path(args.archive_dir).resolve()
    else:
        archive_dir = (ROOT / (manifest.get("archive_dir") or "backups/mirror")).resolve()
    if args.check:
        verify_local(manifest, archive_dir)
        return 0
    if args.dry_run:
        dry_run(manifest, archive_dir)
        return 0
    if args.local_dir:
        verify_local(manifest, archive_dir)
        rclone = find_rclone(allow_bootstrap=True, required=False)
        local_test(manifest, archive_dir, Path(args.local_dir), rclone, args.deep_verify)
        return 0
    if args.upload:
        verify_local(manifest, archive_dir)
        settings = cloud_settings(require=True)
        rclone = find_rclone(allow_bootstrap=True, required=True)
        if not rclone:
            die("rclone is not available; install rclone, set RCLONE_BIN, or check network access for the bootstrap")
        upload_and_verify(
            manifest,
            archive_dir,
            remote_target(settings),
            rclone_s3_env(settings),
            rclone,
            args.deep_verify,
            preflight_path="mirror:" + settings["bucket"],
        )
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
