#!/bin/bash
# accuracy-only sweeps for Panther (clusters retrieved u) and Tiptoe (clusters C, duplicated fraction, bits). usage: tune_baselines.sh DS N
PY=~/miniconda3/envs/ann/bin/python; DS=$1; N=$2; R=$(dirname "$(readlink -f "$0")")/results/campaign; mkdir -p $R
SQ=$(python3 -c "import math;print(round(math.sqrt($N)))")
(cd $(dirname "$(readlink -f "$0")")/panther; $PY pbench.py --dataset $DS --N $N --m 4 --sweep_u 8,12,16,24,32,48 --nq 1000 > $R/tune_panther_${DS}_$N.txt 2>&1)
cd $(dirname "$(readlink -f "$0")")/tiptoe
for C in $SQ $((SQ/2)) $((SQ/4)); do for dup in 0.2 0.5; do
  $PY tbench.py --dataset $DS --N $N --m 4 --C $C --dup $dup --sweep_bits 4,6,8 --nq 1000 2>&1 | grep -E "^\[tiptoe|accuracy\]" | sed "s/^/C=$C dup=$dup /" >> $R/tune_tiptoe_${DS}_$N.txt
done; done
