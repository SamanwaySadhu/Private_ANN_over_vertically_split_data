#!/bin/bash
cd /home/ec2-user/Private_ANN_over_vertically_split_data
PY=~/miniconda3/envs/ann/bin/python
$PY campaign.py mnist 60000 --main "8,100,64,6,12,32;8,100,128,6,12,32;16,200,128,6,12,32" --panther "16;32" --tiptoe "61,0.5,4;30,0.5,4;122,0.2,4"
./tune_baselines.sh bigann 1000000
./tune_baselines.sh deep 1000000
echo CHAIN1_DONE
