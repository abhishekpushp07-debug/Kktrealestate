# secret scan of staged mobile files: PINs from test_credentials, long tokens, key-ish words
cd /app
PINS=$(grep -oE "PIN \*\*[0-9]{6}\*\*|code \*\*[0-9]{6,10}\*\*" memory/test_credentials.md | grep -oE "[0-9]{6,10}" | sort -u)
F=$(git diff --cached --name-only -- mobile/)
[ -z "$F" ] && { echo "nothing staged"; exit 0; }
hit=0
for p in $PINS; do grep -l -- "$p" $F 2>/dev/null && { echo "PIN $p found"; hit=1; }; done
grep -nE "(sk_live|sk_test|AKIA[0-9A-Z]{12}|eyJ[A-Za-z0-9_-]{20,}\.|-----BEGIN|Bearer [A-Za-z0-9_-]{24,})" $F 2>/dev/null | grep -v "Bearer <" && hit=1
grep -nE "(password|passwd|secret|api[_-]?key)\s*[:=]\s*['\"][^'\"]{6,}" $F 2>/dev/null && hit=1
[ $hit = 0 ] && echo "secret scan clean ($(echo $F | wc -w) files)"
exit $hit
