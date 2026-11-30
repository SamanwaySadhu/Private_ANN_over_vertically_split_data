# panther_shared_gist_N1000000_m8_u12: Panther baseline, vertically split query (rtt 0.1 ms, 10000 Mbps; server 64 cores, clients 8; n = 9 parties)

t=1000 clusters (sizes 475..1500, padded to mc=1500), u=12 retrieved, B=12 PIR buckets (1000 items/bucket, 354 plaintext polys/item, dims 32x32), k'=1000 bins. 18,000 candidate points enter the exact top-k. Cuckoo failures per query: 0.00.

## Offline, per query (modelled)

| component | time | bytes |
|---|---|---|
| GC garbling (38,479,750 ANDs), server | 19 ms | tables to client 1: 1.23 GB |
| OT correlations for GC inputs | server 4 ms, client 4 ms | 18.73 MB / client |
| silent COTs for wrap-bit OTs (17,280,000) | server 18 ms, client 18 ms | 414.07 KB / client |
| per-query table reshuffle | free (index map) | 0 |
| **offline latency (garble + OT + table transfer)** | **1.0 s** | **19.15 MB / client** |

| circuit | calls | ANDs | wrapper share |
|---|---|---|---|
| approx_topk | 1 | 1,873,200 | 79% |
| exact_topk | 1 | 36,606,550 | 79% |

## Online, per query

| category | server | each client (max) |
|---|---|---|
| gc_labels | 18.35 MB | 149.48 MB |
| gc_ot | 300.90 MB | 37.61 MB |
| gc_out | 40 B | 40 B |
| he_centroid | 110.59 KB | 110.59 KB |
| he_points | 995.33 KB | 995.33 KB |
| output | 0 B | 280 B |
| pir_dec1 | 0 B | 730.79 MB |
| pir_dec2 | 0 B | 1.10 GB |
| pir_distribute | 0 B | 61.49 MB |
| pir_query | 1.69 MB | 210.94 KB |
| pir_resp | 1.33 GB | 234.97 MB |
| query_ct | 26.54 MB | 3.32 MB |
| share_norm | 32 B | 60 B |
| wrap_ot | 54.00 MB | 6.75 MB |
| **total** | **1.73 GB** | **2.32 GB** |

Compute (online): server he_distance 5 ms, pir_expand 17 ms, pir_dim1 10.0 s, pir_dim2 573 ms, ot_send 4 ms; client 1 encrypt_query 4 ms, pir_query_encrypt 0 ms, threshold_decrypt_dist 0 ms, threshold_decrypt_pir 1.2 s, gc_evaluate 134 ms, ot_receive 4 ms.

22 flights = 11 round trips. Communication 1.9 s (rounds 1 ms, transfer 1.9 s); compute server 10.6 s, client 1 1.3 s.

**Online latency: 13.8 s.**

## Accuracy

recall@10 vs float ground truth 0.7193; 32.1% of queries >= 0.9; secure == plain emulation on 8/8 sampled queries.
