# LongTail Sentinel

**A Solana-ecosystem monitoring & research agent** — built for the
**Long Tail: AI Agents with CoinGecko Data** track of the Superteam × CoinGecko
Long Tail hackathon on Solana (build window 1–15 Dec 2026).

LongTail Sentinel watches a curated list of Solana-ecosystem tokens, applies
transparent alert rules to live market data, scans trending Solana DEX pools,
and writes a grounded research brief in Markdown. Every number in the brief is
copied from a CoinGecko API response, and the brief lists the exact API calls
it came from — no invented figures, which is exactly what this track's judges
ask for ("does it act reliably on its own, and are its answers grounded in
data?").

![Terminal run](screenshots/terminal-run.png)

![Live run, 6 Dec 2026](screenshots/terminal-run-2.png)

![Rendered research brief](screenshots/brief-render.png)

*Terminal captures of live runs: `screenshots/terminal-run.txt` and
`screenshots/terminal-run-2.txt`. The third image is `reports/latest.md`
rendered — the full brief the agent wrote from live CoinGecko data
(Solana mainnet slot 478068173, JTO 7-day alert fired).
Sample live output: `reports/latest.md`.*

## What it does

Sense → decide → report, on a loop or on demand:

1. **Sense** — pulls live prices / market cap / volume / 1h·24h·7d changes for
   15 Solana-ecosystem tokens from the CoinGecko API, trending Solana pools
   from GeckoTerminal (CoinGecko's onchain product), and the current Solana
   mainnet slot from the public Solana JSON-RPC.
2. **Decide** — deterministic, auditable alert rules:
   |24h move| ≥ 10%, |1h move| ≥ 5%, 24h volume ≥ 0.5× market cap,
   |7d move| ≥ 25%. Thresholds are constants at the top of `agent.py`.
3. **Report** — writes `reports/brief-<timestamp>.md` (and `reports/latest.md`)
   with an alerts section, a watchlist table, trending pools, and a
   provenance section listing every API call made.

The agent does not trade and never touches a wallet. Research, monitoring and
reporting agents are explicitly welcome in this track (listing FAQ).

## Setup

Requirements: Python 3.10+ (standard library only — nothing to install).

```bash
git clone <this repo>
cd longtail-hackathon
python3 agent.py --once            # one live scan, writes reports/latest.md
python3 agent.py --once --offline  # same, using bundled sample_data.json
python3 agent.py --watch 900       # autonomous loop: rescan every 15 minutes
```

No API key is required: the agent uses CoinGecko's keyless public API
(≈5–30 calls/min per IP — fine for one scan every few minutes; a 429 is
handled with a clear message). For higher limits, copy `.env.example` to
`.env` and add either a free Demo key or the hackathon's complimentary
Analyst key — the client switches endpoints/headers automatically.

## How CoinGecko API is used

CoinGecko data is the core of the product:

| Endpoint | Used for |
|---|---|
| `GET api.coingecko.com/api/v3/coins/markets?ids=<watchlist>&price_change_percentage=1h,24h,7d` | price, market cap, volume and changes that drive every alert and table row |
| `GET api.geckoterminal.com/api/v2/networks/solana/trending_pools` (GeckoTerminal = CoinGecko onchain) | trending Solana DEX pools: reserves, 24h volume, 24h change |
| *(optional, with Analyst key)* `/onchain/...` pro endpoints | upgrade path noted in the listing; not required to run |

Attribution: every report ends with "Market & onchain data powered by
CoinGecko API / GeckoTerminal", per the CoinGecko attribution guide.

## How Solana is used

- The watchlist is Solana-ecosystem tokens, identified by their Solana mint
  addresses (see `SOLANA_MINTS` in `agent.py`, e.g. SOL
  `So11111111111111111111111111111111111111112`, BONK
  `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`).
- Pool data is **Solana onchain data** via GeckoTerminal's `solana` network
  endpoints.
- Each scan reads live Solana mainnet state (current slot via the public
  Solana JSON-RPC `getSlot`) and stamps it into the brief, anchoring the
  report to a point in chain time. Read-only: no wallet connection or
  signing is needed for a monitoring agent.

## What was built during the hackathon

Everything in this repo was built from scratch during the hackathon build
window (first working version 6 Dec 2026): the CoinGecko/GeckoTerminal
client, the alert rules, the brief generator, the Solana RPC stamping, the
offline sample mode, and this README/demo kit.

## Demo

See `DEMO.md` for the ≤3-minute demo video script (shot list + narration),
or just run `python3 agent.py --once` and open `reports/latest.md`.

## Roadmap (post-hackathon)

- Swap in the Analyst key and add `/onchain` top-holder & security data for
  a due-diligence memo mode (track idea #1).
- Telegram/Discord alert push in `--watch` mode.
- Optional LLM summary layer on top of the grounded numbers (numbers stay
  rule-generated and traceable).

## Disclaimer

Research tool only — not financial advice. Data by CoinGecko API.
