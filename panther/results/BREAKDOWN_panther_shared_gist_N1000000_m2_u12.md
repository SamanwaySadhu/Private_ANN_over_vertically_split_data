# panther_shared_gist_N1000000_m2_u12: Panther baseline, vertically split query (rtt 0.1 ms, 10000 Mbps; server 64 cores, clients 8; n = 3 parties)

t=1000 clusters (sizes 475..1500, padded to mc=1500), u=12 retrieved, B=12 PIR buckets (1000 items/bucket, 354 plaintext polys/item, dims 32x32), k'=1000 bins. 18,000 candidate points enter the exact top-k. Cuckoo failures per query: 0.00.

## Offline, per query (modelled)

| component | time | bytes |
|---|---|---|
| GC garbling (17,405,206 ANDs), server | 9 ms | tables to client 1: 556.97 MB |
| OT correlations for GC inputs | server 1 ms, client 4 ms | 18.73 MB / client |
| silent COTs for wrap-bit OTs (17,280,000) | server 18 ms, client 73 ms | 1.66 MB / client |
| per-query table reshuffle | free (index map) | 0 |
| **offline latency (garble + OT + table transfer)** | **474 ms** | **20.39 MB / client** |

| circuit | calls | ANDs | wrapper share |
|---|---|---|---|
| approx_topk | 1 | 886,656 | 55% |
| exact_topk | 1 | 16,518,550 | 54% |

## Online, per query

| category | server | each client (max) |
|---|---|---|
| gc_labels | 18.35 MB | 37.08 MB |
| gc_ot | 75.22 MB | 37.61 MB |
| gc_out | 40 B | 40 B |
| he_centroid | 27.65 KB | 27.65 KB |
| he_points | 248.83 KB | 248.83 KB |
| output | 0 B | 40 B |
| pir_dec1 | 0 B | 104.40 MB |
| pir_dec2 | 0 B | 156.60 MB |
| pir_distribute | 0 B | 34.70 MB |
| pir_query | 421.89 KB | 210.94 KB |
| pir_resp | 391.56 MB | 234.97 MB |
| query_ct | 26.54 MB | 13.27 MB |
| share_norm | 8 B | 12 B |
| wrap_ot | 54.00 MB | 27.00 MB |
| **total** | **566.38 MB** | **646.12 MB** |

Compute (online): server he_distance 5 ms, pir_expand 17 ms, pir_dim1 10.0 s, pir_dim2 575 ms, ot_send 1 ms; client 1 encrypt_query 16 ms, pir_query_encrypt 0 ms, threshold_decrypt_dist 0 ms, threshold_decrypt_pir 1.2 s, gc_evaluate 61 ms, ot_receive 4 ms.

22 flights = 11 round trips. Communication 518 ms (rounds 1 ms, transfer 517 ms); compute server 10.6 s, client 1 1.2 s.

**Online latency: 12.4 s.**

## Accuracy

recall@10 vs float ground truth 0.7193; 32.1% of queries >= 0.9; secure == plain emulation on 8/8 sampled queries.
