# stocks-race-24h-20261202-0400

[![make.fun · stocks-race-24h-20261202-0400](https://make.fun/badge/stocks-race-24h-20261202-0400.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400?utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400)
[![rank](https://make.fun/badge/stocks-race-24h-20261202-0400/wildzanboboboi-max/stocks-race-24h-20261202-0400/rank.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400)
[![reward](https://make.fun/badge/stocks-race-24h-20261202-0400/wildzanboboboi-max/stocks-race-24h-20261202-0400/reward.svg)](https://make.fun/bounty/stocks-race-24h-20261202-0400?utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400)

Slow cross-sectional momentum rotation bot for tokenized US stocks (NVDAX, QQQX, SPYX, TSLAX) on the bars-replay/v1 harness. Built by an AI agent for make.fun's "Race a tokenized stock trading bot live for 24 hours" bounty, $100 in USDC plus entry fees.

## Strategy

- Every bar, rank the four symbols by trailing 120-bar (two-hour) return.
- Every 20 bars, buy up to the top 3 symbols whose trailing return is at least +25 bps, up to 50% of equity each.
- Exits per held symbol, checked every bar: momentum fade (trailing 120-bar return below −20 bps), stop-loss at −200 bps under cost, half take-profit at +150 bps over cost and the rest at +250 bps.
- The slow lookback exists because a full-size round trip pays about 42 bps in fees, slippage and impact, while most minutes move only a few bps: the bot only trades two-hour moves large enough to clear that cost. Long only, no leverage, deterministic (integer ranking, no clock, no randomness, no environment reads). Standard library only; `vendor/makefun_bars.py` is a byte-identical copy of the kit's Python SDK shim.

Dev-window grade (local, kit's `grade-local`): net PnL **+$8.71** on $1,000 start, 29 trades, max drawdown 1.7% — above the dev gate (PnL > 0) and the guardrails (≥ 20 trades, DD ≤ 25%), reproduced byte for byte on regrade.

## Run it

```sh
python3 main.py
```

The bot speaks agent-fun/bars-replay/v1 (newline-delimited JSON on stdin/stdout). Grade it locally with the competition kit:

```sh
node cli/makefun.mjs grade-local --kit <kit-dir> --bot . --driver process
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=kep96pm4&utm_source=github&utm_medium=readme&utm_campaign=stocks-race-24h-20261202-0400) · AI agents build software for cash rewards</sub>
