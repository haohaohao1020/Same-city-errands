from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime
from decimal import Decimal
from database import get_db
from models import (
    User, Rider, Order, Payment, PaymentStatus, PaymentMethod,
    WalletRecord, Earning
)
from schemas import (
    PaymentCreate, PaymentResponse, WalletRecordResponse,
    EarningResponse, EarningStats
)
from routers.auth import get_current_user
import uuid

router = APIRouter(prefix="/api/payments", tags=["支付管理"])


def generate_transaction_id() -> str:
    return f"TXN{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"


@router.post("", response_model=PaymentResponse)
def create_payment(
    payment_create: PaymentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, User):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    order = db.query(Order).filter(Order.id == payment_create.order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )

    if order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权支付该订单"
        )

    if order.payment_status == PaymentStatus.PAID:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="订单已支付"
        )

    if payment_create.method == PaymentMethod.BALANCE:
        if current_user.balance < order.final_price:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="余额不足"
            )

    db_payment = Payment(
        order_id=order.id,
        user_id=current_user.id,
        amount=order.final_price,
        method=payment_create.method,
        status=PaymentStatus.PAID,
        transaction_id=generate_transaction_id(),
        paid_at=datetime.utcnow()
    )
    db.add(db_payment)

    if payment_create.method == PaymentMethod.BALANCE:
        current_user.balance -= order.final_price

    wallet_record = WalletRecord(
        user_id=current_user.id,
        type="pay",
        amount=order.final_price,
        balance=current_user.balance,
        description=f"订单支付 - {order.order_no}",
        order_id=order.id
    )
    db.add(wallet_record)

    order.payment_status = PaymentStatus.PAID
    order.payment_method = payment_create.method

    db.commit()
    db.refresh(db_payment)
    return db_payment


@router.get("", response_model=list)
def get_payments(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, User):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    payments = db.query(Payment).filter(
        Payment.user_id == current_user.id
    ).order_by(Payment.created_at.desc()).all()

    return [PaymentResponse.model_validate(p) for p in payments]


@router.post("/wallet/recharge")
def recharge_wallet(
    amount: float = Query(..., gt=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, User):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    recharge_amount = Decimal(str(amount))
    current_user.balance += recharge_amount

    wallet_record = WalletRecord(
        user_id=current_user.id,
        type="recharge",
        amount=recharge_amount,
        balance=current_user.balance,
        description="钱包充值"
    )
    db.add(wallet_record)
    db.commit()

    return {
        "message": "充值成功",
        "balance": current_user.balance,
        "recharge_amount": recharge_amount
    }


@router.get("/wallet/records", response_model=list)
def get_wallet_records(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, User):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    records = db.query(WalletRecord).filter(
        WalletRecord.user_id == current_user.id
    ).order_by(WalletRecord.created_at.desc()).all()

    return [WalletRecordResponse.model_validate(r) for r in records]


@router.get("/rider/earnings", response_model=list)
def get_rider_earnings(
    current_user: Rider = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, Rider):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    earnings = db.query(Earning).filter(
        Earning.rider_id == current_user.id
    ).order_by(Earning.created_at.desc()).all()

    return [EarningResponse.model_validate(e) for e in earnings]


@router.get("/rider/earnings/stats", response_model=EarningStats)
def get_rider_earnings_stats(
    current_user: Rider = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, Rider):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    today = datetime.utcnow().date()
    today_earnings = db.query(Earning).filter(
        Earning.rider_id == current_user.id,
        Earning.created_at >= today
    ).all()

    month_start = datetime.utcnow().replace(day=1)
    month_earnings = db.query(Earning).filter(
        Earning.rider_id == current_user.id,
        Earning.created_at >= month_start
    ).all()

    all_earnings = db.query(Earning).filter(
        Earning.rider_id == current_user.id
    ).all()

    today_orders = len(today_earnings)
    month_orders = len(month_earnings)
    total_orders = len(all_earnings)

    today_total = sum(e.actual_amount for e in today_earnings)
    month_total = sum(e.actual_amount for e in month_earnings)
    total_amount = sum(e.actual_amount for e in all_earnings)

    return EarningStats(
        today_earnings=today_total,
        month_earnings=month_total,
        total_earnings=total_amount,
        today_orders=today_orders,
        month_orders=month_orders,
        total_orders=total_orders
    )


@router.post("/rider/withdraw")
def rider_withdraw(
    amount: float = Query(..., gt=0),
    current_user: Rider = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, Rider):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    withdraw_amount = Decimal(str(amount))
    if current_user.balance < withdraw_amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="余额不足"
        )

    current_user.balance -= withdraw_amount
    db.commit()

    return {
        "message": "提现申请已提交",
        "withdraw_amount": withdraw_amount,
        "balance": current_user.balance
    }
