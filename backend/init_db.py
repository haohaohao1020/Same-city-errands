from database import SessionLocal, engine, Base
from models import User, Rider, Coupon, Address, Order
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
                role="admin"
            )
            db.add(admin_user)

        test_user = db.query(User).filter(User.phone == "13900000000").first()
        if not test_user:
            test_user = User(
                phone="13900000000",
                password_hash=hash_password("123456"),
                nickname="测试用户",
                role="user",
                balance=Decimal("500.00")
            )
            db.add(test_user)

        test_user2 = db.query(User).filter(User.phone == "13600000000").first()
        if not test_user2:
            test_user2 = User(
                phone="13600000000",
                password_hash=hash_password("123456"),
                nickname="小李",
                role="user",
                balance=Decimal("200.00")
            )
            db.add(test_user2)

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
                status="approved",
                is_online=True,
                balance=Decimal("150.00"),
                rating=4.8,
                total_orders=25,
                current_latitude=39.9042,
                current_longitude=116.4074
            )
            db.add(test_rider)

        test_rider2 = db.query(Rider).filter(Rider.phone == "13500000000").first()
        if not test_rider2:
            test_rider2 = Rider(
                phone="13500000000",
                password_hash=hash_password("123456"),
                nickname="小王骑手",
                real_name="李四",
                id_card="110101199202021234",
                id_card_front="https://example.com/id_front2.jpg",
                id_card_back="https://example.com/id_back2.jpg",
                vehicle_type="摩托车",
                vehicle_number="京B67890",
                status="approved",
                is_online=True,
                balance=Decimal("80.00"),
                rating=4.6,
                total_orders=18,
                current_latitude=39.9142,
                current_longitude=116.4174
            )
            db.add(test_rider2)

        db.flush()

        address1 = db.query(Address).filter(Address.user_id == test_user.id).first()
        if not address1:
            address1 = Address(
                user_id=test_user.id,
                name="测试用户",
                phone="13900000000",
                province="北京市",
                city="北京市",
                district="朝阳区",
                detail="建国路88号SOHO现代城A座",
                latitude=39.9087,
                longitude=116.4605,
                is_default=True
            )
            db.add(address1)

            address2 = Address(
                user_id=test_user.id,
                name="测试用户",
                phone="13900000000",
                province="北京市",
                city="北京市",
                district="海淀区",
                detail="中关村大街1号",
                latitude=39.9847,
                longitude=116.3058,
                is_default=False
            )
            db.add(address2)

        order1 = db.query(Order).filter(Order.order_no == "ERRTEST001").first()
        if not order1:
            order1 = Order(
                order_no="ERRTEST001",
                user_id=test_user.id,
                rider_id=test_rider.id,
                order_type="delivery",
                status="completed",
                pickup_address="北京市朝阳区建国路88号",
                pickup_latitude=39.9087,
                pickup_longitude=116.4605,
                delivery_address="北京市海淀区中关村大街1号",
                delivery_latitude=39.9847,
                delivery_longitude=116.3058,
                item_name="文件",
                item_weight=0.5,
                remark="请尽快送达",
                distance=8.5,
                base_price=Decimal("7.00"),
                distance_price=Decimal("13.00"),
                weight_price=Decimal("0.00"),
                night_surcharge=Decimal("0.00"),
                weather_surcharge=Decimal("0.00"),
                urgent_surcharge=Decimal("0.00"),
                total_price=Decimal("20.00"),
                coupon_discount=Decimal("0.00"),
                final_price=Decimal("20.00"),
                payment_status="paid",
                payment_method="balance",
                pickup_time=datetime.utcnow() - timedelta(hours=2),
                deliver_time=datetime.utcnow() - timedelta(hours=1),
                completed_time=datetime.utcnow() - timedelta(hours=1),
                created_at=datetime.utcnow() - timedelta(hours=3)
            )
            db.add(order1)

        order2 = db.query(Order).filter(Order.order_no == "ERRTEST002").first()
        if not order2:
            order2 = Order(
                order_no="ERRTEST002",
                user_id=test_user.id,
                order_type="buy",
                status="pending",
                pickup_address="北京市朝阳区三里屯",
                pickup_latitude=39.9368,
                pickup_longitude=116.4550,
                delivery_address="北京市朝阳区建国路88号",
                delivery_latitude=39.9087,
                delivery_longitude=116.4605,
                item_name="星巴克咖啡",
                item_weight=1.0,
                remark="大杯拿铁，少糖",
                distance=3.2,
                base_price=Decimal("8.00"),
                distance_price=Decimal("2.40"),
                weight_price=Decimal("0.00"),
                night_surcharge=Decimal("0.00"),
                weather_surcharge=Decimal("0.00"),
                urgent_surcharge=Decimal("3.12"),
                total_price=Decimal("13.52"),
                coupon_discount=Decimal("0.00"),
                final_price=Decimal("13.52"),
                created_at=datetime.utcnow()
            )
            db.add(order2)

        order3 = db.query(Order).filter(Order.order_no == "ERRTEST003").first()
        if not order3:
            order3 = Order(
                order_no="ERRTEST003",
                user_id=test_user2.id,
                order_type="pickup",
                status="pending",
                pickup_address="北京市丰台区快递网点",
                pickup_latitude=39.8585,
                pickup_longitude=116.2870,
                delivery_address="北京市西城区金融街",
                delivery_latitude=39.9147,
                delivery_longitude=116.3600,
                item_name="快递包裹",
                item_weight=3.0,
                remark="易碎物品，请小心",
                distance=5.8,
                base_price=Decimal("6.00"),
                distance_price=Decimal("7.60"),
                weight_price=Decimal("0.00"),
                night_surcharge=Decimal("0.00"),
                weather_surcharge=Decimal("0.00"),
                urgent_surcharge=Decimal("0.00"),
                total_price=Decimal("13.60"),
                coupon_discount=Decimal("5.00"),
                final_price=Decimal("8.60"),
                created_at=datetime.utcnow() - timedelta(minutes=30)
            )
            db.add(order3)

        order4 = db.query(Order).filter(Order.order_no == "ERRTEST004").first()
        if not order4:
            order4 = Order(
                order_no="ERRTEST004",
                user_id=test_user2.id,
                rider_id=test_rider2.id,
                order_type="queue",
                status="assigned",
                pickup_address="北京市东城区行政服务中心",
                pickup_latitude=39.9283,
                pickup_longitude=116.4163,
                delivery_address="北京市东城区行政服务中心",
                delivery_latitude=39.9283,
                delivery_longitude=116.4163,
                item_name="排队办理业务",
                item_weight=0,
                remark="需要排队2小时",
                distance=0,
                base_price=Decimal("5.00"),
                distance_price=Decimal("0.00"),
                weight_price=Decimal("0.00"),
                night_surcharge=Decimal("0.00"),
                weather_surcharge=Decimal("0.00"),
                urgent_surcharge=Decimal("0.00"),
                total_price=Decimal("25.00"),
                coupon_discount=Decimal("0.00"),
                final_price=Decimal("25.00"),
                payment_status="paid",
                payment_method="balance",
                created_at=datetime.utcnow() - timedelta(minutes=10)
            )
            db.add(order4)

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
                end_date=datetime.utcnow() + timedelta(days=30),
                is_active=True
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
                end_date=datetime.utcnow() + timedelta(days=30),
                is_active=True
            )
            db.add(coupon2)

        coupon3 = db.query(Coupon).filter(Coupon.code == "SAVE20").first()
        if not coupon3:
            coupon3 = Coupon(
                code="SAVE20",
                name="满50减20",
                type="fixed",
                value=Decimal("20.00"),
                min_order_amount=Decimal("50.00"),
                total_count=200,
                used_count=0,
                start_date=datetime.utcnow(),
                end_date=datetime.utcnow() + timedelta(days=15),
                is_active=True
            )
            db.add(coupon3)

        db.commit()
        print("=" * 50)
        print("数据库初始化完成！")
        print("=" * 50)
        print("\n测试账号：")
        print("-" * 30)
        print("【用户端】")
        print("  账号1: 13900000000 / 123456 (余额: ¥500)")
        print("  账号2: 13600000000 / 123456 (余额: ¥200)")
        print("\n【骑手端】")
        print("  骑手1: 13700000000 / 123456 (评分: 4.8, 余额: ¥150)")
        print("  骑手2: 13500000000 / 123456 (评分: 4.6, 余额: ¥80)")
        print("\n【管理员】")
        print("  账号: 13800000000 / 123456")
        print("\n测试订单：")
        print("-" * 30)
        print("  待抢单: 2个 (可在骑手端抢单)")
        print("  进行中: 1个 (骑手已接单)")
        print("  已完成: 1个")
        print("\n优惠券：")
        print("-" * 30)
        print("  NEW10: 新人10元券 (满20可用)")
        print("  FIRST5: 首单5元券 (无门槛)")
        print("  SAVE20: 满50减20券")
        print("=" * 50)

    except Exception as e:
        db.rollback()
        print(f"初始化失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
