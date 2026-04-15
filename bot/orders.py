"""Order execution against Binance Futures API."""

import logging
from typing import Any

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

log = logging.getLogger(__name__)


def place_order(
    client: Client,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
) -> dict[str, Any]:
    """Submit a futures order and return the exchange response.

    Raises BinanceAPIException / BinanceRequestException on
    exchange-level failures; lets them propagate so the caller
    decides how to surface the error.
    """
    params: dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
    }

    # LIMIT orders require price + time-in-force
    if order_type == "LIMIT":
        params["price"] = price
        params["timeInForce"] = "GTC"

    log.info("Submitting order: %s", params)

    try:
        receipt = client.futures_create_order(**params)
    except (BinanceAPIException, BinanceRequestException) as exc:
        log.error("Exchange rejected order: %s", exc)
        raise

    log.info(
        "Order filled — id=%s status=%s qty=%s",
        receipt.get("orderId"),
        receipt.get("status"),
        receipt.get("executedQty"),
    )
    return receipt