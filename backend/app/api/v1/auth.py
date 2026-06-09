import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from jose import JWTError
from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.limiter import limiter
from app.core.redis_client import get_redis
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.models.user import User
from app.schemas.auth import (
    CompanyResponse,
    LoginRequest,
    RefreshResponse,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])

_REFRESH_COOKIE = "refresh_token"
_COOKIE_MAX_AGE = settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS * 86400


def _set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=_REFRESH_COOKIE,
        value=token,
        httponly=True,
        secure=not settings.DEBUG,
        samesite="lax",
        max_age=_COOKIE_MAX_AGE,
        path="/",
    )


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(key=_REFRESH_COOKIE, path="/")


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("3/minute")
async def register(
    request: Request,
    response: Response,
    data: RegisterRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    service = AuthService(db)
    user, company = await service.register(data)

    access_token = create_access_token(
        user_id=str(user.id),
        company_id=str(user.company_id),
        role=user.role.value,
    )
    refresh_token, _ = create_refresh_token(user_id=str(user.id))
    _set_refresh_cookie(response, refresh_token)

    return TokenResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user),
        company=CompanyResponse.model_validate(company),
    )


@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
async def login(
    request: Request,
    response: Response,
    data: LoginRequest,
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    service = AuthService(db)
    user, company = await service.authenticate(data)

    access_token = create_access_token(
        user_id=str(user.id),
        company_id=str(user.company_id),
        role=user.role.value,
    )
    refresh_token, _ = create_refresh_token(user_id=str(user.id))
    _set_refresh_cookie(response, refresh_token)

    return TokenResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user),
        company=CompanyResponse.model_validate(company),
    )


@router.post("/refresh", response_model=RefreshResponse)
async def refresh(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
) -> RefreshResponse:
    token = request.cookies.get(_REFRESH_COOKIE)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sesiune expirată")

    try:
        payload = decode_token(token)
    except JWTError:
        _clear_refresh_cookie(response)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token invalid")

    if payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token invalid")

    jti: str | None = payload.get("jti")
    user_id: str | None = payload.get("sub")

    if jti and await redis.get(f"blacklist:{jti}"):
        _clear_refresh_cookie(response)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token revocat")

    result = await db.execute(
        select(User).where(
            User.id == uuid.UUID(user_id),
            User.is_active == True,  # noqa: E712
        )
    )
    user = result.scalar_one_or_none()
    if not user:
        _clear_refresh_cookie(response)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Utilizator inexistent")

    if jti:
        await redis.setex(f"blacklist:{jti}", _COOKIE_MAX_AGE, "1")

    new_access_token = create_access_token(
        user_id=str(user.id),
        company_id=str(user.company_id),
        role=user.role.value,
    )
    new_refresh_token, _ = create_refresh_token(user_id=str(user.id))
    _set_refresh_cookie(response, new_refresh_token)

    return RefreshResponse(access_token=new_access_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    request: Request,
    response: Response,
    redis: Redis = Depends(get_redis),
) -> None:
    token = request.cookies.get(_REFRESH_COOKIE)
    if token:
        try:
            payload = decode_token(token)
            jti = payload.get("jti")
            if jti:
                await redis.setex(f"blacklist:{jti}", _COOKIE_MAX_AGE, "1")
        except JWTError:
            pass
    _clear_refresh_cookie(response)
