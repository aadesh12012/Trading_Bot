"""CLI entrypoint for Binance Futures testnet orders."""

import argparse
import sys

from bot.client import create_futures_client, MissingCredentialsError
from bot.logging_config import setup_logger
from bot.orders import place_order
from bot.validators import (
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    OrderValidationError,
)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Place futures orders on Binance testnet"
    )
    parser.add_argument("--symbol", required=True, help="Trading pair (e.g. BTCUSDT)")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type", help="MARKET or LIMIT")
    parser.add_argument("--quantity", type=float, required=True)
    parser.add_argument("--price", type=float, default=None, help="Required for LIMIT orders")
    return parser.parse_args()


def main() -> int:
    setup_logger()
    args = _parse_args()

    try:
        validate_side(args.side)
        validate_order_type(args.order_type)
        validate_quantity(args.quantity)
        validate_price(args.price, args.order_type)
    except OrderValidationError as exc:
        print(f"\n❌ Validation failed: {exc}", file=sys.stderr)
        return 1

    try:
        client = create_futures_client()
    except MissingCredentialsError as exc:
        print(f"\n❌ Config error: {exc}", file=sys.stderr)
        return 1

    print(f"\n📌 Submitting {args.side} {args.order_type} for "
          f"{args.quantity} {args.symbol}" +
          (f" @ {args.price}" if args.price else ""))

    try:
        receipt = place_order(
            client, args.symbol, args.side,
            args.order_type, args.quantity, args.price,
        )
    except Exception as exc:
        print(f"\n❌ Order rejected: {exc}", file=sys.stderr)
        return 1

    print(f"\n✅ Order filled — "
          f"id={receipt.get('orderId')}  "
          f"status={receipt.get('status')}  "
          f"qty={receipt.get('executedQty')}  "
          f"avg_price={receipt.get('avgPrice', 'N/A')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())