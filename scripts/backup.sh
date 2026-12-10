#!/usr/bin/env bash
# Local backup of the whole repository: a tag at the current commit and a binary
# bundle of every branch and tag. The bundle is a complete clone source, so a
# lost worktree or a bad reset can be restored from it without a remote.
#
#   scripts/backup.sh              tag and bundle now
#   scripts/backup.sh --list       list the bundles held
#
# Bundles go to backups/ (gitignored) and are named by the minute. The newest 10
# are kept; older ones are removed, because a bundle is about 55 MB.
set -euo pipefail

cd "$(dirname "$0")/.."

DIR="backups"
KEEP=10

if [[ "${1:-}" == "--list" ]]; then
  ls -lh "$DIR" 2>/dev/null || echo "no backups yet"
  exit 0
fi

mkdir -p "$DIR"
STAMP="$(date +%Y%m%d-%H%M)"
TAG="backup-$STAMP"

git tag -f "$TAG" >/dev/null
git bundle create "$DIR/$STAMP-all.bundle" --all >/dev/null

echo "tag    $TAG -> $(git rev-parse --short HEAD)"
echo "bundle $DIR/$STAMP-all.bundle ($(du -h "$DIR/$STAMP-all.bundle" | cut -f1))"

# Keep the newest KEEP bundles.
ls -1t "$DIR"/*-all.bundle 2>/dev/null | tail -n +$((KEEP + 1)) | while read -r old; do
  rm -f "$old"
  echo "removed old bundle $old"
done

exit 0
