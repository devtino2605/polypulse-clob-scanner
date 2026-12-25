# polypulse-clob-scanner

Zero-dependency Python 3 CLI and static browser calculator for screening Polymarket CLOB liquidity reward pools that fit small maker budgets ($3 to $25 USDC).

## What `polypulse_lite.py` does

`polypulse_lite.py` queries Polymarket's public read-only `sampling-simplified-markets` endpoint (`clob.polymarket.com`) using Python's standard library (`urllib.request`, `json`) with no API keys or third-party packages required.

### Filtering & ranking logic

1. Keeps markets where `accepting_orders` is `true`, `closed` is `false`, and both binary outcome tokens are present.
2. Sums `rewards_daily_rate` across reward rate entries and filters to pools paying at least `$20/day` with positive `min_size` and `max_spread` values.
3. Takes the lower-priced outcome token (`low_p`) and keeps markets with `0.10 <= low_p <= 0.50` whose single-sided minimum capital requirement (`min_size * low_p`) is at most `$20.00`.
4. Ranks qualifying pools descending by `rank_micro_capital_pools()` capital efficiency ratio `daily_reward / max(2.0, min_size * low_p)` and exposes `quadratic_spread_weight(distance_cents, max_spread_cents)` for Polymarket's `((v - s) / v)^2` maker-score decay.

### Usage & tests

```bash
python3 polypulse_lite.py
python3 -m unittest discover -s tests -v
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

A static client-side quadratic reward estimator is published from `docs/index.html` on GitHub Pages (`https://devtino2605.github.io/polypulse-clob-scanner/`) to estimate daily share of a pool given your capital, competing Level-2 depth, and spread distance.

## Limitations & support

- `polypulse_lite.py` reads top-level token prices and reward parameters from `sampling-simplified-markets`; it does not fetch full Level-2 orderbook resting depth, compute two-sided midpoint-shift penalties, or sign/place orders.
- Bug reports and questions are tracked via GitHub Issues on `devtino2605/polypulse-clob-scanner`.

## License & optional Pro companion

`polypulse_lite.py`, `tests/test_polypulse_lite.py`, and `docs/index.html` are standalone open-source tools released under the [MIT License](LICENSE). An optional commercial companion bundle (**PolyPulse Pro**) adds a Level-2 shifted-midpoint depth scorer and local EIP-712 quoting script (not required to run this repository):

- **Instant On-Chain Checkout (Base / Polygon / Arbitrum USDC — $11.40):** [IndieForge Store](https://indieforge-store.hoaicoder0503.workers.dev)
- **Direct 1-Click PayPal USD Checkout (`hoaicalm@gmail.com` — $11.40 USD):** [Pay via PayPal](https://www.paypal.com/cgi-bin/webscr?cmd=_xclick&business=hoaicalm%40gmail.com&item_name=PolyPulse+Pro+-+Polymarket+CLOB+Depth+Scorer+%26+Quoter&amount=11.40&currency_code=USD)
