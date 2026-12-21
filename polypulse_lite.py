#!/usr/bin/env python3
"""
PolyPulse Lite — Free Open-Source Polymarket CLOB Liquidity-Rewards Micro-Capital Scanner
Scans all 1,000+ live Polymarket rewarded markets for pools accessible with $3-$25 USDC.
Full Shifted-Midpoint Optimizer, Adverse-Selection Velocity Shield & EIP-712 Auto-Maker SDK:
-> https://indieforge-store.hoaicoder0503.workers.dev/#polypulse
"""
import json
import urllib.request

def main():
    req = urllib.request.Request(
        "https://clob.polymarket.com/sampling-simplified-markets",
        headers={"User-Agent": "PolyPulseLite/1.0", "Accept": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8")).get("data", [])

    rows = []
    for m in data:
        if not m.get("accepting_orders") or m.get("closed"):
            continue
        r = m.get("rewards") or {}
        daily = sum(float(x.get("rewards_daily_rate", 0)) for x in (r.get("rates") or []))
        ms = float(r.get("min_size") or 0)
        max_s = float(r.get("max_spread") or 0)
        toks = m.get("tokens") or []
        if daily < 20 or ms <= 0 or max_s <= 0 or len(toks) != 2:
            continue
        low_p = min(float(toks[0].get("price") or 0.5), float(toks[1].get("price") or 0.5))
        if 0.10 <= low_p <= 0.50 and ms * low_p <= 20.0:
            rows.append((daily / max(2.0, ms * low_p), daily, ms, max_s, round(ms * low_p, 2), m.get("condition_id")))

    rows.sort(reverse=True)
    print(f"Found {len(rows)} micro-capital Polymarket reward pools (<= $20 1-side min):")
    for _, daily, ms, max_s, cap1, cid in rows[:12]:
        print(f"  Pool=${daily:6.1f}/day | min_size={ms:3.0f} sh | max_spread={max_s:4.1f}c | 1-side_min=${cap1:5.2f} | cid={cid[:18]}...")
    print("\nUpgrade to PolyPulse Pro (Level-2 Shifted-Midpoint Scorer + Adverse-Selection Shield + EIP-712 Maker):")
    print("-> https://indieforge-store.hoaicoder0503.workers.dev/#polypulse")

if __name__ == "__main__":
    main()
