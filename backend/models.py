from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Text, Boolean,
    ForeignKey, DECIMAL, Enum as SAEnum
)
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base
import enum


class UserRole(str, enum.Enum):
    USER = "user"
    RIDER = "rider"
    ADMIN = "admin"


class OrderStatus(str, enum.Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    PICKED_UP = "picked_up"
    DELIVERING = "delivering"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    REFUNDING = "refunding"


class OrderType(str, enum.Enum):
    BUY = "buy"
    PICKUP = "pickup"
    QUEUE = "queue"
    DELIVERY = "delivery"


class PaymentStatus(str, enum.Enum):
    UNPAID = "unpaid"
    PAID = "paid"
    REFUNDED = "refunded"


class PaymentMethod(str, enum.Enum):
    BALANCE = "balance"
    WECHAT = "wechat"
    ALIPAY = "alipay"


class RiderStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    ONLINE = "online"
    OFFLINE = "offline"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(20), unique=True, nullable=False, index=True)
    password_hash = Column(String(256), nullable=False)
    nickname = Column(String(50))
    avatar = Column(String(500))
    role = Column(SAEnum(UserRole), default=UserRole.USER)
    balance = Column(DECIMAL(10, 2), default=0.00)
    total_orders = Column(Integer, default=0)
    rating = Column(Float, default=5.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    addresses = relationship("Address", back_populates="user", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="user")
    payments = relationship("Payment", back_populates="user")
    wallet_records = relationship("WalletRecord", back_populates="user")


class Rider(Base):
    __tablename__ = "riders"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(20), unique=True, nullable=False, index=True)
    password_hash = Column(String(256), nullable=False)
    nickname = Column(String(50))
    avatar = Column(String(500))
    role = Column(SAEnum(UserRole), default=UserRole.RIDER)
    real_name = Column(String(50))
    id_card = Column(String(20))
    id_card_front = Column(String(500))
    id_card_back = Column(String(500))
    driver_license = Column(String(500))
    vehicle_type = Column(String(20))
    vehicle_number = Column(String(20))
    status = Column(SAEnum(RiderStatus), default=RiderStatus.PENDING)
    is_online = Column(Boolean, default=False)
    balance = Column(DECIMAL(10, 2), default=0.00)
    total_orders = Column(Integer, default=0)
    rating = Column(Float, default=5.0)
    current_latitude = Column(Float)
    current_longitude = Column(Float)
    last_location_update = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    orders = relationship("Order", back_populates="rider")
    earnings = relationship("Earning", back_populates="rider")


class Address(Base):
    __tablename__ = "addresses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(50), nullable=False)
    phone = Column(String(20), nullable=False)
    province = Column(String(50))
    city = Column(String(50))
    district = Column(String(50))
    detail = Column(String(200), nullable=False)
    latitude = Column(Float)
    longitude = Column(Float)
    is_default = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="addresses")


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_no = Column(String(32), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    rider_id = Column(Integer, ForeignKey("riders.id"))
    order_type = Column(SAEnum(OrderType), nullable=False)
    status = Column(SAEnum(OrderStatus), default=OrderStatus.PENDING)
    pickup_address = Column(String(500), nullable=False)
    pickup_latitude = Column(Float)
    pickup_longitude = Column(Float)
    delivery_address = Column(String(500), nullable=False)
    delivery_latitude = Column(Float)
    delivery_longitude = Column(Float)
    item_name = Column(String(200))
    item_weight = Column(Float, default=0)
    item_image = Column(String(500))
    remark = Column(Text)
    distance = Column(Float, default=0)
    base_price = Column(DECIMAL(10, 2), default=0.00)
    distance_price = Column(DECIMAL(10, 2), default=0.00)
    weight_price = Column(DECIMAL(10, 2), default=0.00)
    night_surcharge = Column(DECIMAL(10, 2), default=0.00)
    weather_surcharge = Column(DECIMAL(10, 2), default=0.00)
    urgent_surcharge = Column(DECIMAL(10, 2), default=0.00)
    total_price = Column(DECIMAL(10, 2), default=0.00)
    coupon_discount = Column(DECIMAL(10, 2), default=0.00)
    final_price = Column(DECIMAL(10, 2), default=0.00)
    payment_status = Column(SAEnum(PaymentStatus), default=PaymentStatus.UNPAID)
    payment_method = Column(SAEnum(PaymentMethod))
    appointment_time = Column(DateTime)
    pickup_time = Column(DateTime)
    deliver_time = Column(DateTime)
    completed_time = Column(DateTime)
    cancel_reason = Column(String(500))
    pickup_image = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="orders")
    rider = relationship("Rider", back_populates="orders")
    tracking = relationship("OrderTracking", back_populates="order", cascade="all, delete-orphan")
    review = relationship("Review", back_populates="order", uselist=False)


class OrderTracking(Base):
    __tablename__ = "order_tracking"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

    order = relationship("Order", back_populates="tracking")


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    method = Column(SAEnum(PaymentMethod), nullable=False)
    status = Column(SAEnum(PaymentStatus), default=PaymentStatus.UNPAID)
    transaction_id = Column(String(100))
    paid_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="payments")


class Coupon(Base):
    __tablename__ = "coupons"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    type = Column(String(20), default="fixed")
    value = Column(DECIMAL(10, 2), nullable=False)
    min_order_amount = Column(DECIMAL(10, 2), default=0.00)
    total_count = Column(Integer, default=0)
    used_count = Column(Integer, default=0)
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class UserCoupon(Base):
    __tablename__ = "user_coupons"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    coupon_id = Column(Integer, ForeignKey("coupons.id"), nullable=False)
    order_id = Column(Integer, ForeignKey("orders.id"))
    is_used = Column(Boolean, default=False)
    used_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)


class WalletRecord(Base):
    __tablename__ = "wallet_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    type = Column(String(20), nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    balance = Column(DECIMAL(10, 2), nullable=False)
    description = Column(String(200))
    order_id = Column(Integer, ForeignKey("orders.id"))
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="wallet_records")


class Earning(Base):
    __tablename__ = "earnings"

    id = Column(Integer, primary_key=True, index=True)
    rider_id = Column(Integer, ForeignKey("riders.id"), nullable=False)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False)
    platform_fee = Column(DECIMAL(10, 2), default=0.00)
    actual_amount = Column(DECIMAL(10, 2), nullable=False)
    status = Column(String(20), default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)

    rider = relationship("Rider", back_populates="earnings")


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    rider_id = Column(Integer, ForeignKey("riders.id"), nullable=False)
    rating = Column(Integer, nullable=False)
    content = Column(Text)
    images = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    order = relationship("Order", back_populates="review")
