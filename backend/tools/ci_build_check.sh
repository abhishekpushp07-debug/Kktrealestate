#!/bin/bash
# Deployment readiness: the exact cloud build (CI=true yarn build, ESLint warnings = errors, no cache) into a temp dir.
set -u
OUT=$(mktemp -d)
cd /app/frontend
rm -rf node_modules/.cache # the cloud build starts with no cache: lint every file, not only changed ones
env -u DISABLE_ESLINT_PLUGIN -u ESLINT_NO_DEV_ERRORS CI=true BUILD_PATH=$OUT yarn build > /tmp/ci_build.log 2>&1
RC=$?
grep -nE "Line [0-9]+:|^src/" /tmp/ci_build.log
rm -rf "$OUT"
[ $RC -eq 0 ] && echo "CI BUILD CLEAN" || echo "CI BUILD FAILED (see /tmp/ci_build.log)"
exit $RC
