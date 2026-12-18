cd /root/cxwt/backend && set -a && . ./.env && set +a && export DB_NAME=${BK_DB:-kkt_bk_src} KKT_PREVIEW_DB=${BK_DB:-kkt_bk_src}
exec /root/.venv/bin/python -m pytest -q -p no:cacheprovider "$@"
