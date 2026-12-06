#!/usr/bin/env python3
"""
LongTail Sentinel — an AI Agents track prototype for the
Superteam x CoinGecko "Long Tail" hackathon (Solana).

What it does
------------
Monitors a watchlist of Solana-ecosystem tokens using ONLY live
CoinGecko API data (keyless public API by default; an optional free
Demo / hackathon Analyst key raises the limits). For every token it:

  * pulls price, market cap, 24h volume, 1h/24h/7d changes
    (/coins/markets, category + explicit watchlist ids)
  * pulls trending Solana DEX pools from GeckoTerminal
    (CoinGecko's onchain product, public keyless endpoint)
  * reads live Solana chain state (current slot) from the public
    Solana JSON-RPC — no wallet, no signing, read-only
  * applies transparent, deterministic alert rules (no invented
    numbers: every figure in the report is copied from an API
    response and the report cites endpoint + fetch time)
  * writes a Markdown research brief with alerts

No LLM is required: the "agent" loop is sense -> decide -> report,
with rules a judge can audit line by line. An LLM summariser can be
plugged in later; the grounded numbers layer stays identical.

Usage
-----
  python3 agent.py --once                 # one live scan + report
  python3 agent.py --once --offline       # run on bundled sample data
  python3 agent.py --watch 900            # rescan every 900 seconds
  python3 agent.py --once --top 15        # watchlist size for category scan

Data: CoinGecko API (https://www.coingecko.com/en/api)
      GeckoTerminal API (CoinGecko onchain data)
Not financial advice.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CG_BASE = "https://api.coingecko.com/api/v3"
GT_BASE = "https://api.geckoterminal.com/api/v2"
SOLANA_RPC = "https://api.mainnet-beta.solana.com"

# Solana-native / Solana-ecosystem CoinGecko ids (mint addresses for the
# headline tokens are kept for the README's Solana section).
WATCHLIST = [
    "solana", "jupiter-exchange-solana", "raydium", "orca",
    "marinade-staked-sol", "jito-governance-token", "pyth-network",
    "bonk", "dogwifcoin", "helium", "render-token", "drift-protocol",
    "kamino", "tensor", "parcl",
]

SOLANA_MINTS = {
    "solana": "So11111111111111111111111111111111111111112",
    "usd-coin": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
    "jupiter-exchange-solana": "JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN",
    "bonk": "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263",
    "dogwifcoin": "EKpQGSJtjMFqKZ9KQanSqYXRcF8fBopzLHYxdM65zcjm",
    "pyth-network": "HZ1JovNiVvGrGNiiYvEozEVgZ58xaU3RKwX8eACQBCt3",
}

# Alert thresholds (deliberately simple and auditable)
ALERT_24H_PCT = 10.0      # |24h change| >= 10%  -> price alert
ALERT_1H_PCT = 5.0        # |1h change|  >= 5%   -> momentum alert
ALERT_VOL_MCAP = 0.50     # 24h volume / mcap >= 0.5 -> unusual turnover
ALERT_7D_PCT = 25.0       # |7d change|  >= 25%  -> trend alert


def _get_json(url: str, headers: dict | None = None, timeout: int = 25):
    req = urllib.request.Request(url, headers={"User-Agent": "LongTailSentinel/0.1", **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _post_json(url: str, payload: dict, timeout: int = 25):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json",
                                                          "User-Agent": "LongTailSentinel/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


class CoinGeckoClient:
    """Keyless-first CoinGecko client. If COINGECKO_DEMO_API_KEY (free Demo
    plan) or COINGECKO_PRO_API_KEY (hackathon Analyst key) is present in the
    environment / .env, it is used; otherwise plain keyless public calls."""

    def __init__(self):
        self.demo_key = os.environ.get("COINGECKO_DEMO_API_KEY", "")
        self.pro_key = os.environ.get("COINGECKO_PRO_API_KEY", "")
        self.base = "https://pro-api.coingecko.com/api/v3" if self.pro_key else CG_BASE
        self.calls: list[str] = []  # provenance log

    def _headers(self):
        if self.pro_key:
            return {"x-cg-pro-api-key": self.pro_key}
        if self.demo_key:
            return {"x-cg-demo-api-key": self.demo_key}
        return {}

    def get(self, path: str):
        url = f"{self.base}{path}"
        out = _get_json(url, self._headers())
        self.calls.append(f"GET {url}")
        return out

    def markets(self, ids: list[str]):
        q = ",".join(ids)
        return self.get(f"/coins/markets?vs_currency=usd&ids={q}"
                        f"&price_change_percentage=1h,24h,7d&precision=full")

    def trending_pools_solana(self):
        url = f"{GT_BASE}/networks/solana/trending_pools?page=1"
        out = _get_json(url)
        self.calls.append(f"GET {url}")
        return out.get("data", [])[:5]


def solana_slot():
    """Read-only Solana integration: current slot from public RPC."""
    try:
        r = _post_json(SOLANA_RPC, {"jsonrpc": "2.0", "id": 1, "method": "getSlot"})
        return r.get("result")
    except Exception:
        return None


def evaluate(token: dict) -> list[str]:
    """Deterministic alert rules. Returns human-readable alert strings,
    each built only from fields present in the API response."""
    alerts = []
    c24 = token.get("price_change_percentage_24h_in_currency") or 0.0
    c1 = token.get("price_change_percentage_1h_in_currency") or 0.0
    c7 = token.get("price_change_percentage_7d_in_currency") or 0.0
    vol, mcap = token.get("total_volume") or 0, token.get("market_cap") or 0
    sym = (token.get("symbol") or "?").upper()
    if abs(c24) >= ALERT_24H_PCT:
        alerts.append(f"{sym}: 24h move {c24:+.2f}% (|x| >= {ALERT_24H_PCT}%)")
    if abs(c1) >= ALERT_1H_PCT:
        alerts.append(f"{sym}: 1h momentum {c1:+.2f}% (|x| >= {ALERT_1H_PCT}%)")
    if mcap and vol / mcap >= ALERT_VOL_MCAP:
        alerts.append(f"{sym}: unusual turnover, 24h volume = {vol/mcap:.2f}x market cap")
    if abs(c7) >= ALERT_7D_PCT:
        alerts.append(f"{sym}: 7d trend {c7:+.2f}% (|x| >= {ALERT_7D_PCT}%)")
    return alerts


def fmt(n, digits=2):
    if n is None:
        return "n/a"
    try:
        n = float(n)  # GeckoTerminal returns some USD fields as strings
    except (TypeError, ValueError):
        return "n/a"
    if abs(n) >= 1_000_000:
        return f"${n:,.0f}"
    return f"${n:,.{digits}f}"


def build_report(markets, pools, slot, provenance, when: str, offline: bool) -> str:
    lines = []
    lines.append("# LongTail Sentinel — Solana Ecosystem Research Brief")
    lines.append("")
    lines.append(f"_Generated {when} UTC by LongTail Sentinel (agent loop: sense → decide → report)._")
    lines.append(f"_Mode: {'OFFLINE sample data' if offline else 'LIVE CoinGecko API data'}"
                 f" · Solana mainnet slot at scan time: {slot if slot is not None else 'unavailable'}_")
    lines.append("")
    lines.append("## Alerts")
    all_alerts = []
    for t in markets:
        all_alerts.extend(evaluate(t))
    if all_alerts:
        lines += [f"- ⚠️ {a}" for a in all_alerts]
    else:
        lines.append("- No rule-based alerts fired this scan.")
    lines.append("")
    lines.append("## Watchlist (Solana ecosystem)")
    lines.append("")
    lines.append("| Token | Price (USD) | 1h % | 24h % | 7d % | Market cap | 24h volume |")
    lines.append("|---|---|---|---|---|---|---|")
    for t in sorted(markets, key=lambda x: -(x.get("market_cap") or 0)):
        lines.append(
            f"| {t.get('name')} ({(t.get('symbol') or '').upper()}) | {fmt(t.get('current_price'), 4)} "
            f"| {(t.get('price_change_percentage_1h_in_currency') or 0):+.2f} "
            f"| {(t.get('price_change_percentage_24h_in_currency') or 0):+.2f} "
            f"| {(t.get('price_change_percentage_7d_in_currency') or 0):+.2f} "
            f"| {fmt(t.get('market_cap'))} | {fmt(t.get('total_volume'))} |")
    lines.append("")
    lines.append("## Trending Solana DEX pools (GeckoTerminal, CoinGecko onchain)")
    lines.append("")
    if pools:
        for p in pools:
            a = p.get("attributes", {})
            lines.append(f"- **{a.get('name', 'pool')}** — reserve {fmt(a.get('reserve_in_usd'))}, "
                         f"24h volume {fmt((a.get('volume_usd') or {}).get('h24'))}, "
                         f"24h change {((a.get('price_change_percentage') or {}).get('h24') or 'n/a')}%")
    else:
        lines.append("- Pool data unavailable this scan (endpoint throttled or offline mode).")
    lines.append("")
    lines.append("## Provenance (every number above comes from these calls)")
    lines += [f"- `{c}`" for c in provenance] or ["- bundled sample_data.json (offline mode)"]
    lines.append("")
    lines.append("---")
    lines.append("Market & onchain data powered by CoinGecko API / GeckoTerminal. Not financial advice.")
    return "\n".join(lines) + "\n"


def load_sample():
    with open(ROOT / "sample_data.json", encoding="utf-8") as f:
        s = json.load(f)
    return s["markets"], s.get("pools", []), s.get("slot")


def scan(client: CoinGeckoClient, offline: bool):
    if offline:
        return load_sample()
    markets = client.markets(WATCHLIST)
    try:
        pools = client.trending_pools_solana()
    except Exception as e:  # GeckoTerminal keyless is ~30/min; degrade gracefully
        print(f"[warn] trending pools unavailable: {e}", file=sys.stderr)
        pools = []
    return markets, pools, solana_slot()


def main():
    ap = argparse.ArgumentParser(description="LongTail Sentinel — Solana ecosystem monitoring agent")
    ap.add_argument("--once", action="store_true", help="run a single scan and exit")
    ap.add_argument("--watch", type=int, default=0, metavar="SECONDS", help="repeat scan every N seconds")
    ap.add_argument("--offline", action="store_true", help="use bundled sample_data.json (no network)")
    ap.add_argument("--outdir", default=str(ROOT / "reports"))
    args = ap.parse_args()

    # minimal .env loader (no dependencies)
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

    client = CoinGeckoClient()
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    while True:
        when = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        try:
            markets, pools, slot = scan(client, args.offline)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                print("CoinGecko rate limit (429) on keyless access — wait ~60s, "
                      "use --offline, or set a free Demo key. See README.", file=sys.stderr)
                return 2
            raise
        report = build_report(markets, pools, slot, client.calls, when, args.offline)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        path = outdir / f"brief-{stamp}.md"
        path.write_text(report, encoding="utf-8")
        (outdir / "latest.md").write_text(report, encoding="utf-8")
        print(f"[ok] {len(markets)} tokens scanned, report -> {path}")
        print(report.split('## Watchlist')[0])  # alerts summary to stdout
        if not args.watch:
            return 0
        time.sleep(args.watch)


if __name__ == "__main__":
    sys.exit(main())
