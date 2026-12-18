#!/bin/bash
# the full SEC2 matrix on a NEW fresh copy: sec2_full.sh OUTDIR [TREE]
O=$1; T=${2:-/root/sec2wt}; L=/root/sec2wt/memory/qa/phaseSEC/lab; mkdir -p $O
(bash $L/sec2_srv.sh copy && bash $L/sec2_srv.sh srv $T) > $O/up.log 2>&1 || exit 1
W=/root/sec2wt bash $L/sec2_run.sh $O
cp /var/lib/kkt_lab/sec2_srv.log $O/server.log 2>/dev/null
