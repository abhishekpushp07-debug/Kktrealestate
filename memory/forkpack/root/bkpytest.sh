cd /root/bkwt/backend && set -a && . ./.env && set +a && export DB_NAME=${BK_DB:-kkt_wt_src} KKT_PREVIEW_DB=${BK_DB:-kkt_wt_src}
exec /root/.venv/bin/python -m pytest -q -p no:cacheprovider "$@"
