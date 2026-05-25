from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from models import (
    UserRole, OrderStatus, OrderType, PaymentStatus,
    PaymentMethod, RiderStatus
)


class UserBase(BaseModel):
    phone: str
    nickname: Optional[str] = None


class UserCreate(UserBase):
    password: str
    role: UserRole = UserRole.USER


class UserLogin(BaseModel):
    phone: str
    password: str
    role: UserRole = UserRole.USER


class UserResponse(UserBase):
    id: int
    avatar: Optional[str] = None
    role: UserRole
    balance: Decimal
    total_orders: int
    rating: float
    created_at: datetime

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    nickname: Optional[str] = None
    avatar: Optional[str] = None


class RiderBase(BaseModel):
    phone: str
    nickname: Optional[str] = None


class RiderCreate(RiderBase):
    password: str
    real_name: str
    id_card: str
    id_card_front: str
    id_card_back: str
    driver_license: Optional[str] = None
    vehicle_type: Optional[str] = None
    vehicle_number: Optional[str] = None


class RiderResponse(RiderBase):
    id: int
    avatar: Optional[str] = None
    real_name: Optional[str] = None
    status: RiderStatus
    is_online: bool
    balance: Decimal
    total_orders: int
    rating: float
    current_latitude: Optional[float] = None
    current_longitude: Optional[float] = None

    class Config:
        from_attributes = True


class RiderStatusUpdate(BaseModel):
    is_online: bool


class AddressBase(BaseModel):
    name: str
    phone: str
    province: Optional[str] = None
    city: Optional[str] = None
    district: Optional[str] = None
    detail: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_default: bool = False


class AddressCreate(AddressBase):
    pass


class AddressResponse(AddressBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True


class OrderCalculate(BaseModel):
    order_type: OrderType
    pickup_address: str
    pickup_latitude: float
    pickup_longitude: float
    delivery_address: str
    delivery_latitude: float
    delivery_longitude: float
    item_weight: float = 0
    appointment_time: Optional[datetime] = None
    is_urgent: bool = False


class OrderCreate(BaseModel):
    order_type: OrderType
    pickup_address: str
    pickup_latitude: float
    pickup_longitude: float
    delivery_address: str
    delivery_latitude: float
    delivery_longitude: float
    item_name: Optional[str] = None
    item_weight: float = 0
    item_image: Optional[str] = None
    remark: Optional[str] = None
    appointment_time: Optional[datetime] = None
    is_urgent: bool = False
    coupon_id: Optional[int] = None


class PriceDetail(BaseModel):
    base_price: Decimal
    distance_price: Decimal
    weight_price: Decimal
    night_surcharge: Decimal
    weather_surcharge: Decimal
    urgent_surcharge: Decimal
    total_price: Decimal
    distance: float


class OrderResponse(BaseModel):
    id: int
    order_no: str
    user_id: int
    rider_id: Optional[int] = None
    order_type: OrderType
    status: OrderStatus
    pickup_address: str
    pickup_latitude: Optional[float] = None
    pickup_longitude: Optional[float] = None
    delivery_address: str
    delivery_latitude: Optional[float] = None
    delivery_longitude: Optional[float] = None
    item_name: Optional[str] = None
    item_weight: float
    item_image: Optional[str] = None
    remark: Optional[str] = None
    distance: float
    base_price: Decimal
    distance_price: Decimal
    weight_price: Decimal
    night_surcharge: Decimal
    weather_surcharge: Decimal
    urgent_surcharge: Decimal
    total_price: Decimal
    coupon_discount: Decimal
    final_price: Decimal
    payment_status: PaymentStatus
    payment_method: Optional[PaymentMethod] = None
    appointment_time: Optional[datetime] = None
    pickup_time: Optional[datetime] = None
    deliver_time: Optional[datetime] = None
    completed_time: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class OrderListResponse(BaseModel):
    total: int
    orders: List[OrderResponse]


class OrderStatusUpdate(BaseModel):
    status: OrderStatus
    cancel_reason: Optional[str] = None


class PaymentCreate(BaseModel):
    order_id: int
    method: PaymentMethod


class PaymentResponse(BaseModel):
    id: int
    order_id: int
    user_id: int
    amount: Decimal
    method: PaymentMethod
    status: PaymentStatus
    paid_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ReviewCreate(BaseModel):
    order_id: int
    rating: int = Field(ge=1, le=5)
    content: Optional[str] = None
    images: Optional[str] = None


class ReviewResponse(BaseModel):
    id: int
    order_id: int
    user_id: int
    rider_id: int
    rating: int
    content: Optional[str] = None
    images: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class WalletRecordResponse(BaseModel):
    id: int
    user_id: int
    type: str
    amount: Decimal
    balance: Decimal
    description: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class EarningResponse(BaseModel):
    id: int
    rider_id: int
    order_id: int
    amount: Decimal
    platform_fee: Decimal
    actual_amount: Decimal
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class EarningStats(BaseModel):
    today_earnings: Decimal
    month_earnings: Decimal
    total_earnings: Decimal
    today_orders: int
    month_orders: int
    total_orders: int


class LocationUpdate(BaseModel):
    latitude: float
    longitude: float


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_type: str
    user_id: int


class CouponResponse(BaseModel):
    id: int
    code: str
    name: str
    type: str
    value: Decimal
    min_order_amount: Decimal
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserCouponResponse(BaseModel):
    id: int
    user_id: int
    coupon_id: int
    coupon: CouponResponse
    is_used: bool
    created_at: datetime

    class Config:
        from_attributes = True
