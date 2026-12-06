# Demo video script (≤ 3 minutes — the listing's maximum)

Record with any screen recorder (OBS / Loom). Terminal font ≥ 16pt.
Target: 2:30. The video must be viewable by anyone with the link
(YouTube unlisted, Loom, or an X post).

| Time | Shot | Narration |
|---|---|---|
| 0:00–0:20 | README top on screen | "LongTail Sentinel is a monitoring agent for the Solana ecosystem. It watches 15 Solana tokens with live CoinGecko data and writes research briefs where every number is traceable to an API call." |
| 0:20–0:50 | Terminal: `python3 agent.py --once` running | "One command. No API key needed — it uses CoinGecko's keyless public API, GeckoTerminal for Solana pools, and reads the live Solana slot from the public RPC." |
| 0:50–1:30 | Open `reports/latest.md`, scroll the alerts + watchlist table | "Here's the brief. This scan fired an alert: JTO is down ~30% in 7 days, past our 25% trend threshold. Every alert shows the rule that fired — nothing is invented or vibes-based." |
| 1:30–2:00 | Scroll to Trending Pools + Provenance sections | "It also scans trending Solana DEX pools, and the provenance section lists the exact API calls behind every figure. Judges can re-run them." |
| 2:00–2:30 | Terminal: `python3 agent.py --watch 900` starting; end card | "In watch mode it rescans autonomously every 15 minutes. Built from scratch for the Long Tail AI Agents track. Data powered by CoinGecko API." |

## Still screenshots (already in repo — requirement satisfied)

- `screenshots/terminal-run.png` — rendered summary of the verified live run
  on 2026-12-06 (SOL $58.65, Solana slot 478067262, JTO alert fired).
- `screenshots/terminal-run.txt` — raw terminal capture of a live run.
- `screenshots/terminal-run-2.png` / `terminal-run-2.txt` — a second live run
  on 2026-12-06 05:44 UTC (Solana slot 478068173, sanitized relative paths).
- `screenshots/brief-render.png` — `reports/latest.md` rendered as a document:
  alert banner, full watchlist table, trending pools, CoinGecko attribution.
- `reports/latest.md` — the full live brief those runs produced.

The submission's "2–4 screenshots or GIFs" README requirement is already met
by the images above (all referenced from `README.md`); no further captures
are needed after the repo is published. Optionally re-shoot the brief in
GitHub's own Markdown view for a more native look — not required.
