#!/bin/bash
# BigANN subsets (first N of BIGANN-1B): main protocol (3 HNSW/LSH settings), Panther (reveal+shared), Tiptoe (gc+gmw). N=1M already exists (chain2).
cd /home/ec2-user/Private_ANN_over_vertically_split_data
PY=~/miniconda3/envs/ann/bin/python
mkdir -p results/cfg
# ---- 100k
$PY campaign.py bigann 100000 --main "8,100,64,6,12,32;8,100,128,6,12,32;16,200,128,6,12,32" --panther "16;32;48" --tiptoe "80,0.5,4;40,0.5,4"
$PY cfg_study2.py bigann 100000 1000 results/cfg/cfg_bigann_100000.json > results/cfg/log_bigann_100000.txt 2>&1
echo SIZE_100K_DONE
# ---- 10M
$PY campaign.py bigann 10000000 --main "8,100,64,6,12,8;8,100,128,6,12,8;16,200,128,6,12,8" --panther "16;32;48" --tiptoe "790,0.5,4;395,0.5,4"
CF='[[8,100,6,12],[16,200,6,12]]' $PY cfg_study2.py bigann 10000000 1000 results/cfg/cfg_bigann_10000000.json > results/cfg/log_bigann_10000000.txt 2>&1
echo SIZE_10M_DONE
