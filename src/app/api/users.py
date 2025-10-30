from fastapi import APIRouter, status, Depends, HTTPException, Response, Request, Query
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from ..models.user import User
from ..schemas.user import UserCreate, UserRead, UserEdit, UserChangePassword
from ..db.database import get_session
from ..services.user_service import get_user_by_email, get_user_by_phone, create_user
from ..services.security import verify_password, create_access_token, hash_password, is_admin

MAX_PAGE_SIZE = 20

router = APIRouter(prefix='/users', tags=['Users'])


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED
)
async def register_user(
        user_in: UserCreate,
        db: AsyncSession = Depends(get_session)
):
    if await get_user_by_email(db, user_in.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email уже зарегистрирован"
        )
    if await get_user_by_phone(db, user_in.phone_number):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пользователь с таким номером уже зарегистрирован"
        )

    try:
        new_user = await create_user(db, user_in)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    return new_user


@router.post("/login")
async def login(
        response: Response,
        form_data: OAuth2PasswordRequestForm = Depends(),
        db: AsyncSession = Depends(get_session)
):
    result = await db.execute(select(User).where(User.email == form_data.username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=401, detail='Invalid credentials')

    token = create_access_token({"sub": user.email})
    response.set_cookie(key="access_token", value=token, httponly=True)
    return {"message": "Login successful"}


@router.get("/me", response_model=UserRead)
async def get_me(request: Request, db: AsyncSession = Depends(get_session)):
    email = getattr(request.state, "user", None)
    if not email:
        raise HTTPException(status_code=401, detail="Unauthorized")
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return user


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(response: Response):
    response.delete_cookie(key="access_token")
    return {"message": "Logged out successfully"}


@router.get("/", response_model=List[UserRead])
async def get_all_users(
        page: int = Query(1, ge=1),
        db: AsyncSession = Depends(get_session),
        _: None = Depends(is_admin)):
    offset = (page - 1) * MAX_PAGE_SIZE

    result = await db.execute(select(User).offset(offset).limit(MAX_PAGE_SIZE))
    users = result.scalars().all()
    return users


@router.get("/verify")
async def verify_email(token: str, db: AsyncSession = Depends(get_session)):
    result = await db.execute(select(User).where(User.email_confirm_token == token))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid token")

    user.email_confirmed = True
    user.email_confirm_token = None
    await db.commit()

    return {"message": "Email verified successfully"}


@router.patch(
    "/me",
    response_model=UserEdit,
    status_code=status.HTTP_200_OK)
async def edit_me(user_update: UserEdit, request: Request, db: AsyncSession = Depends(get_session)):
    email = getattr(request.state, "user", None)
    if not email:
        raise HTTPException(status_code=401, detail="Unauthorized")
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    data = user_update.dict(exclude_unset=True)

    if "email" in data:
        existing = await get_user_by_email(db, data["email"])
        if existing:
            raise HTTPException(status_code=400, detail="Email уже зарегистрирован")

    if "phone_number" in data:
        existing = await get_user_by_phone(db, data["phone_number"])
        if existing:
            raise HTTPException(status_code=400, detail="Номер уже зарегистирован")

    for field, value in data.items():
        setattr(user, field, value)

    await db.commit()
    await db.refresh(user)

    return user


@router.patch("/me/change_password", status_code=status.HTTP_200_OK)
async def change_password(
        user_change_password: UserChangePassword,
        request: Request,
        db: AsyncSession = Depends(get_session)
):
    email = getattr(request.state, "user", None)
    if not email:
        raise HTTPException(status_code=401, detail="Unauthorized")
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    if not verify_password(user_change_password.old_password, user.password):
        raise HTTPException(status_code=400, detail="Неверный старый пароль")

    if verify_password(user_change_password.new_password, user.password):
        raise HTTPException(status_code=400, detail="Новый пароль совпадает со старым")

    user.password = hash_password(user_change_password.new_password)

    await db.commit()
    return {"message": "Пароль успешно изменен"}


@router.delete("/me", status_code=status.HTTP_200_OK)
async def delete_user(
        request: Request,
        db: AsyncSession = Depends(get_session)
):
    email = getattr(request.state, "user", None)
    if not email:
        raise HTTPException(status_code=401, detail="Unauthorized")
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    await db.delete(user)
    await db.commit()

    return {"message": "Пользователь успешно удален"}


@router.get("/{user_id}", response_model=UserRead)
async def get_user_by_id(
        user_id: int,
        db: AsyncSession = Depends(get_session),
        _: None = Depends(is_admin)
):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    return user
