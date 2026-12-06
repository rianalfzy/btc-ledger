# Strategy

Goal: keep the most BTC with the shallowest worst drawdown
(score = final BTC x (1 - worst drawdown)), starting from 1 BTC.

- Assets: ETH, SOL, RAY quoted in BTC, 15-minute candles.
- Signal: EMA(6) must exceed EMA(24) by more than 0.8% and 4-candle
    momentum must exceed 0.8%, so the expected move clears the 0.3% fee
    on entry and exit. Weak signals are ignored; most lines are holds.
- Sizing: buy 20% of total holdings (the minimum), at most one open
    position across all assets, so at most a fifth of equity is at risk.
- Exit: sell 100% on a 2% stop-loss from entry (drawdown guard) or when
    EMA(6) falls 0.4% below EMA(24). Then wait 4 steps before re-entry.
- Eligibility: if no trade has happened by step 240 of 288, buy 20% of
    the first asset with positive 4-candle momentum, since an entry with
    no filled trade cannot take a prize.
- Deterministic: fixed parameters, no randomness, no clock, no network.
