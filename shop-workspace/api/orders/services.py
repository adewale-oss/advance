import os
from decimal import Decimal

import requests

from .models import Order

NOTIFIER_URL = os.environ.get("NOTIFIER_URL", "http://127.0.0.1:9000/notify")


def create_order(customer, total):
    total = Decimal(str(total))
    order = Order.objects.create(customer=customer, total=total)
    notify_order_created(order)
    return order


def notify_order_created(order):
    requests.post(
        NOTIFIER_URL,
        json={"order_id": order.id, "total": str(order.total)},
        timeout=60,
    )
