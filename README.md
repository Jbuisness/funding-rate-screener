# funding-rate-screener

Screens live funding rates on OKX perpetual swaps to spot crowded positioning in crypto markets.

Funding is the periodic payment between perp longs and shorts that keeps the swap price anchored to spot. Strongly positive funding means longs are crowded and paying up; strongly negative funding means shorts are crowded. Extremes often precede squeezes, so this is the first screen I run before touching a perp.

Uses the public OKX v5 API. No key, no dependencies, just Python 3.8+.

## Usage

```bash
python3 funding_screener.py           # top 15 per side
python3 funding_screener.py --top 25  # wider screen
```

## Example output

```
TOP LONG-FUNDING    Funding/8h  Annualized
------------------------------------------
ONE-USDT-SWAP         +0.0107%      +11.7%

TOP SHORT-FUNDING   Funding/8h  Annualized
------------------------------------------
AZTEC-USDT-SWAP       -0.4373%     -478.9%
MEME-USDT-SWAP        -0.1359%     -148.8%
```

## How it works

- Screens the 50 most traded USDT-margined perps by 24h volume to stay polite with the API.
- OKX funding settles every 8 hours; the annualized column is funding x 3 x 365 for comparison with other yields.

## Ideas for extensions

- Combine funding with open-interest changes to separate "crowded" from "crowded and growing"
- A basis screen comparing perp funding across OKX, Bybit, and dYdX
