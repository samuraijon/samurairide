# Raw-data mirror

This page covers the off-worktree mirror of the held raw data (`LIM-010`). It does not
cover the unheld GoldenCheetah timeseries table, which is an accepted out-of-scope limit
for release 1 (`LIM-016`).

## Current state

The held raw set in `data/raw/` is 7.6 GB on disk in 83,624 files (2026-12-18). The local
mirror set is ready:

- **Archives:** 4 compressed archives in `backups/mirror/` (gitignored) total
  **6,262,364,205 bytes (6.26 GB)**, so they fit inside the 10 GB Backblaze B2 free tier
  with room to spare.
- **Manifest:** [`data/derived/raw-mirror-manifest.json`](../data/derived/raw-mirror-manifest.json)
  records each archive's name, content roots, file count, uncompressed bytes, content tree
  hash, compressed size and SHA-256. The source file tree has 83,624 files,
  7,933,383,619 content bytes and tree SHA-256
  `9898dc6e991bb39d1c56be6181b2e34206768b2cef6bf1ffe133834b01e44f92`.
- **Build and verify:** [`scripts/build_raw_mirror.py`](../scripts/build_raw_mirror.py)
  packs `data/raw/` from sorted paths with fixed tar metadata, writes the manifest and
  extracts every archive into a temporary directory to compare every path, size and
  SHA-256 against the source tree.
- **Upload and verify:** [`scripts/mirror_raw.py`](../scripts/mirror_raw.py) checks the
  local archives, prints a dry-run plan, copies to a local test directory, or uploads
  through rclone to any S3-compatible target and verifies the uploaded objects. If
  rclone is not on PATH, `--upload` and `--local-dir` download pinned rclone v1.76.1
  into `.cache/tools/rclone` and check its SHA-256 before use; no manual install is
  needed. `MIRROR_REGION` is derived from a Backblaze B2 endpoint when omitted.
- **Shared manifest checks:** [`scripts/raw_mirror_common.py`](../scripts/raw_mirror_common.py)
  owns the manifest schema and validation for both scripts.
- **Config template:** [`mirror.env.example`](../mirror.env.example) names the four project
  secrets/env vars and defaults to Backblaze B2. No real key is in the repository.

The archives still sit on the same workspace volume, so there is no off-worktree copy yet.
`LIM-010` stays blocked until the owner creates a bucket and adds the credentials. No
engineering or archive work remains.

## Commands

```sh
# Verify local archive sizes and SHA-256 against the committed manifest
python3 scripts/mirror_raw.py --check

# Verify the local set and print the planned upload commands (no network)
python3 scripts/mirror_raw.py --dry-run

# Copy to a local directory and verify after copy, with no cloud account
python3 scripts/mirror_raw.py --local-dir /tmp/raw-mirror-local-test

# Rebuild, extract-verify and rewrite the manifest (needs data/raw, tar and zstd)
python3 scripts/build_raw_mirror.py

# Verify existing archives extract to the original data/raw file set
python3 scripts/build_raw_mirror.py --verify-only
```

Restore the raw tree into an empty directory:

```sh
mkdir -p restore
for a in backups/mirror/*.tar.zst; do tar --zstd -xf "$a" -C restore; done
```

Archive paths are relative to `data/raw/`, so `restore/` gets the same file tree.

## Owner action: create the Backblaze B2 bucket and project secrets

1. Create a private Backblaze B2 bucket. Note its S3 endpoint; it depends on the bucket's
   region (the template uses `https://s3.us-west-004.backblazeb2.com` as the example).
   The script derives the B2 region (for example `us-west-004`) from that endpoint.
2. Create an Application Key limited to that bucket with read/write/list access.
3. Add these values as project secrets or environment variables. In Freebuff, use **Settings →
   Project settings → Secrets** with the exact variable names below. Do not commit them:

   | Variable | Value |
   |---|---|
   | `MIRROR_ENDPOINT` | B2 S3 endpoint for the bucket's region |
   | `MIRROR_BUCKET` | private bucket name |
   | `MIRROR_KEY_ID` | Application Key ID |
   | `MIRROR_SECRET` | Application Key |
   | `MIRROR_PREFIX` | optional; default `samurairide/raw/2026-12-18` |
   | `MIRROR_REGION` | optional; auto-derived for B2 endpoints (example `us-west-004`); set only to override or for another provider |

   Use [`mirror.env.example`](../mirror.env.example) only as a template outside git.
   Local `.env` and `*.env` files are gitignored.
4. If rclone is not on PATH, nothing else is needed: `--upload` downloads pinned rclone
   v1.76.1 into `.cache/tools/rclone` and verifies its SHA-256. To use another binary,
   set `RCLONE_BIN` to its path. First-run rclone bootstrap needs HTTPS access to
   `downloads.rclone.org`.
5. Run:

   ```sh
   python3 scripts/mirror_raw.py --dry-run
   python3 scripts/mirror_raw.py --upload
   ```

   The upload uses rclone's S3 backend from environment variables. It first runs a
   read-only `rclone lsf` preflight on the bucket to check access before copying any
   archive, copies each archive with `rclone copyto --checksum`, then runs
   `rclone check --one-way` with a filter for each archive and `rclone lsjson` to check
   every remote name and size against the manifest. Add `--deep-verify` to download
   remote files during `rclone check` for a full-byte check. Secrets are passed only in
   the child process environment; the script never writes or prints them.

6. Record the upload date and prefix in `LIM-010` / PLAN §31 and close the row once the
   upload is verified.

## Other S3-compatible providers

The same script works with Cloudflare R2 or another S3-compatible store by changing
`MIRROR_ENDPOINT`, `MIRROR_BUCKET`, `MIRROR_KEY_ID` and `MIRROR_SECRET`; set
`MIRROR_PROVIDER=Cloudflare` for R2 or leave it as `Other` for other stores. The mirror
scope is held raw data only. Adding the accepted `LIM-016` table needs an explicit owner
scope expansion and at least 47 GB free plus headroom.
