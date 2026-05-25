from database import SessionLocal, engine, Base
from models import User, Rider, Coupon, UserRole, RiderStatus
from auth import hash_password
from datetime import datetime, timedelta
from decimal import Decimal


def init_db():
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        admin_user = db.query(User).filter(User.phone == "13800000000").first()
        if not admin_user:
            admin_user = User(
                phone="13800000000",
                password_hash=hash_password("123456"),
                nickname="管理员",
                role=UserRole.ADMIN
            )
            db.add(admin_user)
        
        test_user = db.query(User).filter(User.phone == "13900000000").first()
        if not test_user:
            test_user = User(
                phone="13900000000",
                password_hash=hash_password("123456"),
                nickname="测试用户",
                role=UserRole.USER,
                balance=Decimal("100.00")
            )
            db.add(test_user)
        
        test_rider = db.query(Rider).filter(Rider.phone == "13700000000").first()
        if not test_rider:
            test_rider = Rider(
                phone="13700000000",
                password_hash=hash_password("123456"),
                nickname="测试骑手",
                real_name="张三",
                id_card="110101199001011234",
                id_card_front="https://example.com/id_front.jpg",
                id_card_back="https://example.com/id_back.jpg",
                vehicle_type="电动车",
                vehicle_number="京A12345",
                status=RiderStatus.APPROVED,
                is_online=False,
                balance=Decimal("0.00"),
                current_latitude=39.9042,
                current_longitude=116.4074
            )
            db.add(test_rider)
        
        coupon1 = db.query(Coupon).filter(Coupon.code == "NEW10").first()
        if not coupon1:
            coupon1 = Coupon(
                code="NEW10",
                name="新人10元优惠券",
                type="fixed",
                value=Decimal("10.00"),
                min_order_amount=Decimal("20.00"),
                total_count=1000,
                used_count=0,
                start_date=datetime.utcnow(),
                end_date=datetime.utcnow() + timedelta(days=30)
            )
            db.add(coupon1)
        
        coupon2 = db.query(Coupon).filter(Coupon.code == "FIRST5").first()
        if not coupon2:
            coupon2 = Coupon(
                code="FIRST5",
                name="首单5元优惠",
                type="fixed",
                value=Decimal("5.00"),
                min_order_amount=Decimal("0.00"),
                total_count=500,
                used_count=0,
                start_date=datetime.utcnow(),
                end_date=datetime.utcnow() + timedelta(days=30)
            )
            db.add(coupon2)
        
        db.commit()
        print("数据库初始化完成！")
        print("测试用户账号: 13900000000 / 123456")
        print("测试骑手账号: 13700000000 / 123456")
        print("管理员账号: 13800000000 / 123456")
        
    except Exception as e:
        db.rollback()
        print(f"初始化失败: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
