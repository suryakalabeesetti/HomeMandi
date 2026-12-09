"""
Simulated payment provider for the Home Mandi demo.

This module stands in for a real payment gateway (Razorpay/Stripe/etc).
No real money moves here - it only exists so the rest of the application
(order creation, payment records, refunds) is wired exactly the way it
would be against a genuine gateway. To integrate a real provider later,
replace the two functions below with actual API calls and keep the same
return shape so the rest of the app needs no changes.
"""
import random
import string
from decimal import Decimal

from app.constants import PaymentMethod, PaymentStatus


def _generate_transaction_id(prefix: str) -> str:
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=12))
    return f"{prefix}_{suffix}"


def charge(method: str, amount: Decimal) -> dict:
    """Simulate an attempted charge. COD is always 'pending' until delivery; others succeed in the demo."""
    transaction_id = _generate_transaction_id("TXN")
    if method == PaymentMethod.COD:
        return {"status": PaymentStatus.PENDING, "transaction_id": transaction_id, "failure_reason": None}
    # Demo provider: all online/demo payments succeed instantly.
    return {"status": PaymentStatus.SUCCESSFUL, "transaction_id": transaction_id, "failure_reason": None}


def refund(amount: Decimal) -> dict:
    """Simulate a refund confirmation from the payment provider."""
    transaction_id = _generate_transaction_id("RFND")
    return {"status": "processed", "transaction_id": transaction_id}
