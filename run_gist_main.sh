#!/bin/bash
# GIST1M, main protocol, mode pub; all (m,E). Sequential so timings are not disturbed.
PY=~/miniconda3/envs/ann/bin/python
cd "$(dirname "$0")"
while pgrep -f "bench.py --dataset gist" >/dev/null; do sleep 15; done
for m in 4 2 8; do for E in 64 32 128; do
  tag=gist_N1000000_m${m}_E${E}_pub
  [ -s results/${tag}.json ] || $PY bench.py --dataset gist --N 1000000 --nq 1000 --nperf 32 --m $m --E $E --mode pub --threads "" --tag $tag > results/log_${tag}.txt 2>&1
  [ -s results/detail_${tag}.json ] || $PY detail_bench.py $tag > results/log_detail_${tag}.txt 2>&1
  [ -s results/breakdown_${tag}.json ] || $PY mask_model.py $tag > /dev/null 2>&1
done; done
echo done > results/gist_main_done.txt
