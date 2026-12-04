#!/bin/bash
# Deep1M (first 1M of Deep1B, d=96): main protocol (pub, m=4, E=64), Panther reveal/shared u=12, Tiptoe plain/gmw 4-bit. Sequential.
PY=~/miniconda3/envs/ann/bin/python
cd "$(dirname "$0")"
m=4; E=64
tag=deep_N1000000_m${m}_E${E}_pub
[ -s results/${tag}.json ] || $PY bench.py --dataset deep --N 1000000 --nq 1000 --nperf 32 --m $m --E $E --mode pub --threads "" --tag $tag > results/log_${tag}.txt 2>&1
[ -s results/detail_${tag}.json ] || $PY detail_bench.py $tag > results/log_detail_${tag}.txt 2>&1
[ -s results/breakdown_${tag}.json ] || $PY mask_model.py $tag > /dev/null 2>&1
(cd panther
 $PY pbench.py --dataset deep --N 1000000 --m $m --u 12 --nq 1000 --nperf 8 > results/log_panther_deep_N1000000_m${m}_u12.txt 2>&1
 $PY breakdown.py results/panther_deep_N1000000_m${m}_u12.json > /dev/null 2>&1
 $PY pbench.py --dataset deep --N 1000000 --m $m --u 12 --nq 1000 --nperf 8 --mode shared > results/log_panther_shared_deep_N1000000_m${m}_u12.txt 2>&1
 $PY breakdown.py results/panther_shared_deep_N1000000_m${m}_u12.json > /dev/null 2>&1)
(cd tiptoe
 $PY tbench.py --dataset deep --N 1000000 --m $m --bits 4 --nq 1000 --nperf 8 > results/log_tiptoe_deep_N1000000_m${m}_b4.txt 2>&1
 $PY breakdown.py results/tiptoe_deep_N1000000_m${m}_b4.json > /dev/null 2>&1
 $PY tbench.py --dataset deep --N 1000000 --m $m --bits 4 --nq 1000 --nperf 8 --mode gmw > results/log_tiptoempc_deep_N1000000_m${m}_b4.txt 2>&1
 $PY breakdown.py results/tiptoempc_deep_N1000000_m${m}_b4.json > /dev/null 2>&1)
echo done > results/deep_done.txt
