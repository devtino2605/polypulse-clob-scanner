# polypulse-clob-scanner

Small stdlib-only Python CLI for finding Polymarket CLOB liquidity-reward pools that fit small bankrolls (`$3` to `$25` USDC on Polygon) under the post-Nov-2026 maker reward rules (0% maker fee, daily midnight UTC `pUSD` payouts).

## Usage

```bash
python polypulse_lite.py
```

## Pro SDK

A fuller version with L2 competing-depth scoring, shifted-midpoint checks, a velocity cancel guard, and a `py-clob-client` EIP-712 maker runner is available alongside the live pool feed at https://indieforge-store.hoaicoder0503.workers.dev.

## License

MIT
