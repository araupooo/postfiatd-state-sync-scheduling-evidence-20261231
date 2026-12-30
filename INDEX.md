# Index

| Claim | Harness case | Pinned source |
|---|---|---|
| State pack cap 16384 | state-cap-exact, state-cap-overflow | LedgerMaster.cpp makeFetchPack populate limit |
| Tx pack cap 512 | tx-cap-exact | LedgerMaster.cpp makeFetchPack populate limit |
| Combined bound 16896 | combined-pack-bound | LedgerMaster.cpp makeFetchPack |
| Gap limit 100 | gap-at-limit, gap-over-limit, seq-gap-span | LedgerMaster.cpp:64 |
| Acquire age 60s | age-at-limit, age-over-limit | LedgerMaster.cpp:66 |
| Write load 8192 | write-load-bound | LedgerMaster.cpp:68 |
| Cache 65536 / TTL 45s | cache-full-packs, cache-ttl, cache-eviction-bound | LedgerMaster.cpp:114-117 |
| Stale guard 1s | stale-boundary | LedgerMaster.cpp:2127 |
| Busy gate 40s | busy-boundary, validated-age-gate | LedgerMaster.cpp:2133 |
| Completion rounds | completion-rounds-state, completion-rounds-tx | model ceiling division |
| Queue dedup/order | queue-dedup, dedup-ratio, fifo-order, fanout-dedup | model only |
| Retry backoff cap 30s | backoff-sequence, backoff-cap, retry-budget, requeue-after-timeout | model only |
| Bandwidth/deadline estimates | bandwidth-estimate, deadline-rounds | model only |

Upstream pin: `0085a1ff885d6a446369cf73a4430f75af22be55`. Full citations in `REPORT.md`. Logs in `logs/`, hashes in `MANIFEST.sha256`.
