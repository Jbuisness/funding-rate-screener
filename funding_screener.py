#!/usr/bin/env python3
"""funding-screener: scan crypto perpetual swap funding rates on OKX.

Funding is the periodic payment between perp longs and shorts. Persistently
extreme positive funding means crowded longs (longs pay shorts); extreme
negative funding means crowded shorts. This tool ranks live funding rates so
you can spot crowded positioning at a glance. Public OKX API, no key needed.
Standard library only.
"""
import argparse
import json
import sys
import urllib.request

API = "https://www.okx.com/api/v5"


def get(path):
    req = urllib.request.Request(API + path, headers={"User-Agent": "funding-screener/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def main():
    p = argparse.ArgumentParser(description="Screen OKX perpetual swap funding rates.")
    p.add_argument("--top", type=int, default=15, help="rows to show per side")
    p.add_argument("--min-oi", type=float, default=0,
                   help="skip instruments below this open interest (contracts)")
    args = p.parse_args()

    # funding-rate endpoint is per-instrument on OKX, so screen the 50 most
    # traded USDT perps by 24h volume rather than hammering every market
    tickers = {t["instId"]: t for t in get("/market/tickers?instType=SWAP")["data"]}
    usdt = [t for t in tickers.values() if t["instId"].endswith("-USDT-SWAP")]
    usdt.sort(key=lambda t: -float(t.get("volCcy24h") or 0))

    rows = []
    for t in usdt[:50]:
        inst = t["instId"]
        try:
            fr = get(f"/public/funding-rate?instId={inst}")["data"][0]
            oi = float(t.get("oiCcy") or 0)
            rows.append((inst, float(fr["fundingRate"]), oi))
        except Exception:
            continue

    rows = [r for r in rows if r[2] >= args.min_oi]
    rows.sort(key=lambda r: -r[1])

    print("Funding rate = periodic payment between perp longs and shorts (per 8h on OKX).")
    print("Positive: longs pay shorts (crowded longs). Negative: shorts pay longs.\n")
    print(f"{'TOP LONG-FUNDING':<18}{'Funding/8h':>12}{'Annualized':>12}")
    print("-" * 42)
    for inst, fr, oi in rows[: args.top]:
        print(f"{inst:<18}{fr * 100:>+11.4f}%{fr * 3 * 365 * 100:>+11.1f}%")
    print(f"\n{'TOP SHORT-FUNDING':<18}{'Funding/8h':>12}{'Annualized':>12}")
    print("-" * 42)
    for inst, fr, oi in rows[-args.top:][::-1]:
        print(f"{inst:<18}{fr * 100:>+11.4f}%{fr * 3 * 365 * 100:>+11.1f}%")


if __name__ == "__main__":
    sys.exit(main())
