# Binance Futures Testnet Trading Bot

## Setup

1. Clone repo
2. Create .env file:

API_KEY=your_key
API_SECRET=your_secret

3. Install dependencies:
pip install -r requirements.txt

---

## Run Examples

### MARKET Order
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

### LIMIT Order
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000

---

## Features

- Market & Limit orders
- BUY / SELL support
- CLI validation
- Logging to file
- Clean modular structure

---

## Logs

Stored in:
logs/bot.log