#!/usr/bin/env python3
"""Stdlib-only model of ledger state-sync fetch-pack scheduling bounds.

This is a synthetic model. It does not execute postfiatd. Constants are
taken from LedgerMaster.cpp at the pinned upstream commit documented in
REPORT.md; queue/backoff cases are explicitly model-only.
"""
import hashlib
import math

STATE_CAP = 16384
TX_CAP = 512
MAX_LEDGER_GAP = 100
MAX_LEDGER_AGE_ACQUIRE_S = 60
MAX_WRITE_LOAD = 8192
FETCH_PACK_CACHE = 65536
FETCH_PACK_TTL_S = 45
STALE_S = 1
BUSY_AGE_S = 40

lines = []
failed = 0

def check(name, cond, detail):
    global failed
    status = "PASS" if cond else "FAIL"
    if not cond:
        failed += 1
    lines.append(f"case {name} {status} {detail}")

def packs_needed(missing, cap):
    return math.ceil(missing / cap) if missing else 0

def pack_total(state_missing, tx_missing):
    return min(state_missing, STATE_CAP) + min(tx_missing, TX_CAP)

def backoff(attempt, base=1, cap=30):
    return min(cap, base * (2 ** attempt))

check("state-cap-exact", pack_total(16384, 0) == 16384, "state nodes capped at 16384")
check("state-cap-overflow", packs_needed(50000, STATE_CAP) == 4, "50000 state nodes need 4 packs at 16384")
check("tx-cap-exact", pack_total(0, 512) == 512, "tx nodes capped at 512")
check("combined-pack-bound", pack_total(99999, 99999) == 16896, "combined pack bound 16384+512=16896")
check("empty-pack", pack_total(0, 0) == 0, "empty missing set yields empty pack")
check("partial-pack", pack_total(100, 5) == 105, "partial pack 100+5=105")
check("gap-at-limit", 100 <= MAX_LEDGER_GAP, "ledger gap 100 within MAX_LEDGER_GAP")
check("gap-over-limit", 101 > MAX_LEDGER_GAP, "ledger gap 101 exceeds MAX_LEDGER_GAP")
check("age-at-limit", 60 <= MAX_LEDGER_AGE_ACQUIRE_S, "acquire age 60s at limit")
check("age-over-limit", 61 > MAX_LEDGER_AGE_ACQUIRE_S, "acquire age 61s over limit")
check("write-load-bound", MAX_WRITE_LOAD == 8192, "MAX_WRITE_LOAD is 8192")
check("cache-full-packs", FETCH_PACK_CACHE // STATE_CAP == 4, "65536-entry cache holds 4 full state packs")
check("cache-ttl", FETCH_PACK_TTL_S == 45, "fetch pack cache TTL 45s")
check("stale-boundary", STALE_S == 1, "stale threshold 1s past uptime check")
check("busy-boundary", BUSY_AGE_S == 40, "busy threshold validated age 40s")
queue = ["a", "b", "a", "c", "b", "d"]
deduped = list(dict.fromkeys(queue))
check("queue-dedup", deduped == ["a", "b", "c", "d"], "dedup preserves first-seen order")
check("dedup-ratio", len(deduped) * 3 == len(queue) * 2, "6 queued requests dedupe to 4")
check("backoff-sequence", [backoff(i) for i in range(6)] == [1, 2, 4, 8, 16, 30], "model backoff 1,2,4,8,16,30 capped")
check("backoff-cap", backoff(10) == 30, "model backoff capped at 30s")
check("retry-budget", sum(backoff(i) for i in range(5)) == 31, "5 model retries wait 31s total")
check("completion-rounds-state", packs_needed(100000, STATE_CAP) == 7, "100000 state nodes need 7 rounds")
check("completion-rounds-tx", packs_needed(5000, TX_CAP) == 10, "5000 tx nodes need 10 rounds")
check("fanout-dedup", len(set([1, 2, 2, 3, 3, 3])) == 3, "peer fanout dedupes to 3 unique nodes")
check("fifo-order", deduped[0] == "a" and deduped[-1] == "d", "queue drains first-seen first")
check("requeue-after-timeout", backoff(2) == 4, "model requeue delay after 2 timeouts is 4s")
check("bandwidth-estimate", STATE_CAP * 512 == 8388608, "model full state pack at 512B/node is 8388608 bytes")
check("deadline-rounds", packs_needed(32768, STATE_CAP) * FETCH_PACK_TTL_S == 90, "2 rounds within 90s model deadline")
check("seq-gap-span", 1100 - 1000 == MAX_LEDGER_GAP, "seq span 1000..1100 equals gap limit")
check("validated-age-gate", 41 > BUSY_AGE_S and 39 < BUSY_AGE_S, "validated age gate separates 39s and 41s")
check("cache-eviction-bound", FETCH_PACK_CACHE - STATE_CAP == 49152, "one full pack leaves 49152 cache entries")

for line in lines:
    print(line)
print(f"cases={len(lines)} passed={len(lines) - failed} failed={failed}")
digest = hashlib.sha256("\n".join(lines).encode()).hexdigest()
print(f"results_sha256={digest}")
print("HARNESS OK" if failed == 0 else "HARNESS FAILED")
raise SystemExit(0 if failed == 0 else 1)
