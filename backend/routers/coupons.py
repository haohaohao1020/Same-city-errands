from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from database import get_db
from models import User, Coupon, UserCoupon
from schemas import CouponResponse, UserCouponResponse
from routers.auth import get_current_user

router = APIRouter(prefix="/api/coupons", tags=["优惠券管理"])


@router.get("", response_model=list)
def get_available_coupons(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, User):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    coupons = db.query(Coupon).filter(
        Coupon.is_active == True,
        Coupon.end_date >= datetime.utcnow(),
        Coupon.used_count < Coupon.total_count
    ).all()

    return [CouponResponse.model_validate(c) for c in coupons]


@router.post("/{coupon_id}/claim")
def claim_coupon(
    coupon_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, User):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    coupon = db.query(Coupon).filter(Coupon.id == coupon_id).first()
    if not coupon:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="优惠券不存在"
        )

    if not coupon.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="优惠券已失效"
        )

    if coupon.end_date and coupon.end_date < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="优惠券已过期"
        )

    if coupon.used_count >= coupon.total_count:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="优惠券已领完"
        )

    existing = db.query(UserCoupon).filter(
        UserCoupon.user_id == current_user.id,
        UserCoupon.coupon_id == coupon_id,
        UserCoupon.is_used == False
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="您已领取该优惠券"
        )

    user_coupon = UserCoupon(
        user_id=current_user.id,
        coupon_id=coupon_id
    )
    db.add(user_coupon)

    coupon.used_count += 1
    db.commit()

    return {"message": "领取成功"}


@router.get("/my", response_model=list)
def get_my_coupons(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, User):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    user_coupons = db.query(UserCoupon).filter(
        UserCoupon.user_id == current_user.id,
        UserCoupon.is_used == False
    ).all()

    result = []
    for uc in user_coupons:
        coupon = db.query(Coupon).filter(Coupon.id == uc.coupon_id).first()
        if coupon:
            result.append({
                "id": uc.id,
                "user_id": uc.user_id,
                "coupon_id": uc.coupon_id,
                "coupon": CouponResponse.model_validate(coupon),
                "is_used": uc.is_used,
                "created_at": uc.created_at
            })

    return result
