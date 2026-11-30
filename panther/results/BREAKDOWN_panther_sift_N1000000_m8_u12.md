# panther_sift_N1000000_m8_u12: Panther baseline, vertically split query (rtt 0.1 ms, 10000 Mbps; server 64 cores, clients 8; n = 9 parties)

t=1000 clusters (sizes 524..1500, padded to mc=1500), u=12 retrieved, B=18 PIR buckets (186 items/bucket, 49 plaintext polys/item, dims 14x14), k'=1000 bins. 27,000 candidate points enter the exact top-k. Cuckoo failures per query: 0.00.

## Offline, per query (modelled)

| component | time | bytes |
|---|---|---|
| GC garbling (55,149,562 ANDs), server | 27 ms | tables to client 1: 1.76 GB |
| OT correlations for GC inputs | server 6 ms, client 6 ms | 27.28 MB / client |
| silent COTs for wrap-bit OTs (3,456,000) | server 4 ms, client 4 ms | 82.81 KB / client |
| per-query table reshuffle | free (index map) | 0 |
| **offline latency (garble + OT + table transfer)** | **1.4 s** | **27.36 MB / client** |

| circuit | calls | ANDs | wrapper share |
|---|---|---|---|
| approx_topk | 1 | 1,162,062 | 69% |
| exact_topk | 1 | 53,987,500 | 81% |

## Online, per query

| category | server | each client (max) |
|---|---|---|
| gc_labels | 27.28 MB | 218.24 MB |
| gc_ot | 438.19 MB | 54.77 MB |
| gc_out | 88 B | 88 B |
| he_centroid | 110.59 KB | 110.59 KB |
| he_points | 1.55 MB | 1.55 MB |
| output | 0 B | 280 B |
| pir_dec1 | 0 B | 151.73 MB |
| pir_dec2 | 0 B | 227.60 MB |
| pir_distribute | 0 B | 13.61 MB |
| pir_query | 3.80 MB | 3.80 MB |
| pir_resp | 276.38 MB | 48.79 MB |
| query_ct | 3.54 MB | 442.37 KB |
| share_norm | 32 B | 60 B |
| wrap_ot | 10.80 MB | 1.35 MB |
| **total** | **761.64 MB** | **721.99 MB** |

Compute (online): server he_distance 1 ms, pir_expand 11 ms, pir_dim1 493 ms, pir_dim2 52 ms, ot_send 6 ms; client 1 encrypt_query 1 ms, pir_query_encrypt 5 ms, threshold_decrypt_dist 0 ms, threshold_decrypt_pir 248 ms, gc_evaluate 192 ms, ot_receive 6 ms.

22 flights = 11 round trips. Communication 610 ms (rounds 1 ms, transfer 609 ms); compute server 563 ms, client 1 452 ms.

**Online latency: 1.6 s.**

## Accuracy

recall@10 vs float ground truth 0.8963; 72.3% of queries >= 0.9; secure == plain emulation on 8/8 sampled queries.
