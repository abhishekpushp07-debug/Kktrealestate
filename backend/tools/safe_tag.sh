#!/bin/bash
# Tag guard (root, after the phase-3t-r1 slip): refuse to tag when app paths are uncommitted, or when the commit does
# not contain every file the report lists. Usage: tools/safe_tag.sh TAG REPORT.md [REV]
# REPORT lists the files it claims, one per line, as "- `path`" under a "## Files" heading.
set -u
TAG=$1; REPORT=$2; REV=${3:-HEAD}
cd /app
DIRTY=$(git status --porcelain -- backend frontend/src frontend/public | grep -v '^??' )
UNTRACKED=$(git status --porcelain -- backend frontend/src | grep '^??' | grep -v 'e1_tests/' )
if [ -n "$DIRTY$UNTRACKED" ]; then echo "REFUSED: uncommitted app paths:"; echo "$DIRTY$UNTRACKED"; exit 1; fi
BASE=$(git describe --tags --abbrev=0 "$REV^" 2>/dev/null || git rev-list --max-parents=0 HEAD)
CHANGED=$(git diff --name-only "$BASE" "$REV")
MISSING=0
for f in $(sed -n '/^## Files/,/^## /p' "$REPORT" | grep -o '`[^`]*`' | tr -d '`'); do
  echo "$CHANGED" | grep -qx "$f" || { echo "REFUSED: $f is listed in the report but not changed in $BASE..$REV"; MISSING=1; }
done
[ $MISSING = 0 ] || exit 1
git tag "$TAG" "$REV" && echo "tagged $TAG at $(git rev-parse --short $REV) (diff vs $BASE checked)"
