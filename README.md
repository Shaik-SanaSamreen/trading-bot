# 🤖 Trading Bot — Binance Futures Testnet

A clean, production-style Python CLI application that places orders on the Binance Futures Testnet (USDT-M). Built with a layered architecture: separate client, order, validation, and CLI modules.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper (signing, requests, error handling)
│   ├── orders.py          # Order placement logic + pretty output
│   ├── validators.py      # Input validation
│   └── logging_config.py  # Structured logging (file + console)
├── logs/
│   ├── market_order_sample.log
│   └── limit_order_sample.log
├── cli.py                 # CLI entry point (argparse)
├── .env.example
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Get Testnet Credentials

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Register / log in with your email
3. Go to **API Key** tab → click **System Generated** → Generate a key pair
4. Copy your **API Key** and **Secret Key** immediately (secret is shown only once)

### 2. Clone & Install

```bash
git clone <your-repo-url>
cd trading_bot

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 3. Configure Credentials

```bash
cp .env.example .env
# Edit .env and paste your API key and secret
```

`.env` file:
```
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
```

---

## How to Run

### Place a MARKET order

```bash
# BUY 0.01 BTC at market price
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

# SELL 0.01 BTC at market price
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.01
```

### Place a LIMIT order

```bash
# BUY 0.01 BTC at $90,000
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 90000

# SELL 0.01 BTC at $97,000
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 97000
```

### Place a STOP_MARKET order (Bonus)

```bash
# Trigger a SELL if price drops to $89,000
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.01 --price 89000
```

### Utility Commands

```bash
# List open orders for a symbol
python cli.py --list-orders --symbol BTCUSDT

# Show account balances
python cli.py --account

# Show full help
python cli.py --help
```

### Pass credentials inline (no .env needed)

```bash
python cli.py --api-key YOUR_KEY --api-secret YOUR_SECRET \
  --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

---

## Example Output

```
==================================================
         ORDER REQUEST SUMMARY
==================================================
  Symbol     : BTCUSDT
  Side       : BUY
  Order Type : MARKET
  Quantity   : 0.01
==================================================

--------------------------------------------------
         ORDER RESPONSE DETAILS
--------------------------------------------------
  Order ID     : 3816238
  Client OID   : x-abc123
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Status       : FILLED
  Orig Qty     : 0.01
  Executed Qty : 0.01
  Avg Price    : 94823.10
--------------------------------------------------

  ✅  Order placed successfully!
```

---

## Logging

All API requests, responses, and errors are logged to:

```
logs/trading_bot_YYYYMMDD.log
```

- **Console**: INFO level and above (clean, human-readable)
- **Log file**: DEBUG level and above (full request/response detail)

Sample log files from real testnet runs are included in the `logs/` directory.

---

## Assumptions

- The bot targets **USDT-M Futures** on the testnet only (`https://testnet.binancefuture.com`).
- LIMIT orders use `timeInForce=GTC` (Good Till Cancelled) by default.
- Quantity precision follows the pair's exchange info; for BTCUSDT use at least `0.001`.
- Credentials are loaded from `.env` file or passed via CLI flags — never hardcoded.
- No persistent state is maintained between runs; each invocation is stateless.

---

## Dependencies

| Package | Purpose |
|---|---|
| `requests` | HTTP calls to Binance REST API |
| `python-dotenv` | Load `.env` credentials |

No third-party Binance SDK is used — all API calls are raw REST with HMAC-SHA256 signing.
