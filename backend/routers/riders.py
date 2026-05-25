from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
from models import Rider, RiderStatus, Order, OrderStatus, Review
from schemas import RiderResponse, RiderStatusUpdate, LocationUpdate, ReviewResponse
from routers.auth import get_current_user

router = APIRouter(prefix="/api/riders", tags=["骑手管理"])


@router.put("/status", response_model=RiderResponse)
def update_rider_status(
    status_update: RiderStatusUpdate,
    current_user: Rider = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, Rider):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    if current_user.status not in [RiderStatus.APPROVED, RiderStatus.ONLINE, RiderStatus.OFFLINE]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="您的账号未通过审核"
        )

    current_user.is_online = status_update.is_online
    if status_update.is_online:
        current_user.status = RiderStatus.ONLINE
    else:
        current_user.status = RiderStatus.OFFLINE

    db.commit()
    db.refresh(current_user)
    return current_user


@router.post("/location")
def update_rider_location(
    location: LocationUpdate,
    current_user: Rider = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, Rider):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    current_user.current_latitude = location.latitude
    current_user.current_longitude = location.longitude
    current_user.last_location_update = datetime.utcnow()

    db.commit()
    return {"message": "位置更新成功"}


@router.get("/orders/active")
def get_active_orders(
    current_user: Rider = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, Rider):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    active_statuses = [
        OrderStatus.ASSIGNED,
        OrderStatus.PICKED_UP,
        OrderStatus.DELIVERING
    ]

    orders = db.query(Order).filter(
        Order.rider_id == current_user.id,
        Order.status.in_(active_statuses)
    ).order_by(Order.created_at.desc()).all()

    return {
        "orders": [
            {
                "id": o.id,
                "order_no": o.order_no,
                "order_type": o.order_type.value,
                "status": o.status.value,
                "pickup_address": o.pickup_address,
                "delivery_address": o.delivery_address,
                "item_name": o.item_name,
                "final_price": float(o.final_price),
                "created_at": o.created_at
            }
            for o in orders
        ]
    }


@router.get("/reviews")
def get_rider_reviews(
    current_user: Rider = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, Rider):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    reviews = db.query(Review).filter(
        Review.rider_id == current_user.id
    ).order_by(Review.created_at.desc()).all()

    return {
        "reviews": [
            {
                "id": r.id,
                "order_id": r.order_id,
                "rating": r.rating,
                "content": r.content,
                "images": r.images,
                "created_at": r.created_at
            }
            for r in reviews
        ]
    }


@router.get("/{rider_id}", response_model=RiderResponse)
def get_rider_info(
    rider_id: int,
    db: Session = Depends(get_db)
):
    rider = db.query(Rider).filter(Rider.id == rider_id).first()
    if not rider:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="骑手不存在"
        )
    return rider
