# Demo video — production pack (everything pre-built except record + upload)

Target: 2:30, hard limit 3:00 (listing maximum). Shot list: `DEMO.md`.
Run-sheet: `record-demo.sh` performs the on-screen command sequence with
narration-length pauses — start the recorder, run the script, read the
narration below over it.

## Final narration script (read verbatim, ~2:30 at a calm pace)

**0:00–0:20** — "LongTail Sentinel is a monitoring agent for the Solana
ecosystem. It watches fifteen Solana tokens with live CoinGecko data and
writes research briefs where every number is traceable to an API call."

**0:20–0:50** — "One command. No API key needed — it uses CoinGecko's
keyless public API, GeckoTerminal for Solana pools, and reads the live
Solana slot from the public RPC."

**0:50–1:30** — "Here's the brief. This scan fired an alert: JTO is down
about thirty percent in seven days, past our twenty-five percent trend
threshold. Every alert shows the rule that fired — nothing is invented,
nothing is vibes-based."

**1:30–2:00** — "It also scans trending Solana DEX pools, and the
provenance section lists the exact API calls behind every figure. Judges
can re-run them."

**2:00–2:30** — "In watch mode it rescans autonomously every fifteen
minutes. Built from scratch for the Long Tail AI Agents track. Data
powered by CoinGecko API."

> Note: the alert token/figure in the 0:50 line comes from the verified
> 6 Dec run (JTO −29.75% / 7d). If the recording-day run fires a different
> alert, read that token and figure instead — the script's structure stays
> the same. If no alert fires, say: "No rule fired this scan — the brief
> still lists the full watchlist and pools, with provenance."

## Command sequence (what record-demo.sh runs)

1. Title card (repo name + track) — 20s pause
2. `python3 agent.py --once` — live scan — 30s pause
3. `sed -n '1,32p' reports/latest.md` — alerts + watchlist — 40s pause
4. `sed -n '33,60p' reports/latest.md` — pools + provenance — 30s pause
5. `python3 agent.py --watch 900` (10s preview via timeout) + end card — 20s pause

## What is already done (no account needed)

- [x] Shot list + timings (DEMO.md)
- [x] Narration final draft (above), incl. the no-alert fallback line
- [x] Runnable run-sheet with pauses (record-demo.sh, tested end-to-end)
- [x] End-card text (printed by the run-sheet)
- [x] Still screenshots for the listing (screenshots/, referenced in README)

## What MUST happen under YIYI's accounts

1. **Recording itself** — can be recorded on any machine with OBS/Loom
   (the repo runs anywhere, keyless), but simplest on YIYI's own computer
   after the repo is published to his GitHub, so the footage shows his repo.
2. **Upload** — must be under YIYI's account: YouTube (unlisted is fine),
   Loom, or an X post; the link must be viewable by anyone. This needs his
   YouTube/Loom/X login — X registration is already in progress.
3. **Paste the video URL** into the Earn submission (see SUBMISSION.md,
   `[ACCOUNT]` fields) — happens together with the formal submission.
