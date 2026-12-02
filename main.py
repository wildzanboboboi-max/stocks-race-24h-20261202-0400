"""Slow cross-sectional momentum rotation bot for tokenized US stocks.

Universe: the symbols in hello (NVDAX, QQQX, SPYX, TSLAX on this contest).
Every bar, each symbol is scored by its trailing 120-bar (two-hour) return.
Every 20 bars the bot buys up to the three strongest symbols whose trailing
return is at least +25 bps, sizing each position to at most 50% of equity.
Exits are checked every bar per held symbol: momentum fade (trailing return
below -20 bps), a -200 bps stop-loss under cost, half off at +150 bps and
the rest at +250 bps.

The slow lookback is deliberate: a full-size round trip pays roughly 42 bps
in fees, slippage and price impact, while most single minutes move only a
few bps, so the bot only trades two-hour moves large enough to clear that
cost. Long only, no leverage, integer arithmetic throughout, no clock, no
environment reads, no randomness: the same bars always produce the same
orders.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

BPS = 10_000
LOOKBACK = 120
MIN_HISTORY = 31
REBALANCE_EVERY = 20
ENTRY_MIN_BPS = 25
FADE_BPS = -20
STOP_BPS = -200
TAKE_HALF_BPS = 150
TAKE_ALL_BPS = 250
MAX_POSITIONS = 3
TARGET_WEIGHT_BPS = 5_000
SLIPPAGE_BPS = 250
MAX_IMPACT_BPS = 120

history = {}
half_taken = {}


def trailing_bps(symbol):
    closes = history.get(symbol)
    if not closes or len(closes) < MIN_HISTORY:
        return None
    back = LOOKBACK if len(closes) > LOOKBACK else len(closes) - 1
    old = closes[-1 - back]
    if old <= 0:
        return None
    return closes[-1] * BPS // old - BPS


def pnl_bps(state, symbol):
    held = state.positions.get(symbol)
    if held is None or held.qty <= 0 or held.cost <= 0:
        return None
    return state.value(symbol, held.qty) * BPS // held.cost - BPS


def sell_order(symbol, qty):
    return {"side": "sell", "symbol": symbol, "qty": qty, "max_slippage_bps": SLIPPAGE_BPS}


def exit_orders(state):
    orders = []
    for symbol in sorted(state.positions):
        held = state.positions[symbol]
        if held.qty <= 0:
            continue
        pnl = pnl_bps(state, symbol)
        fade = trailing_bps(symbol)
        if pnl is not None and pnl <= STOP_BPS:
            orders.append(sell_order(symbol, held.qty))
            half_taken[symbol] = False
        elif fade is not None and fade < FADE_BPS:
            orders.append(sell_order(symbol, held.qty))
            half_taken[symbol] = False
        elif pnl is not None and pnl >= TAKE_ALL_BPS:
            orders.append(sell_order(symbol, held.qty))
            half_taken[symbol] = False
        elif pnl is not None and pnl >= TAKE_HALF_BPS and not half_taken.get(symbol):
            half = held.qty // 2
            if half > 0:
                orders.append(sell_order(symbol, half))
                half_taken[symbol] = True
    return orders


def entry_orders(state):
    scored = []
    for symbol in sorted(state.symbols):
        score = trailing_bps(symbol)
        if score is not None and score >= ENTRY_MIN_BPS:
            scored.append((score, symbol))
    scored.sort(key=lambda item: (-item[0], item[1]))
    orders = []
    cash = state.cash
    held_count = sum(1 for h in state.positions.values() if h.qty > 0)
    for _score, symbol in scored:
        if held_count >= MAX_POSITIONS:
            break
        if symbol in state.positions and state.positions[symbol].qty > 0:
            continue
        target = state.equity * TARGET_WEIGHT_BPS // BPS
        spend = min(target, state.weight_room(symbol), cash)
        if spend <= 0:
            continue
        impact = state.impact_bps(symbol, spend)
        if impact is not None and impact > MAX_IMPACT_BPS:
            spend = spend * MAX_IMPACT_BPS // impact
            if spend <= 0:
                continue
        orders.append(
            {
                "side": "buy",
                "symbol": symbol,
                "notional_quote_units": spend,
                "max_slippage_bps": SLIPPAGE_BPS,
            }
        )
        cash -= spend
        held_count += 1
    return orders


def on_batch(state, batch):
    for bar in batch["bars"]:
        history.setdefault(bar["symbol"], []).append(int(bar["c"]))
    for symbol in list(half_taken):
        held = state.positions.get(symbol)
        if held is None or held.qty <= 0:
            half_taken[symbol] = False
    if state.warming_up:
        return []
    orders = exit_orders(state)
    if state.seq % REBALANCE_EVERY == 0:
        orders.extend(entry_orders(state))
    return orders


makefun_bars.run(on_batch)
