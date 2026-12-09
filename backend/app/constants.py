class Role:
    CUSTOMER = "customer"
    RESTAURANT_OWNER = "restaurant_owner"
    ADMIN = "admin"


class RestaurantStatus:
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    NEEDS_INFO = "needs_info"


class OrderStatus:
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    PREPARING = "preparing"
    READY = "ready"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


# Status transitions a restaurant/customer may apply via the API
VALID_TRANSITIONS = {
    OrderStatus.PENDING: {OrderStatus.ACCEPTED, OrderStatus.REJECTED, OrderStatus.CANCELLED},
    OrderStatus.ACCEPTED: {OrderStatus.PREPARING, OrderStatus.CANCELLED},
    OrderStatus.PREPARING: {OrderStatus.READY},
    OrderStatus.READY: {OrderStatus.OUT_FOR_DELIVERY},
    OrderStatus.OUT_FOR_DELIVERY: {OrderStatus.DELIVERED},
    OrderStatus.DELIVERED: set(),
    OrderStatus.REJECTED: set(),
    OrderStatus.CANCELLED: set(),
}


class PaymentMethod:
    UPI = "upi"
    DEBIT_CARD = "debit_card"
    CREDIT_CARD = "credit_card"
    COD = "cod"
    DEMO_ONLINE = "demo_online"


class PaymentStatus:
    PENDING = "pending"
    SUCCESSFUL = "successful"
    FAILED = "failed"
    REFUNDED = "refunded"
    PARTIALLY_REFUNDED = "partially_refunded"


class ContainerStatus:
    ISSUED = "issued"
    RETURN_REQUESTED = "return_requested"
    PICKUP_SCHEDULED = "pickup_scheduled"
    COLLECTED = "collected"
    VERIFIED = "verified"
    REFUND_INITIATED = "refund_initiated"
    REFUNDED = "refunded"
    DAMAGED = "damaged"
    MISSING = "missing"
    REJECTED = "rejected"


class RefundStatus:
    PENDING = "pending"
    PROCESSED = "processed"
    REJECTED = "rejected"


class DiscountType:
    PERCENT = "percent"
    FLAT = "flat"


class SupportStatus:
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"
