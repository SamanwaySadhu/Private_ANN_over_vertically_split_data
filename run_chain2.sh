#!/bin/bash
cd /home/ec2-user/Private_ANN_over_vertically_split_data
PY=~/miniconda3/envs/ann/bin/python
MAIN="8,100,64,6,12,16;8,100,128,6,12,16;16,200,128,6,12,16"
$PY campaign.py bigann 1000000 --main "$MAIN" --panther "16;32;48" --tiptoe "250,0.5,4;125,0.5,4"
$PY campaign.py deep 1000000 --main "$MAIN" --panther "16;32;48" --tiptoe "250,0.5,6;125,0.5,6"
echo CHAIN2_DONE
