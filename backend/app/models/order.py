from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Numeric, Text, func
from sqlalchemy.orm import relationship

from app.database import Base
from app.constants import OrderStatus


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False, index=True)
    address_id = Column(Integer, ForeignKey("addresses.id"), nullable=True)

    # Snapshot of delivery details (kept even if the address record changes later)
    delivery_name = Column(String(120), nullable=False)
    delivery_phone = Column(String(20), nullable=False)
    delivery_line1 = Column(String(255), nullable=False)
    delivery_city = Column(String(100), nullable=False)
    delivery_postal_code = Column(String(20), nullable=False)
    delivery_instructions = Column(String(255), nullable=True)

    status = Column(String(30), default=OrderStatus.PENDING, nullable=False, index=True)
    rejection_reason = Column(String(255), nullable=True)
    cancel_reason = Column(String(255), nullable=True)

    subtotal = Column(Numeric(10, 2), nullable=False)
    discount_amount = Column(Numeric(10, 2), default=0)
    delivery_fee = Column(Numeric(10, 2), default=0)
    thali_deposit_total = Column(Numeric(10, 2), default=0)
    total_amount = Column(Numeric(10, 2), nullable=False)

    commission_percent = Column(Numeric(5, 2), default=10)
    commission_amount = Column(Numeric(10, 2), default=0)
    restaurant_payable = Column(Numeric(10, 2), default=0)

    coupon_id = Column(Integer, ForeignKey("coupons.id"), nullable=True)
    offer_id = Column(Integer, ForeignKey("restaurant_offers.id"), nullable=True)
    wants_steel_thali = Column(Integer, default=1)  # 1 = yes (default/required), 0 = opted out
    loyalty_points_earned = Column(Integer, default=0)

    # Lets a restaurant clear a finished order off its own dashboard view without touching the
    # underlying record - earnings, reviews and the customer's own order history all still reference it.
    restaurant_archived = Column(Boolean, default=False, nullable=False)

    placed_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    customer = relationship("User")
    restaurant = relationship("Restaurant", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    payment = relationship("Payment", back_populates="order", uselist=False)
    issued_containers = relationship("IssuedContainer", back_populates="order")


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, index=True)
    menu_item_id = Column(Integer, ForeignKey("menu_items.id"), nullable=True)
    name_snapshot = Column(String(150), nullable=False)
    price_snapshot = Column(Numeric(10, 2), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    serving_size = Column(String(50), nullable=True)
    customization = Column(Text, nullable=True)
    item_subtotal = Column(Numeric(10, 2), nullable=False)

    order = relationship("Order", back_populates="items")
