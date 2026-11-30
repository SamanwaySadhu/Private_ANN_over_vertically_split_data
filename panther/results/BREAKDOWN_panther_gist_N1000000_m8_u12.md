# panther_gist_N1000000_m8_u12: Panther baseline, vertically split query (rtt 0.1 ms, 10000 Mbps; server 64 cores, clients 8; n = 9 parties)

t=1000 clusters (sizes 475..1500, padded to mc=1500), u=12 retrieved, B=18 PIR buckets (186 items/bucket, 354 plaintext polys/item, dims 14x14), k'=1000 bins. 27,000 candidate points enter the exact top-k. Cuckoo failures per query: 0.00.

## Offline, per query (modelled)

| component | time | bytes |
|---|---|---|
| GC garbling (56,109,646 ANDs), server | 28 ms | tables to client 1: 1.80 GB |
| OT correlations for GC inputs | server 6 ms, client 6 ms | 27.28 MB / client |
| silent COTs for wrap-bit OTs (25,920,000) | server 27 ms, client 27 ms | 621.11 KB / client |
| per-query table reshuffle | free (index map) | 0 |
| **offline latency (garble + OT + table transfer)** | **1.5 s** | **27.90 MB / client** |

| circuit | calls | ANDs | wrapper share |
|---|---|---|---|
| approx_topk | 1 | 1,198,896 | 67% |
| exact_topk | 1 | 54,910,750 | 79% |

## Online, per query

| category | server | each client (max) |
|---|---|---|
| gc_labels | 27.28 MB | 218.24 MB |
| gc_ot | 438.19 MB | 54.77 MB |
| gc_out | 88 B | 88 B |
| he_centroid | 110.59 KB | 110.59 KB |
| he_points | 1.55 MB | 1.55 MB |
| output | 0 B | 280 B |
| pir_dec1 | 0 B | 1.10 GB |
| pir_dec2 | 0 B | 1.64 GB |
| pir_distribute | 0 B | 92.23 MB |
| pir_query | 3.80 MB | 3.80 MB |
| pir_resp | 2.00 GB | 352.45 MB |
| query_ct | 26.54 MB | 3.32 MB |
| share_norm | 32 B | 60 B |
| wrap_ot | 81.00 MB | 10.12 MB |
| **total** | **2.58 GB** | **3.48 GB** |

Compute (online): server he_distance 8 ms, pir_expand 11 ms, pir_dim1 3.6 s, pir_dim2 376 ms, ot_send 6 ms; client 1 encrypt_query 4 ms, pir_query_encrypt 5 ms, threshold_decrypt_dist 0 ms, threshold_decrypt_pir 1.8 s, gc_evaluate 195 ms, ot_receive 6 ms.

22 flights = 11 round trips. Communication 2.8 s (rounds 1 ms, transfer 2.8 s); compute server 4.0 s, client 1 2.0 s.

**Online latency: 8.7 s.**

## Accuracy

recall@10 vs float ground truth 0.7211; 32.2% of queries >= 0.9; secure == plain emulation on 8/8 sampled queries.
