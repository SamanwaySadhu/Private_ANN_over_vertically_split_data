#!/bin/bash
# Orchestrates the rest: waits for the running SIFT campaign, then GIST (trimmed), then BigANN 10M (no recall sweeps); builds a workbook after each stage.
cd /home/ec2-user/Private_ANN_over_vertically_split_data
PY=~/miniconda3/envs/ann/bin/python
while pgrep -f "campaign.py sift 1000000" > /dev/null; do sleep 30; done
EXTRA=0 DS=sift $PY build_master_excel.py SIFT_recall_and_performance.xlsx > results/build_sift_xlsx.log 2>&1
echo SIFT_XLSX_DONE > results/stage_sift_done.txt
$PY campaign.py gist 1000000 --main "16,200,256,6,12,8;32,400,128,6,12,8;32,400,256,6,12,8" --panther "16;32;48" --tiptoe "250,0.5,4;125,0.5,4"
EXTRA=0 DS=gist $PY build_master_excel.py GIST_recall_and_performance.xlsx > results/build_gist_xlsx.log 2>&1
echo GIST_XLSX_DONE > results/stage_gist_done.txt
$PY campaign.py bigann 10000000 --noks --main "8,100,64,6,12,8;8,100,128,6,12,8;16,200,128,6,12,8" --panther "16;32;48" --tiptoe "790,0.5,4;395,0.5,4"
EXTRA=0 DS=sift,gist,bigann $PY build_master_excel.py SIFT_GIST_BIGANN_recall_and_performance.xlsx > results/build_all_xlsx.log 2>&1
echo ALL_XLSX_DONE > results/stage_all_done.txt
