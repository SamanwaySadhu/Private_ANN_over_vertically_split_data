# panther_sift_N1000000_m4_u12: Panther baseline, vertically split query (rtt 0.1 ms, 10000 Mbps; server 64 cores, clients 8; n = 5 parties)

t=1000 clusters (sizes 524..1500, padded to mc=1500), u=12 retrieved, B=18 PIR buckets (186 items/bucket, 49 plaintext polys/item, dims 14x14), k'=1000 bins. 27,000 candidate points enter the exact top-k. Cuckoo failures per query: 0.00.

## Offline, per query (modelled)

| component | time | bytes |
|---|---|---|
| GC garbling (34,689,562 ANDs), server | 17 ms | tables to client 1: 1.11 GB |
| OT correlations for GC inputs | server 3 ms, client 6 ms | 27.28 MB / client |
| silent COTs for wrap-bit OTs (3,456,000) | server 4 ms, client 7 ms | 165.63 KB / client |
| per-query table reshuffle | free (index map) | 0 |
| **offline latency (garble + OT + table transfer)** | **912 ms** | **27.45 MB / client** |

| circuit | calls | ANDs | wrapper share |
|---|---|---|---|
| approx_topk | 1 | 790,062 | 55% |
| exact_topk | 1 | 33,899,500 | 69% |

## Online, per query

| category | server | each client (max) |
|---|---|---|
| gc_labels | 27.28 MB | 109.12 MB |
| gc_ot | 219.09 MB | 54.77 MB |
| gc_out | 88 B | 88 B |
| he_centroid | 55.30 KB | 55.30 KB |
| he_points | 774.14 KB | 774.14 KB |
| output | 0 B | 120 B |
| pir_dec1 | 0 B | 65.03 MB |
| pir_dec2 | 0 B | 97.54 MB |
| pir_distribute | 0 B | 11.02 MB |
| pir_query | 3.80 MB | 3.80 MB |
| pir_resp | 146.33 MB | 48.79 MB |
| query_ct | 3.54 MB | 884.74 KB |
| share_norm | 16 B | 28 B |
| wrap_ot | 10.80 MB | 2.70 MB |
| **total** | **411.67 MB** | **394.48 MB** |

Compute (online): server he_distance 1 ms, pir_expand 11 ms, pir_dim1 493 ms, pir_dim2 52 ms, ot_send 3 ms; client 1 encrypt_query 1 ms, pir_query_encrypt 5 ms, threshold_decrypt_dist 0 ms, threshold_decrypt_pir 245 ms, gc_evaluate 121 ms, ot_receive 6 ms.

22 flights = 11 round trips. Communication 330 ms (rounds 1 ms, transfer 329 ms); compute server 561 ms, client 1 379 ms.

**Online latency: 1.3 s.**

## Accuracy

recall@10 vs float ground truth 0.8963; 72.3% of queries >= 0.9; secure == plain emulation on 8/8 sampled queries.
