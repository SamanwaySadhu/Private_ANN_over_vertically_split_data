# panther_gist_N1000000_m2_u12: Panther baseline, vertically split query (rtt 0.1 ms, 10000 Mbps; server 64 cores, clients 8; n = 3 parties)

t=1000 clusters (sizes 475..1500, padded to mc=1500), u=12 retrieved, B=18 PIR buckets (186 items/bucket, 354 plaintext polys/item, dims 14x14), k'=1000 bins. 27,000 candidate points enter the exact top-k. Cuckoo failures per query: 0.00.

## Offline, per query (modelled)

| component | time | bytes |
|---|---|---|
| GC garbling (25,419,646 ANDs), server | 13 ms | tables to client 1: 813.43 MB |
| OT correlations for GC inputs | server 2 ms, client 6 ms | 27.28 MB / client |
| silent COTs for wrap-bit OTs (25,920,000) | server 27 ms, client 109 ms | 2.48 MB / client |
| per-query table reshuffle | free (index map) | 0 |
| **offline latency (garble + OT + table transfer)** | **692 ms** | **29.76 MB / client** |

| circuit | calls | ANDs | wrapper share |
|---|---|---|---|
| approx_topk | 1 | 640,896 | 39% |
| exact_topk | 1 | 24,778,750 | 54% |

## Online, per query

| category | server | each client (max) |
|---|---|---|
| gc_labels | 27.28 MB | 54.56 MB |
| gc_ot | 109.55 MB | 54.77 MB |
| gc_out | 88 B | 88 B |
| he_centroid | 27.65 KB | 27.65 KB |
| he_points | 387.07 KB | 387.07 KB |
| output | 0 B | 40 B |
| pir_dec1 | 0 B | 156.60 MB |
| pir_dec2 | 0 B | 234.90 MB |
| pir_distribute | 0 B | 52.06 MB |
| pir_query | 3.80 MB | 3.80 MB |
| pir_resp | 587.35 MB | 352.45 MB |
| query_ct | 26.54 MB | 13.27 MB |
| share_norm | 8 B | 12 B |
| wrap_ot | 81.00 MB | 40.50 MB |
| **total** | **835.93 MB** | **963.32 MB** |

Compute (online): server he_distance 8 ms, pir_expand 11 ms, pir_dim1 3.6 s, pir_dim2 377 ms, ot_send 2 ms; client 1 encrypt_query 16 ms, pir_query_encrypt 5 ms, threshold_decrypt_dist 0 ms, threshold_decrypt_pir 1.7 s, gc_evaluate 88 ms, ot_receive 6 ms.

22 flights = 11 round trips. Communication 772 ms (rounds 1 ms, transfer 771 ms); compute server 4.0 s, client 1 1.8 s.

**Online latency: 6.6 s.**

## Accuracy

recall@10 vs float ground truth 0.7211; 32.2% of queries >= 0.9; secure == plain emulation on 8/8 sampled queries.
