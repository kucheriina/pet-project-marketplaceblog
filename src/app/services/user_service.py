import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from passlib.context import CryptContext    # noqa: F401
from ..models.category import Category  # noqa: F401
from ..models.article import Article    # noqa: F401
from ..models.user import User
from ..schemas.user import UserCreate
import uuid
from ..tasks.email import send_confirmation_email
from .security import hash_password


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def get_user_by_phone(db: AsyncSession, phone_number: str) -> User | None:
    result = await db.execute(select(User).where(User.phone_number == phone_number))
    return result.scalar_one_or_none()


async def create_user(db: AsyncSession, user_in: UserCreate) -> User:
    if await get_user_by_email(db, user_in.email):
        raise ValueError("Этот email уже зарегистрирован")
    if await get_user_by_phone(db, user_in.phone_number):
        raise ValueError("Пользователь с таким номером уже зарегистрирован")

    hashed = hash_password(user_in.password)
    new_user = User(
        email=user_in.email,
        password=hashed,
        phone_number=user_in.phone_number,
        name=user_in.name,
        email_confirmed=False,
        email_confirm_token=str(uuid.uuid4()),
        email_confirm_sent_at=datetime.datetime.now(datetime.UTC),
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    send_confirmation_email.delay(new_user.email, new_user.email_confirm_token)

    return new_user
