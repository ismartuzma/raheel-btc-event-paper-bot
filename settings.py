"""Environment-backed settings.

Secrets are loaded from a local .env file for development or from the hosting
provider's environment variables. Never commit the .env file.
"""

import os

from dotenv import load_dotenv

load_dotenv()

BINANCE_SYMBOL = os.getenv("BINANCE_SYMBOL", "BTCUSDT")
GATE_API_KEY = os.getenv("GATE_API_KEY", "")
GATE_API_SECRET = os.getenv("GATE_API_SECRET", "")
GATE_API_HOST = os.getenv("GATE_API_HOST", "https://api.gateio.ws/api/v4")
TRADING_MODE = os.getenv("TRADING_MODE", "paper").lower()
STAKE_USD = float(os.getenv("STAKE_USD", "5"))
DAILY_LOSS_LIMIT_USD = float(os.getenv("DAILY_LOSS_LIMIT_USD", "15"))

if TRADING_MODE not in {"paper", "testnet", "live"}:
    raise ValueError("TRADING_MODE must be paper, testnet, or live")
