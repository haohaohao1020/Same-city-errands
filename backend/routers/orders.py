from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from decimal import Decimal
from database import get_db
from models import (
    User, Rider, Order, OrderStatus, OrderType,
    PaymentStatus, PaymentMethod, OrderTracking, Earning,
    Review, WalletRecord, UserCoupon, Coupon
)
from schemas import (
    OrderCalculate, OrderCreate, OrderResponse, OrderListResponse,
    PriceDetail, OrderStatusUpdate, LocationUpdate, ReviewCreate,
    ReviewResponse
)
from routers.auth import get_current_user
from pricing import pricing_calculator
from dispatcher import order_dispatcher
import uuid
import json

router = APIRouter(prefix="/api/orders", tags=["订单管理"])


def generate_order_no() -> str:
    now = datetime.now()
    timestamp = now.strftime("%Y%m%d%H%M%S")
    random_str = uuid.uuid4().hex[:8].upper()
    return f"ERR{timestamp}{random_str}"


@router.post("/calculate", response_model=PriceDetail)
def calculate_order_price(
    order_calc: OrderCalculate,
    current_user: User = Depends(get_current_user)
):
    if not isinstance(current_user, User):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    result = pricing_calculator.calculate_price(
        order_type=order_calc.order_type.value,
        pickup_latitude=order_calc.pickup_latitude,
        pickup_longitude=order_calc.pickup_longitude,
        delivery_latitude=order_calc.delivery_latitude,
        delivery_longitude=order_calc.delivery_longitude,
        item_weight=order_calc.item_weight,
        appointment_time=order_calc.appointment_time,
        is_urgent=order_calc.is_urgent
    )

    return PriceDetail(**result)


@router.post("", response_model=OrderResponse)
def create_order(
    order_create: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, User):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    price_result = pricing_calculator.calculate_price(
        order_type=order_create.order_type.value,
        pickup_latitude=order_create.pickup_latitude,
        pickup_longitude=order_create.pickup_longitude,
        delivery_latitude=order_create.delivery_latitude,
        delivery_longitude=order_create.delivery_longitude,
        item_weight=order_create.item_weight,
        appointment_time=order_create.appointment_time,
        is_urgent=order_create.is_urgent
    )

    coupon_discount = Decimal('0.00')
    if order_create.coupon_id:
        user_coupon = db.query(UserCoupon).filter(
            UserCoupon.id == order_create.coupon_id,
            UserCoupon.user_id == current_user.id,
            UserCoupon.is_used == False
        ).first()

        if user_coupon:
            coupon = db.query(Coupon).filter(Coupon.id == user_coupon.coupon_id).first()
            if coupon and coupon.is_active:
                if price_result['total_price'] >= coupon.min_order_amount:
                    coupon_discount = coupon.value
                    user_coupon.is_used = True
                    user_coupon.used_at = datetime.utcnow()

    total_price = price_result['total_price']
    final_price = total_price - coupon_discount
    if final_price < 0:
        final_price = Decimal('0.00')

    db_order = Order(
        order_no=generate_order_no(),
        user_id=current_user.id,
        order_type=order_create.order_type,
        pickup_address=order_create.pickup_address,
        pickup_latitude=order_create.pickup_latitude,
        pickup_longitude=order_create.pickup_longitude,
        delivery_address=order_create.delivery_address,
        delivery_latitude=order_create.delivery_latitude,
        delivery_longitude=order_create.delivery_longitude,
        item_name=order_create.item_name,
        item_weight=order_create.item_weight,
        item_image=order_create.item_image,
        remark=order_create.remark,
        appointment_time=order_create.appointment_time,
        distance=price_result['distance'],
        base_price=price_result['base_price'],
        distance_price=price_result['distance_price'],
        weight_price=price_result['weight_price'],
        night_surcharge=price_result['night_surcharge'],
        weather_surcharge=price_result['weather_surcharge'],
        urgent_surcharge=price_result['urgent_surcharge'],
        total_price=total_price,
        coupon_discount=coupon_discount,
        final_price=final_price
    )

    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    return db_order


@router.get("", response_model=OrderListResponse)
def get_orders(
    status: Optional[OrderStatus] = Query(None),
    order_type: Optional[OrderType] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Order)

    if isinstance(current_user, User):
        query = query.filter(Order.user_id == current_user.id)
    elif isinstance(current_user, Rider):
        query = query.filter(Order.rider_id == current_user.id)

    if status:
        query = query.filter(Order.status == status)
    if order_type:
        query = query.filter(Order.order_type == order_type)

    total = query.count()
    orders = query.order_by(Order.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()

    return OrderListResponse(total=total, orders=orders)


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )

    if isinstance(current_user, User) and order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权查看该订单"
        )
    if isinstance(current_user, Rider) and order.rider_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权查看该订单"
        )

    return order


@router.put("/{order_id}/status", response_model=OrderResponse)
def update_order_status(
    order_id: int,
    status_update: OrderStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )

    if isinstance(current_user, User) and order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权操作该订单"
        )
    if isinstance(current_user, Rider) and order.rider_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权操作该订单"
        )

    valid_transitions = {
        OrderStatus.PENDING: [OrderStatus.ASSIGNED, OrderStatus.CANCELLED],
        OrderStatus.ASSIGNED: [OrderStatus.PICKED_UP, OrderStatus.CANCELLED],
        OrderStatus.PICKED_UP: [OrderStatus.DELIVERING],
        OrderStatus.DELIVERING: [OrderStatus.COMPLETED],
        OrderStatus.COMPLETED: [],
        OrderStatus.CANCELLED: [],
        OrderStatus.REFUNDING: []
    }

    current_status = order.status
    allowed_statuses = valid_transitions.get(current_status, [])

    if status_update.status not in allowed_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"订单状态不允许从 {current_status.value} 变更为 {status_update.status.value}"
        )

    if status_update.status == OrderStatus.CANCELLED:
        if current_status in [OrderStatus.PICKED_UP, OrderStatus.DELIVERING]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="订单已取件，无法取消"
            )
        order.cancel_reason = status_update.cancel_reason

    if status_update.status == OrderStatus.PICKED_UP:
        order.pickup_time = datetime.utcnow()

    if status_update.status == OrderStatus.DELIVERING:
        order.deliver_time = datetime.utcnow()

    if status_update.status == OrderStatus.COMPLETED:
        order.completed_time = datetime.utcnow()

        earning_result = pricing_calculator.calculate_rider_earning(order.final_price)
        earning = Earning(
            rider_id=order.rider_id,
            order_id=order.id,
            amount=order.final_price,
            platform_fee=earning_result['platform_fee'],
            actual_amount=earning_result['actual_amount']
        )
        db.add(earning)

        if order.rider_id:
            rider = db.query(Rider).filter(Rider.id == order.rider_id).first()
            if rider:
                rider.balance += earning_result['actual_amount']
                rider.total_orders += 1

        user = db.query(User).filter(User.id == order.user_id).first()
        if user:
            user.total_orders += 1

    order.status = status_update.status
    db.commit()
    db.refresh(order)
    return order


@router.post("/{order_id}/tracking")
def add_tracking(
    order_id: int,
    location: LocationUpdate,
    current_user: Rider = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, Rider):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )

    if order.rider_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权操作该订单"
        )

    tracking = OrderTracking(
        order_id=order_id,
        latitude=location.latitude,
        longitude=location.longitude
    )
    db.add(tracking)

    current_user.current_latitude = location.latitude
    current_user.current_longitude = location.longitude
    current_user.last_location_update = datetime.utcnow()

    db.commit()
    return {"message": "位置更新成功"}


@router.get("/{order_id}/tracking")
def get_tracking(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )

    if isinstance(current_user, User) and order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权查看"
        )
    if isinstance(current_user, Rider) and order.rider_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权查看"
        )

    tracking_list = db.query(OrderTracking).filter(
        OrderTracking.order_id == order_id
    ).order_by(OrderTracking.timestamp.asc()).all()

    return {
        "order_id": order_id,
        "tracking": [
            {
                "latitude": t.latitude,
                "longitude": t.longitude,
                "timestamp": t.timestamp
            }
            for t in tracking_list
        ]
    }


@router.post("/{order_id}/review", response_model=ReviewResponse)
def create_review(
    order_id: int,
    review_create: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, User):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )

    if order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权评价该订单"
        )

    if order.status != OrderStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="订单未完成，无法评价"
        )

    existing_review = db.query(Review).filter(
        Review.order_id == order_id
    ).first()
    if existing_review:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该订单已评价"
        )

    db_review = Review(
        order_id=order_id,
        user_id=current_user.id,
        rider_id=order.rider_id,
        rating=review_create.rating,
        content=review_create.content,
        images=review_create.images
    )
    db.add(db_review)

    if order.rider_id:
        rider = db.query(Rider).filter(Rider.id == order.rider_id).first()
        if rider:
            total_reviews = db.query(Review).filter(
                Review.rider_id == order.rider_id
            ).count()
            if total_reviews > 0:
                old_sum = rider.rating * total_reviews
                new_sum = old_sum + review_create.rating
                rider.rating = round(new_sum / (total_reviews + 1), 1)
            else:
                rider.rating = review_create.rating

    db.commit()
    db.refresh(db_review)
    return db_review


@router.post("/{order_id}/grab")
def grab_order(
    order_id: int,
    current_user: Rider = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, Rider):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    if current_user.status not in [Rider.RiderStatus.APPROVED, Rider.RiderStatus.ONLINE]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="您的账号未通过审核，无法接单"
        )

    if not current_user.is_online:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请先上线再接单"
        )

    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )

    if order.status != OrderStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该订单已被抢单"
        )

    active_orders = db.query(Order).filter(
        Order.rider_id == current_user.id,
        Order.status.in_([OrderStatus.ASSIGNED, OrderStatus.PICKED_UP, OrderStatus.DELIVERING])
    ).count()

    if active_orders >= 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="您当前的订单已达上限(3单)"
        )

    order.rider_id = current_user.id
    order.status = OrderStatus.ASSIGNED
    db.commit()
    db.refresh(order)
    return {"message": "抢单成功", "order": OrderResponse.model_validate(order)}


@router.get("/dispatch/available")
def get_available_orders(
    current_user: Rider = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, Rider):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    orders = db.query(Order).filter(
        Order.status == OrderStatus.PENDING
    ).order_by(Order.created_at.desc()).limit(20).all()

    return {
        "orders": [OrderResponse.model_validate(order) for order in orders]
    }
