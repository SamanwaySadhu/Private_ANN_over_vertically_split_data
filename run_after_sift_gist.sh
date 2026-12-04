#!/bin/bash
# waits for the SIFT/GIST chain, then resumes the BigANN size study (idempotent: finished steps are skipped)
cd /home/ec2-user/Private_ANN_over_vertically_split_data
while ! grep -q GIST_DONE results/chain_sift_gist.log; do sleep 30; done
./run_bigann_sizes.sh > results/chain_sizes2.log 2>&1
echo BIGANN_RESUMED_DONE > results/chain_all_done.txt
