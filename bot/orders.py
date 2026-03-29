from typing import Optional

from bot.client import BinanceFuturesClient
from bot.logging_config import setup_logger

logger = setup_logger("orders")


def _print_order_summary(params: dict) -> None:
    print("\n" + "=" * 50)
    print("         ORDER REQUEST SUMMARY")
    print("=" * 50)
    print(f"  Symbol     : {params['symbol']}")
    print(f"  Side       : {params['side']}")
    print(f"  Order Type : {params['order_type']}")
    print(f"  Quantity   : {params['quantity']}")
    if params.get("price"):
        label = "Stop Price" if params["order_type"] == "STOP_MARKET" else "Price"
        print(f"  {label:<11}: {params['price']}")
    print("=" * 50)


def _print_order_response(response: dict) -> None:
    print("\n" + "-" * 50)
    print("         ORDER RESPONSE DETAILS")
    print("-" * 50)
    print(f"  Order ID     : {response.get('orderId', 'N/A')}")
    print(f"  Client OID   : {response.get('clientOrderId', 'N/A')}")
    print(f"  Symbol       : {response.get('symbol', 'N/A')}")
    print(f"  Side         : {response.get('side', 'N/A')}")
    print(f"  Type         : {response.get('type', 'N/A')}")
    print(f"  Status       : {response.get('status', 'N/A')}")
    print(f"  Orig Qty     : {response.get('origQty', 'N/A')}")
    print(f"  Executed Qty : {response.get('executedQty', 'N/A')}")
    avg_price = response.get("avgPrice") or response.get("price", "N/A")
    print(f"  Avg Price    : {avg_price}")
    print("-" * 50)


def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> dict:
    """High-level order placement with logging and pretty output."""

    params = {
        "symbol": symbol,
        "side": side,
        "order_type": order_type,
        "quantity": quantity,
        "price": price,
    }

    _print_order_summary(params)
    logger.info("Order request: %s", params)

    try:
        if order_type == "MARKET":
            response = client.place_order(
                symbol=symbol,
                side=side,
                order_type="MARKET",
                quantity=quantity,
            )
        elif order_type == "LIMIT":
            response = client.place_order(
                symbol=symbol,
                side=side,
                order_type="LIMIT",
                quantity=quantity,
                price=price,
            )
        elif order_type == "STOP_MARKET":
            response = client.place_order(
                symbol=symbol,
                side=side,
                order_type="STOP_MARKET",
                quantity=quantity,
                stop_price=price,
            )
        else:
            raise ValueError(f"Unsupported order type: {order_type}")

        _print_order_response(response)
        logger.info("Order placed successfully: %s", response)
        print("\n  ✅  Order placed successfully!\n")
        return response

    except Exception as exc:
        logger.error("Order placement failed: %s", exc)
        print(f"\n  ❌  Order failed: {exc}\n")
        raise
