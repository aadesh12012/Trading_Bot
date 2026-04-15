"""Order parameter validation with fail-fast semantics."""

_VALID_SIDES = frozenset({"BUY", "SELL"})
_VALID_ORDER_TYPES = frozenset({"MARKET", "LIMIT"})


class OrderValidationError(ValueError):
    """Raised when an order parameter fails validation."""


def validate_side(side: str) -> None:
    if side not in _VALID_SIDES:
        raise OrderValidationError(
            f"Invalid side '{side}' — expected one of {sorted(_VALID_SIDES)}"
        )


def validate_order_type(order_type: str) -> None:
    if order_type not in _VALID_ORDER_TYPES:
        raise OrderValidationError(
            f"Invalid order type '{order_type}' — expected one of {sorted(_VALID_ORDER_TYPES)}"
        )


def validate_quantity(qty: float) -> None:
    if not isinstance(qty, (int, float)) or qty <= 0:
        raise OrderValidationError(f"Quantity must be a positive number, got {qty}")


def validate_price(price: float | None, order_type: str) -> None:
    if order_type != "LIMIT":
        return
    if price is None or price <= 0:
        raise OrderValidationError(
            f"LIMIT orders require a positive price, got {price}"
        )