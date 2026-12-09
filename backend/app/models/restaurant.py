from sqlalchemy import Column, Integer, String, Boolean, Date, DateTime, ForeignKey, Numeric, Text, func
from sqlalchemy.orm import relationship

from app.database import Base
from app.constants import RestaurantStatus


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(Integer, primary_key=True, index=True)
    owner_user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    name = Column(String(150), nullable=False)
    slug = Column(String(150), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    cuisine = Column(String(100), nullable=False)
    cover_image = Column(String(500), nullable=True)
    address = Column(String(255), nullable=False)
    city = Column(String(100), nullable=False)
    rating = Column(Numeric(2, 1), default=4.0)
    prep_time_minutes = Column(Integer, default=30)
    opening_time = Column(String(5), default="10:00")
    closing_time = Column(String(5), default="23:00")
    is_open = Column(Boolean, default=True)
    delivery_available = Column(Boolean, default=True)
    min_order_amount = Column(Numeric(10, 2), default=150)
    status = Column(String(20), default=RestaurantStatus.PENDING, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Partner application / verification
    postal_code = Column(String(20), nullable=True)
    business_contact_phone = Column(String(20), nullable=True)
    logo_image = Column(Text, nullable=True)
    fssai_number = Column(String(50), nullable=True)
    business_registration_number = Column(String(100), nullable=True)
    id_proof_document = Column(Text, nullable=True)
    bank_account_holder = Column(String(150), nullable=True)
    bank_account_number = Column(String(50), nullable=True)
    bank_ifsc = Column(String(20), nullable=True)
    rejection_reason = Column(Text, nullable=True)

    # Operations
    prep_capacity_per_hour = Column(Integer, nullable=True)
    weekly_working_days = Column(String(50), default="mon,tue,wed,thu,fri,sat,sun")
    accepting_orders = Column(Boolean, default=True)
    holiday_closed_until = Column(Date, nullable=True)

    # Onboarding
    onboarding_completed = Column(Boolean, default=False)
    commission_acknowledged = Column(Boolean, default=False)
    thali_policy_acknowledged = Column(Boolean, default=False)

    owner = relationship("User", back_populates="restaurant")
    categories = relationship("MenuCategory", back_populates="restaurant", cascade="all, delete-orphan")
    menu_items = relationship("MenuItem", back_populates="restaurant", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="restaurant")
