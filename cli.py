#!/usr/bin/env python3
"""
Trading Bot CLI — Binance Futures Testnet
"""

import argparse
import os
import sys

from dotenv import load_dotenv

from bot.client import BinanceFuturesClient, BinanceClientError, NetworkError
from bot.logging_config import setup_logger
from bot.orders import place_order
from bot.validators import validate_all, ValidationError

load_dotenv()
logger = setup_logger("cli")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="🤖  Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Market BUY
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  # Limit SELL
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 95000

  # Stop-Market BUY (bonus order type)
  python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --price 100000

  # Check open orders
  python cli.py --list-orders --symbol BTCUSDT

  # Check account balance
  python cli.py --account
        """,
    )

    # Core order args
    order_group = parser.add_argument_group("Order parameters")
    order_group.add_argument("--symbol", help="Trading pair, e.g. BTCUSDT")
    order_group.add_argument("--side", choices=["BUY", "SELL"], help="Order side")
    order_group.add_argument(
        "--type",
        dest="order_type",
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        help="Order type",
    )
    order_group.add_argument("--quantity", help="Order quantity")
    order_group.add_argument("--price", help="Limit price (required for LIMIT) or stop price (for STOP_MARKET)")

    # Utility commands
    util_group = parser.add_argument_group("Utility commands")
    util_group.add_argument("--list-orders", action="store_true", help="List open orders")
    util_group.add_argument("--account", action="store_true", help="Show account balance summary")

    # Credentials (override .env)
    cred_group = parser.add_argument_group("Credentials (optional — prefers .env)")
    cred_group.add_argument("--api-key", help="Binance API key")
    cred_group.add_argument("--api-secret", help="Binance API secret")

    return parser


def get_credentials(args: argparse.Namespace) -> tuple[str, str]:
    api_key = args.api_key or os.getenv("BINANCE_API_KEY", "")
    api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET", "")

    if not api_key or not api_secret:
        print(
            "\n❌  API credentials not found.\n"
            "    Set BINANCE_API_KEY and BINANCE_API_SECRET in a .env file,\n"
            "    or pass --api-key / --api-secret on the command line.\n"
        )
        sys.exit(1)

    return api_key, api_secret


def cmd_place_order(client: BinanceFuturesClient, args: argparse.Namespace) -> None:
    """Validate inputs then place the order."""
    missing = [f for f in ("symbol", "side", "order_type", "quantity") if not getattr(args, f, None)]
    if missing:
        print(f"\n❌  Missing required arguments for placing an order: {', '.join('--' + m.replace('_', '-') for m in missing)}\n")
        sys.exit(1)

    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        logger.warning("Validation error: %s", exc)
        print(f"\n❌  Validation error: {exc}\n")
        sys.exit(1)

    try:
        place_order(
            client=client,
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params["price"],
        )
    except (BinanceClientError, NetworkError) as exc:
        sys.exit(1)


def cmd_list_orders(client: BinanceFuturesClient, symbol: str | None) -> None:
    print("\n" + "=" * 50)
    print("         OPEN ORDERS")
    print("=" * 50)
    orders = client.get_open_orders(symbol=symbol)
    if not orders:
        print("  No open orders.")
    for o in orders:
        print(f"  [{o['orderId']}] {o['symbol']} | {o['side']} {o['type']} | qty={o['origQty']} | price={o['price']} | status={o['status']}")
    print("=" * 50 + "\n")


def cmd_account(client: BinanceFuturesClient) -> None:
    data = client.get_account()
    assets = [a for a in data.get("assets", []) if float(a.get("walletBalance", 0)) > 0]
    print("\n" + "=" * 50)
    print("         ACCOUNT BALANCE SUMMARY")
    print("=" * 50)
    for a in assets:
        print(f"  {a['asset']:<8} | Wallet: {float(a['walletBalance']):.4f} | Unrealised PnL: {float(a['unrealizedProfit']):.4f}")
    if not assets:
        print("  No assets with balance found.")
    print("=" * 50 + "\n")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # If no args at all, print help
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)

    api_key, api_secret = get_credentials(args)
    client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)

    try:
        if args.list_orders:
            cmd_list_orders(client, symbol=getattr(args, "symbol", None))
        elif args.account:
            cmd_account(client)
        else:
            cmd_place_order(client, args)

    except BinanceClientError as exc:
        logger.error("Binance API error: %s", exc)
        print(f"\n❌  Binance API error: {exc}\n")
        sys.exit(1)
    except NetworkError as exc:
        logger.error("Network error: %s", exc)
        print(f"\n❌  Network error: {exc}\n")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")
        sys.exit(0)


if __name__ == "__main__":
    main()
