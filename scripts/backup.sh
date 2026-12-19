#!/usr/bin/env bash
# Local backup of the whole repository: a tag at the current commit and a binary
# bundle of every branch and tag. The bundle is a complete clone source, so a
# lost worktree or a bad reset can be restored from it without a remote.
#
#   scripts/backup.sh              tag and bundle now
#   scripts/backup.sh --raw        also archive the raw deposits (7.6 GB on 2026-12-18)
#   scripts/backup.sh --list       list the backups held
#
# Bundles go to backups/ (gitignored) and are named by the minute. The newest 10
# are kept; older ones are removed, because a bundle is about 55 MB. The raw
# deposits are gitignored and live in one place, so --raw writes a tarball; the
# newest 2 are kept. The off-worktree mirror uses scripts/build_raw_mirror.py and
# scripts/mirror_raw.py; see docs/mirror.md.
set -euo pipefail

cd "$(dirname "$0")/.."

DIR="backups"
KEEP=10

if [[ "${1:-}" == "--list" ]]; then
  ls -lh "$DIR" 2>/dev/null || echo "no backups yet"
  exit 0
fi

WITH_RAW=0
[[ "${1:-}" == "--raw" ]] && WITH_RAW=1

mkdir -p "$DIR"
STAMP="$(date +%Y%m%d-%H%M)"
TAG="backup-$STAMP"

git tag -f "$TAG" >/dev/null
git bundle create "$DIR/$STAMP-all.bundle" --all >/dev/null

echo "tag    $TAG -> $(git rev-parse --short HEAD)"
echo "bundle $DIR/$STAMP-all.bundle ($(du -h "$DIR/$STAMP-all.bundle" | cut -f1))"

if [[ "$WITH_RAW" == 1 ]]; then
  RAW="$DIR/raw-$STAMP.tar.gz"
  tar -czf "$RAW" -C . data/raw
  echo "raw    $RAW ($(du -h "$RAW" | cut -f1))"
  ls -1t "$DIR"/raw-*.tar.gz 2>/dev/null | tail -n +3 | while read -r old; do
    rm -f "$old"
    echo "removed old raw archive $old"
  done
fi

# Keep the newest KEEP bundles.
ls -1t "$DIR"/*-all.bundle 2>/dev/null | tail -n +$((KEEP + 1)) | while read -r old; do
  rm -f "$old"
  echo "removed old bundle $old"
done

exit 0
