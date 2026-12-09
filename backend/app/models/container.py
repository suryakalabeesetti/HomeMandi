from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Numeric, func
from sqlalchemy.orm import relationship

from app.database import Base
from app.constants import ContainerStatus


class ContainerType(Base):
    __tablename__ = "container_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    deposit_amount = Column(Numeric(10, 2), nullable=False, default=49)
    is_active = Column(Integer, default=1)

    issued = relationship("IssuedContainer", back_populates="container_type")


class IssuedContainer(Base):
    __tablename__ = "issued_containers"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, index=True)
    container_type_id = Column(Integer, ForeignKey("container_types.id"), nullable=False)
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False, index=True)
    quantity = Column(Integer, nullable=False, default=1)
    deposit_amount = Column(Numeric(10, 2), nullable=False)
    status = Column(String(30), default=ContainerStatus.ISSUED, nullable=False, index=True)
    issue_date = Column(DateTime(timezone=True), server_default=func.now())

    container_type = relationship("ContainerType", back_populates="issued")
    order = relationship("Order", back_populates="issued_containers")
    return_requests = relationship("ReturnRequest", back_populates="issued_container")


class ReturnRequest(Base):
    __tablename__ = "return_requests"

    id = Column(Integer, primary_key=True, index=True)
    issued_container_id = Column(Integer, ForeignKey("issued_containers.id"), nullable=False, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, index=True)
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False, index=True)
    status = Column(String(30), default=ContainerStatus.RETURN_REQUESTED, nullable=False, index=True)
    requested_qty = Column(Integer, nullable=False)
    verified_qty = Column(Integer, default=0)
    damaged_qty = Column(Integer, default=0)
    missing_qty = Column(Integer, default=0)
    refund_amount = Column(Numeric(10, 2), default=0)
    notes = Column(String(255), nullable=True)
    requested_at = Column(DateTime(timezone=True), server_default=func.now())
    collected_at = Column(DateTime(timezone=True), nullable=True)
    verified_at = Column(DateTime(timezone=True), nullable=True)
    refunded_at = Column(DateTime(timezone=True), nullable=True)

    issued_container = relationship("IssuedContainer", back_populates="return_requests")
    refund = relationship("Refund", back_populates="return_request", uselist=False)
