#!/bin/bash
# GIST1M baselines (Panther reveal/shared, Tiptoe plain/gmw) for m=2,4,8. Waits for the main runs.
PY=~/miniconda3/envs/ann/bin/python
cd "$(dirname "$0")"
while [ ! -f results/gist_main_done.txt ]; do sleep 30; done
(cd panther && $PY pbench.py --dataset gist --N 1000000 --m 4 --sweep_u 4,8,12,16,24 --nq 1000 > results/sweep_gist_N1000000.txt 2>&1)
(cd tiptoe && $PY tbench.py --dataset gist --N 1000000 --m 4 --sweep_bits 3,4 --nq 1000 > results/sweep_gist_N1000000.txt 2>&1)
for m in 4 2 8; do
  (cd panther
   $PY pbench.py --dataset gist --N 1000000 --m $m --u 12 --nq 1000 --nperf 8 > results/log_panther_gist_N1000000_m${m}_u12.txt 2>&1
   $PY breakdown.py results/panther_gist_N1000000_m${m}_u12.json > /dev/null 2>&1
   $PY pbench.py --dataset gist --N 1000000 --m $m --u 12 --nq 1000 --nperf 8 --mode shared > results/log_panther_shared_gist_N1000000_m${m}_u12.txt 2>&1
   $PY breakdown.py results/panther_shared_gist_N1000000_m${m}_u12.json > /dev/null 2>&1)
  (cd tiptoe
   $PY tbench.py --dataset gist --N 1000000 --m $m --bits 4 --nq 1000 --nperf 8 > results/log_tiptoe_gist_N1000000_m${m}_b4.txt 2>&1
   $PY breakdown.py results/tiptoe_gist_N1000000_m${m}_b4.json > /dev/null 2>&1
   $PY tbench.py --dataset gist --N 1000000 --m $m --bits 4 --nq 1000 --nperf 8 --mode gmw > results/log_tiptoempc_gist_N1000000_m${m}_b4.txt 2>&1
   $PY breakdown.py results/tiptoempc_gist_N1000000_m${m}_b4.json > /dev/null 2>&1)
done
echo done > results/gist_baselines_done.txt
