# polypulse-clob-scanner

Zero-dependency Python 3 CLI and static browser calculator for screening Polymarket CLOB liquidity reward pools that fit small maker budgets ($3 to $25 USDC).

## What `polypulse_lite.py` does

`polypulse_lite.py` queries Polymarket's public read-only `sampling-simplified-markets` endpoint (`clob.polymarket.com`) using Python's standard library (`urllib.request`, `json`) with no API keys or third-party packages required.

### Filtering & ranking logic

1. Keeps markets where `accepting_orders` is `true`, `closed` is `false`, and both binary outcome tokens are present.
2. Sums `rewards_daily_rate` across reward rate entries and filters to pools paying at least `$20/day` with valid `min_size` and `max_spread` values.
3. Takes the lower-priced outcome token (`low_p`) and keeps markets with `0.10 <= low_p <= 0.50` whose single-sided minimum capital requirement (`min_size * low_p`) is at most `$20.00`.
4. Ranks qualifying pools descending by capital efficiency ratio `daily_reward / max(2.0, min_size * low_p)` and prints the top 12 rows.

### Usage

```bash
python3 polypulse_lite.py
```

### Example output

```text
Found 18 micro-capital Polymarket reward pools (<= $20 1-side min):
  Pool=$  35.0/day | min_size= 20 sh | max_spread= 6.5c | 1-side_min=$ 6.54 | cid=0xd86535990b780901...
  Pool=$  56.0/day | min_size= 20 sh | max_spread= 6.5c | 1-side_min=$ 7.40 | cid=0x2f2c1c9fb95be15c...
  Pool=$  30.0/day | min_size= 20 sh | max_spread= 4.5c | 1-side_min=$ 2.04 | cid=0x713ab27f31c1d808...
```

Each line reports:
- `Pool`: total daily USDC reward rate for the market.
- `min_size`: minimum resting order size in shares required to qualify for liquidity rewards.
- `max_spread`: maximum distance from the midpoint (in cents) that still earns reward score.
- `1-side_min`: estimated USD needed to post a qualifying one-sided order at `low_p`.
- `cid`: Polymarket `condition_id` prefix for looking up the orderbook.

## Browser calculator

A static client-side reward estimator is published from `docs/index.html` on GitHub Pages (linked in the repository sidebar) to estimate daily share of a pool given your capital, competing Level-2 depth, and spread distance.

## License & optional Pro bundle

`polypulse_lite.py` and the static calculator are released under the [MIT License](LICENSE). A separate commercial bundle (PolyPulse Pro, $9.90 USDC) is available on IndieForge with a Level-2 shifted-midpoint scorer and local EIP-712 quoting script.
