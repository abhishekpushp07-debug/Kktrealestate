#!/bin/bash
# Resumable driver: gate.sh OUTDIR PART... — runs each part (bkal1_run.sh, a NEW fresh copy each) unless OUTDIR/<part>.ok exists.
O=$1; shift; T=$(cd $(dirname $0) && pwd); mkdir -p $O
for P in "$@"; do
  [ -e $O/$P.ok ] && continue
  bash $T/bkal1_run.sh $O $P
  F=$O/$P.json; [ $P = fin ] && F=$O/fin/done
  [ -s $F ] && touch $O/$P.ok
done
