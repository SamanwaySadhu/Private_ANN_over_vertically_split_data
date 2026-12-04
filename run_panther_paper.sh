#!/bin/bash
# Paper-faithful Panther reruns (reveal mode + cuckoo batch PIR, clusters padded to the largest k-means cluster (cap 0), t=sqrt(N), delta=0.01, u=12)
cd /home/ec2-user/Private_ANN_over_vertically_split_data/panther
PY=/home/ec2-user/miniconda3/envs/ann/bin/python
while [ ! -f ../results/stage_all_done.txt ]; do sleep 60; done
for spec in "sift 1000000" "gist 1000000" "deep 1000000" "bigann 100000" "bigann 1000000" "bigann 10000000" "mnist 60000"; do
  set -- $spec; tag=paperP_$1_N$2_m4_u12
  [ -f results/$tag.json ] || $PY pbench.py --dataset $1 --N $2 --m 4 --u 12 --cap 0 --mode reveal --nq 1000 --nperf 8 --tag $tag > results/log_$tag.txt 2>&1
done
echo PANTHER_PAPER_DONE > ../results/stage_panther_paper_done.txt
