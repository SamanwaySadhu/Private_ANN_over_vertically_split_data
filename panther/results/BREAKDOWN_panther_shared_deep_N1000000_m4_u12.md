# panther_shared_deep_N1000000_m4_u12: Panther baseline, vertically split query (rtt 0.1 ms, 10000 Mbps; server 64 cores, clients 8; n = 5 parties)

t=1000 clusters (sizes 503..1500, padded to mc=1500), u=12 retrieved, B=12 PIR buckets (1000 items/bucket, 37 plaintext polys/item, dims 32x32), k'=1000 bins. 18,000 candidate points enter the exact top-k. Cuckoo failures per query: 0.00.

## Offline, per query (modelled)

| component | time | bytes |
|---|---|---|
| GC garbling (23,777,770 ANDs), server | 12 ms | tables to client 1: 760.89 MB |
| OT correlations for GC inputs | server 2 ms, client 4 ms | 18.73 MB / client |
| silent COTs for wrap-bit OTs (1,728,000) | server 2 ms, client 4 ms | 82.81 KB / client |
| per-query table reshuffle | free (index map) | 0 |
| **offline latency (garble + OT + table transfer)** | **624 ms** | **18.82 MB / client** |

| circuit | calls | ANDs | wrapper share |
|---|---|---|---|
| approx_topk | 1 | 1,178,670 | 69% |
| exact_topk | 1 | 22,599,100 | 69% |

## Online, per query

| category | server | each client (max) |
|---|---|---|
| gc_labels | 18.35 MB | 74.55 MB |
| gc_ot | 150.45 MB | 37.61 MB |
| gc_out | 40 B | 40 B |
| he_centroid | 55.30 KB | 55.30 KB |
| he_points | 497.66 KB | 497.66 KB |
| output | 0 B | 120 B |
| pir_dec1 | 0 B | 32.74 MB |
| pir_dec2 | 0 B | 49.10 MB |
| pir_distribute | 0 B | 5.62 MB |
| pir_query | 843.78 KB | 210.94 KB |
| pir_resp | 73.66 MB | 24.56 MB |
| query_ct | 2.65 MB | 663.55 KB |
| share_norm | 16 B | 28 B |
| wrap_ot | 5.40 MB | 1.35 MB |
| **total** | **251.91 MB** | **226.95 MB** |

Compute (online): server he_distance 1 ms, pir_expand 17 ms, pir_dim1 1.0 s, pir_dim2 60 ms, ot_send 2 ms; client 1 encrypt_query 1 ms, pir_query_encrypt 0 ms, threshold_decrypt_dist 0 ms, threshold_decrypt_pir 124 ms, gc_evaluate 83 ms, ot_receive 4 ms.

22 flights = 11 round trips. Communication 203 ms (rounds 1 ms, transfer 202 ms); compute server 1.1 s, client 1 212 ms.

**Online latency: 1.5 s.**

## Accuracy

recall@10 vs float ground truth 0.9014; 77.2% of queries >= 0.9; secure == plain emulation on 8/8 sampled queries.
