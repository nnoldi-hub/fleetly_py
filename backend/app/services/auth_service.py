import re
import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password, verify_password
from app.models.company import Company
from app.models.user import User, UserRole
from app.schemas.auth import LoginRequest, RegisterRequest


def _generate_slug(name: str) -> str:
    slug = name.lower().strip()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_]+", "-", slug)
    slug = re.sub(r"-+", "-", slug)
    return slug.strip("-")[:80]


class AuthService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def register(self, data: RegisterRequest) -> tuple[User, Company]:
        existing = await self.db.execute(select(User).where(User.email == data.email))
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Adresa de email este deja înregistrată",
            )

        base_slug = _generate_slug(data.company_name)
        slug = base_slug
        counter = 1
        while True:
            result = await self.db.execute(select(Company).where(Company.slug == slug))
            if not result.scalar_one_or_none():
                break
            slug = f"{base_slug}-{counter}"
            counter += 1

        company = Company(id=uuid.uuid4(), name=data.company_name.strip(), slug=slug)
        self.db.add(company)
        await self.db.flush()

        user = User(
            id=uuid.uuid4(),
            email=data.email,
            full_name=data.full_name,
            hashed_password=hash_password(data.password),
            role=UserRole.ADMIN,
            company_id=company.id,
        )
        self.db.add(user)
        await self.db.flush()
        return user, company

    async def authenticate(self, data: LoginRequest) -> tuple[User, Company]:
        result = await self.db.execute(
            select(User).where(
                User.email == data.email,
                User.is_active == True,  # noqa: E712
            )
        )
        user = result.scalar_one_or_none()
        if not user or not verify_password(data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Email sau parolă incorectă",
            )

        company_result = await self.db.execute(
            select(Company).where(Company.id == user.company_id)
        )
        company = company_result.scalar_one()
        return user, company
