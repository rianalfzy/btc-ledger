# BTC Ledger bot: defensive EMA momentum, one 20% position at a time.
# Protocol: one JSON candle line in, one JSON decision line out, flushed.
# Deterministic: no clock, no randomness, no network.
import json
import sys

STEP = 15 * 60_000
FAST, SLOW = 6, 24
THR = 0.008          # strong signal only, well clear of 0.3% fees
STOP = 0.02          # 2% stop-loss on the position (drawdown guard)
COOLDOWN = 4         # steps to wait after a sell before buying again
FALLBACK_STEP = 240  # guarantee at least one filled trade (eligibility bar)

# per asset: [closes, held, pending(side,t), entry_price]
state = {}
step = 0
last_sell_step = -99
ever_bought = False


def ema(values, n):
    k = 2 / (n + 1)
    v = values[-SLOW]
    for x in values[-SLOW + 1:]:
        v = x * k + v * (1 - k)
    return v


def decide(line):
    global step, last_sell_step, ever_bought
    try:
        c = json.loads(line)
        asset, t = c["asset"], c["t"]
        close = int(c["close"])
    except Exception:
        return {"action": "hold"}
    if asset == "ETH":
        step += 1
    st = state.setdefault(asset, [[], False, None, 0])
    closes, held, pending, entry = st
    if pending is not None and t == pending[1] + STEP:
        held = pending[0] == "buy"
        if held:
            entry = close
    st[1], st[2], st[3] = held, None, entry
    closes.append(close)
    if len(closes) > 64:
        del closes[:-64]
    if len(closes) < SLOW:
        return {"action": "hold"}
    fast, slow = ema(closes, FAST), ema(closes, SLOW)
    mom = closes[-1] / closes[-5] - 1
    if held:
        pnl = close / entry - 1 if entry else 0
        if pnl <= -STOP or fast < slow * (1 - THR / 2):
            st[2] = ("sell", t)
            last_sell_step = step
            return {"action": "sell", "pct": 100}
        return {"action": "hold"}
    any_held = any(s[1] or (s[2] and s[2][0] == "buy") for s in state.values())
    strong = fast > slow * (1 + THR) and mom > THR
    fallback = (not ever_bought and step >= FALLBACK_STEP and mom > 0)
    if not any_held and step - last_sell_step >= COOLDOWN and (strong or fallback):
        st[2] = ("buy", t)
        ever_bought = True
        return {"action": "buy", "pct": 20}
    return {"action": "hold"}


def main():
    out = sys.stdout
    for raw in sys.stdin.buffer:
        line = raw.decode("utf-8", errors="replace").strip()
        out.write(json.dumps(decide(line), separators=(",", ":")) + "\n")
        out.flush()


main()
