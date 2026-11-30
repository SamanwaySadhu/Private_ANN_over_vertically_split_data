# panther_shared_gist_N1000000_m4_u12: Panther baseline, vertically split query (rtt 0.1 ms, 10000 Mbps; server 64 cores, clients 8; n = 5 parties)

t=1000 clusters (sizes 475..1500, padded to mc=1500), u=12 retrieved, B=12 PIR buckets (1000 items/bucket, 354 plaintext polys/item, dims 32x32), k'=1000 bins. 18,000 candidate points enter the exact top-k. Cuckoo failures per query: 0.00.

## Offline, per query (modelled)

| component | time | bytes |
|---|---|---|
| GC garbling (24,430,054 ANDs), server | 12 ms | tables to client 1: 781.76 MB |
| OT correlations for GC inputs | server 2 ms, client 4 ms | 18.73 MB / client |
| silent COTs for wrap-bit OTs (17,280,000) | server 18 ms, client 36 ms | 828.14 KB / client |
| per-query table reshuffle | free (index map) | 0 |
| **offline latency (garble + OT + table transfer)** | **658 ms** | **19.56 MB / client** |

| circuit | calls | ANDs | wrapper share |
|---|---|---|---|
| approx_topk | 1 | 1,215,504 | 67% |
| exact_topk | 1 | 23,214,550 | 67% |

## Online, per query

| category | server | each client (max) |
|---|---|---|
| gc_labels | 18.35 MB | 74.55 MB |
| gc_ot | 150.45 MB | 37.61 MB |
| gc_out | 40 B | 40 B |
| he_centroid | 55.30 KB | 55.30 KB |
| he_points | 497.66 KB | 497.66 KB |
| output | 0 B | 120 B |
| pir_dec1 | 0 B | 313.20 MB |
| pir_dec2 | 0 B | 469.79 MB |
| pir_distribute | 0 B | 52.27 MB |
| pir_query | 843.78 KB | 210.94 KB |
| pir_resp | 704.76 MB | 234.97 MB |
| query_ct | 26.54 MB | 6.64 MB |
| share_norm | 16 B | 28 B |
| wrap_ot | 54.00 MB | 13.50 MB |
| **total** | **955.50 MB** | **1.20 GB** |

Compute (online): server he_distance 5 ms, pir_expand 17 ms, pir_dim1 10.0 s, pir_dim2 574 ms, ot_send 2 ms; client 1 encrypt_query 8 ms, pir_query_encrypt 0 ms, threshold_decrypt_dist 0 ms, threshold_decrypt_pir 1.2 s, gc_evaluate 85 ms, ot_receive 4 ms.

22 flights = 11 round trips. Communication 964 ms (rounds 1 ms, transfer 963 ms); compute server 10.6 s, client 1 1.3 s.

**Online latency: 12.9 s.**

## Accuracy

recall@10 vs float ground truth 0.7193; 32.1% of queries >= 0.9; secure == plain emulation on 8/8 sampled queries.
