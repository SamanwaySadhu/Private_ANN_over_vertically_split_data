#!/bin/bash
# SIFT1M / GIST1M: main protocol at HNSW settings that reach recall@10 > 0.9 + Panther/Tiptoe baselines (registered in results/campaign/index.json)
cd /home/ec2-user/Private_ANN_over_vertically_split_data
PY=~/miniconda3/envs/ann/bin/python
$PY campaign.py sift 1000000 --main "8,100,128,6,12,32;16,200,128,6,12,16;16,200,256,6,12,16;32,400,128,6,12,16;32,400,256,6,12,16" --panther "16;32;48" --tiptoe "250,0.5,4;125,0.5,4"
echo SIFT_DONE
$PY campaign.py gist 1000000 --main "16,200,256,6,12,8;32,400,128,6,12,8;32,400,256,6,12,8;64,400,256,6,12,8" --panther "16;32;48" --tiptoe "250,0.5,4;125,0.5,4"
echo GIST_DONE
