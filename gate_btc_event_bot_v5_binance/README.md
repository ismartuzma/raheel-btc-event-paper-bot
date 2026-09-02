# V5 — Binance Market Data + Gate Event Paper Trader

V5 uses Binance BTCUSDT as the primary market-data source and keeps the Gate
Event Contract itself as the paper-trading target.

## Data
- Binance REST for initial candle history
- Binance WebSocket for live trades/1m kline updates
- 1m and 5m candles
- Binance order-book snapshot

## Model
- EMA 8/21/50
- 5m EMA confirmation
- RSI 7/14
- MACD
- ROC
- ATR volatility
- volume confirmation
- candle pressure
- order-book imbalance
- distance from Gate event reference
- time-to-expiry haircut
- payout-aware expected value
- minimum edge filter
- SKIP filters

## Risk
- Starting bankroll: $50
- Fixed stake: $5
- One trade per event
- Three consecutive losses => stop
- Daily loss stop: $15
- No Martingale

## Android
Run Streamlit on a PC/cloud server and open its URL in Chrome on Android.

## Install
```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

## Safety
Paper mode only. The bot does not place live Gate Event Contract orders.
The model probability is not calibrated and does not guarantee winning.
