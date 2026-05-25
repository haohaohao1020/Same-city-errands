from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from datetime import timedelta
from database import get_db
from models import User, Rider, UserRole
from schemas import (
    UserCreate, UserLogin, UserResponse, UserUpdate,
    RiderCreate, RiderResponse, Token
)
from auth import hash_password, verify_password, create_access_token, decode_access_token
from config import settings

router = APIRouter(prefix="/api/auth", tags=["认证"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    user_type = payload.get("type")
    user_id = payload.get("sub")
    if user_id is None:
        raise credentials_exception

    if user_type == "user":
        user = db.query(User).filter(User.id == int(user_id)).first()
    else:
        user = db.query(Rider).filter(Rider.id == int(user_id)).first()

    if user is None:
        raise credentials_exception
    return user


def get_current_user_type(token: str = Depends(oauth2_scheme)) -> str:
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无法验证凭据"
        )
    return payload.get("type", "user")


@router.post("/register/user", response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.phone == user.phone).first()
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="手机号已注册"
        )

    db_user = User(
        phone=user.phone,
        password_hash=hash_password(user.password),
        nickname=user.nickname or f"用户{user.phone[-4:]}",
        role=UserRole.USER
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@router.post("/register/rider", response_model=RiderResponse)
def register_rider(rider: RiderCreate, db: Session = Depends(get_db)):
    db_rider = db.query(Rider).filter(Rider.phone == rider.phone).first()
    if db_rider:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="手机号已注册"
        )

    db_rider = Rider(
        phone=rider.phone,
        password_hash=hash_password(rider.password),
        nickname=rider.nickname or f"骑手{rider.phone[-4:]}",
        real_name=rider.real_name,
        id_card=rider.id_card,
        id_card_front=rider.id_card_front,
        id_card_back=rider.id_card_back,
        driver_license=rider.driver_license,
        vehicle_type=rider.vehicle_type,
        vehicle_number=rider.vehicle_number,
        role=UserRole.RIDER
    )
    db.add(db_rider)
    db.commit()
    db.refresh(db_rider)
    return db_rider


@router.post("/login", response_model=Token)
def login(user_login: UserLogin, db: Session = Depends(get_db)):
    if user_login.role == UserRole.USER:
        user = db.query(User).filter(User.phone == user_login.phone).first()
        user_type = "user"
    else:
        user = db.query(Rider).filter(Rider.phone == user_login.phone).first()
        user_type = "rider"

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="手机号或密码错误"
        )

    if not verify_password(user_login.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="手机号或密码错误"
        )

    access_token_expires = timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    access_token = create_access_token(
        data={"sub": str(user.id), "type": user_type},
        expires_delta=access_token_expires
    )
    return Token(
        access_token=access_token,
        user_type=user_type,
        user_id=user.id
    )


@router.get("/me/user", response_model=UserResponse)
def get_user_profile(current_user: User = Depends(get_current_user)):
    if not isinstance(current_user, User):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    return current_user


@router.get("/me/rider", response_model=RiderResponse)
def get_rider_profile(current_user: Rider = Depends(get_current_user)):
    if not isinstance(current_user, Rider):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    return current_user


@router.put("/me/user", response_model=UserResponse)
def update_user_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not isinstance(current_user, User):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )

    if user_update.nickname:
        current_user.nickname = user_update.nickname
    if user_update.avatar:
        current_user.avatar = user_update.avatar

    db.commit()
    db.refresh(current_user)
    return current_user
