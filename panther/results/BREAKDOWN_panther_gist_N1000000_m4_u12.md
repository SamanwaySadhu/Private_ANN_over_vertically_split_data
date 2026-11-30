# panther_gist_N1000000_m4_u12: Panther baseline, vertically split query (rtt 0.1 ms, 10000 Mbps; server 64 cores, clients 8; n = 5 parties)

t=1000 clusters (sizes 475..1500, padded to mc=1500), u=12 retrieved, B=18 PIR buckets (186 items/bucket, 354 plaintext polys/item, dims 14x14), k'=1000 bins. 27,000 candidate points enter the exact top-k. Cuckoo failures per query: 0.00.

## Offline, per query (modelled)

| component | time | bytes |
|---|---|---|
| GC garbling (35,649,646 ANDs), server | 18 ms | tables to client 1: 1.14 GB |
| OT correlations for GC inputs | server 3 ms, client 6 ms | 27.28 MB / client |
| silent COTs for wrap-bit OTs (25,920,000) | server 27 ms, client 55 ms | 1.24 MB / client |
| per-query table reshuffle | free (index map) | 0 |
| **offline latency (garble + OT + table transfer)** | **961 ms** | **28.52 MB / client** |

| circuit | calls | ANDs | wrapper share |
|---|---|---|---|
| approx_topk | 1 | 826,896 | 52% |
| exact_topk | 1 | 34,822,750 | 67% |

## Online, per query

| category | server | each client (max) |
|---|---|---|
| gc_labels | 27.28 MB | 109.12 MB |
| gc_ot | 219.09 MB | 54.77 MB |
| gc_out | 88 B | 88 B |
| he_centroid | 55.30 KB | 55.30 KB |
| he_points | 774.14 KB | 774.14 KB |
| output | 0 B | 120 B |
| pir_dec1 | 0 B | 469.79 MB |
| pir_dec2 | 0 B | 704.69 MB |
| pir_distribute | 0 B | 78.41 MB |
| pir_query | 3.80 MB | 3.80 MB |
| pir_resp | 1.06 GB | 352.45 MB |
| query_ct | 26.54 MB | 6.64 MB |
| share_norm | 16 B | 28 B |
| wrap_ot | 81.00 MB | 20.25 MB |
| **total** | **1.42 GB** | **1.80 GB** |

Compute (online): server he_distance 8 ms, pir_expand 11 ms, pir_dim1 3.6 s, pir_dim2 377 ms, ot_send 3 ms; client 1 encrypt_query 8 ms, pir_query_encrypt 5 ms, threshold_decrypt_dist 0 ms, threshold_decrypt_pir 1.8 s, gc_evaluate 124 ms, ot_receive 6 ms.

22 flights = 11 round trips. Communication 1.4 s (rounds 1 ms, transfer 1.4 s); compute server 4.0 s, client 1 1.9 s.

**Online latency: 7.3 s.**

## Accuracy

recall@10 vs float ground truth 0.7211; 32.2% of queries >= 0.9; secure == plain emulation on 8/8 sampled queries.
