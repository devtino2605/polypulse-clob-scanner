#!/usr/bin/env python3
"""
PolyPulse Lite - Zero-dependency Polymarket CLOB liquidity-rewards scanner.
Screens live Polymarket rewarded binary markets for pools accessible with $3-$25 USDC.
"""
import json
import urllib.request

SAMPLING_ENDPOINT = "https://clob.polymarket.com/sampling-simplified-markets"


def quadratic_spread_weight(distance_cents: float, max_spread_cents: float) -> float:
    """Polymarket quadratic maker-reward decay weight ((v - s) / v)^2 for 0 <= s < v."""
    if max_spread_cents <= 0 or distance_cents < 0 or distance_cents >= max_spread_cents:
        return 0.0
    ratio = (max_spread_cents - distance_cents) / max_spread_cents
    return ratio * ratio


def rank_micro_capital_pools(
    markets: list[dict],
    min_daily_reward: float = 20.0,
    max_one_side_usd: float = 20.0,
) -> list[dict]:
    """Filter and rank active binary CLOB markets by daily reward per minimum 1-sided USD."""
    rows = []
    for m in markets:
        if not m.get("accepting_orders") or m.get("closed"):
            continue
        rewards = m.get("rewards") or {}
        daily = sum(float(x.get("rewards_daily_rate", 0) or 0) for x in (rewards.get("rates") or []))
        min_size = float(rewards.get("min_size") or 0)
        max_spread = float(rewards.get("max_spread") or 0)
        tokens = m.get("tokens") or []
        if daily < min_daily_reward or min_size <= 0 or max_spread <= 0 or len(tokens) != 2:
            continue
        p0 = float(tokens[0].get("price") if tokens[0].get("price") is not None else 0.5)
        p1 = float(tokens[1].get("price") if tokens[1].get("price") is not None else 0.5)
        low_p = min(p0, p1)
        one_side_min = min_size * low_p
        if 0.10 <= low_p <= 0.50 and one_side_min <= max_one_side_usd:
            score = daily / max(2.0, one_side_min)
            rows.append(
                {
                    "score": round(score, 4),
                    "daily_reward_usd": daily,
                    "min_size_shares": min_size,
                    "max_spread_cents": max_spread,
                    "low_outcome_price": round(low_p, 4),
                    "one_side_min_usd": round(one_side_min, 2),
                    "condition_id": str(m.get("condition_id") or ""),
                }
            )
    rows.sort(key=lambda r: (r["score"], r["daily_reward_usd"]), reverse=True)
    return rows


def fetch_sampling_markets(timeout: int = 15) -> list[dict]:
    req = urllib.request.Request(
        SAMPLING_ENDPOINT,
        headers={"User-Agent": "PolyPulseLite/1.1", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return payload.get("data") or []


def main() -> None:
    rows = rank_micro_capital_pools(fetch_sampling_markets())
    print(f"Found {len(rows)} micro-capital Polymarket reward pools (<= $20 1-side min):")
    for r in rows[:12]:
        cid_short = r["condition_id"][:18]
        print(
            f"  Pool=${r['daily_reward_usd']:6.1f}/day | min_size={r['min_size_shares']:3.0f} sh | "
            f"max_spread={r['max_spread_cents']:4.1f}c | 1-side_min=${r['one_side_min_usd']:5.2f} | cid={cid_short}..."
        )


if __name__ == "__main__":
    main()
