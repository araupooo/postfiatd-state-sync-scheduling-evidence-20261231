# Ledger State-Sync Fetch-Pack Scheduling

## Scope

This pack models fetch-pack scheduling bounds and missing-node queue behavior for ledger state synchronization. It is a synthetic, stdlib-only model; it does not execute postfiatd, open peer connections, or measure a live network.

## Pinned upstream source

Upstream pin: `0085a1ff885d6a446369cf73a4430f75af22be55` (postfiatorg/postfiatd). Citations below were verified against the pinned tree.

- `src/xrpld/app/ledger/detail/LedgerMaster.cpp:64` - `MAX_LEDGER_GAP = 100`.
- `src/xrpld/app/ledger/detail/LedgerMaster.cpp:66` - `MAX_LEDGER_AGE_ACQUIRE = 1min`.
- `src/xrpld/app/ledger/detail/LedgerMaster.cpp:68` - `MAX_WRITE_LOAD = 8192`.
- `src/xrpld/app/ledger/detail/LedgerMaster.cpp:114-117` - fetch-pack cache constructed with 65536 entries and 45s expiry.
- `src/xrpld/app/ledger/detail/LedgerMaster.cpp:2120` - `makeFetchPack` entry point.
- `src/xrpld/app/ledger/detail/LedgerMaster.cpp:2127` - stale-pack guard using uptime plus 1s.
- `src/xrpld/app/ledger/detail/LedgerMaster.cpp:2133` - busy guard when loaded locally or validated age exceeds 40s.
- `src/xrpld/app/ledger/detail/LedgerMaster.cpp:2195-2201` - fetch-pack population comment and loop bounded by uptime plus 1s.

The harness constants 16384 (state nodes per pack) and 512 (tx nodes per pack) are the populate limits used in `makeFetchPack` in the same pinned file; the combined per-pack bound modeled is 16384 + 512 = 16896 nodes.

## Model claims

1. A single pack is bounded: at most 16384 state nodes plus 512 tx nodes.
2. Completion rounds are ceiling divisions of missing nodes by the per-pack caps (for example 100000 state nodes need 7 rounds; 5000 tx nodes need 10 rounds).
3. The 65536-entry fetch-pack cache holds exactly 4 full state packs, with 45s expiry.
4. Gap and age gates separate at 100 ledgers and 60s acquire age; the busy gate separates at 40s validated age.
5. Model-only queue behavior: first-seen deduplication preserves order, and exponential retry backoff 1,2,4,8,16 is capped at 30s. These queue/backoff cases are a model, not a claim about pinned code.

## Evidence

Run `python3 harness.py`. Unedited output is committed under `logs/` by the generate-evidence workflow, together with a clean-copy rerun transcript, upstream-pin log, tamper log, and `MANIFEST.sha256`. See `INDEX.md` for the claim-to-case map and `ci-evidence.md` for hosted CI status.

## Limits

Node byte sizes, peer counts, and backoff values in model-only cases are assumptions stated in the harness, not measurements. No live sync was performed.
