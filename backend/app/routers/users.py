from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from uuid import UUID

from ..database import get_db
from ..models.user import User, UserRole
from ..schemas.user import UserCreate, UserUpdate, UserOut, UserSummary
from ..dependencies import get_current_user, require_role
from ..services.cache_service import CacheService
from ..services.auth_service import AuthService

router = APIRouter(prefix="/users", tags=["users"])
cache = CacheService()
auth_service = AuthService(cache)

USERS_TTL = 300


# ── Current user ──────────────────────────────────────────────────────────────

@router.get("/me", response_model=UserOut)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user


# ── List users (admin only) ───────────────────────────────────────────────────

@router.get("/", response_model=dict)
async def list_users(
    role: Optional[UserRole] = None,
    is_active: Optional[bool] = None,
    search: Optional[str] = Query(None, max_length=100),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.admin)),
):
    cache_key = f"users:{role}:{is_active}:{search}:{page}:{page_size}"
    cached = await cache.get(cache_key)
    if cached:
        return cached

    query = db.query(User)

    if role:
        query = query.filter(User.role == role)
    if is_active is not None:
        query = query.filter(User.is_active == is_active)
    if search:
        query = query.filter(
            User.username.ilike(f"%{search}%") |
            User.email.ilike(f"%{search}%")
        )

    total = query.count()
    users = query.offset((page - 1) * page_size).limit(page_size).all()

    result = {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": [UserOut.model_validate(u).model_dump(mode="json") for u in users],
    }
    await cache.set(cache_key, result, ttl=USERS_TTL)
    return result


# ── Get single user ───────────────────────────────────────────────────────────

@router.get("/{user_id}", response_model=UserOut)
async def get_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != UserRole.admin and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Access denied")

    cache_key = f"user:{user_id}"
    cached = await cache.get(cache_key)
    if cached:
        return cached

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    result = UserOut.model_validate(user).model_dump(mode="json")
    await cache.set(cache_key, result, ttl=USERS_TTL)
    return result


# ── Create user (admin only) ──────────────────────────────────────────────────

@router.post("/", response_model=UserOut, status_code=201)
async def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.admin)),
):
    existing = db.query(User).filter(
        (User.email == payload.email) | (User.username == payload.username)
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email or username already exists")

    user = User(
        email=payload.email,
        username=payload.username,
        hashed_password=auth_service.hash_password(payload.password),
        role=payload.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    await cache.delete_pattern("users:*")
    return user


# ── Update user ───────────────────────────────────────────────────────────────

@router.patch("/{user_id}", response_model=UserOut)
async def update_user(
    user_id: UUID,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != UserRole.admin and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    if current_user.role != UserRole.admin and payload.role is not None:
        raise HTTPException(status_code=403, detail="Cannot change your own role")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if payload.email and payload.email != user.email:
        if db.query(User).filter(User.email == payload.email).first():
            raise HTTPException(status_code=409, detail="Email already in use")
    if payload.username and payload.username != user.username:
        if db.query(User).filter(User.username == payload.username).first():
            raise HTTPException(status_code=409, detail="Username already in use")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)

    await cache.delete(f"user:{user_id}")
    await cache.delete_pattern("users:*")
    return user


# ── Deactivate user (admin only) ──────────────────────────────────────────────

@router.patch("/{user_id}/deactivate", response_model=UserOut)
async def deactivate_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.admin)),
):
    if current_user.id == user_id:
        raise HTTPException(status_code=400, detail="Cannot deactivate your own account")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = False
    db.commit()
    db.refresh(user)

    await cache.delete(f"user:{user_id}")
    await cache.delete_pattern("users:*")
    return user


# ── Reactivate user (admin only) ──────────────────────────────────────────────

@router.patch("/{user_id}/reactivate", response_model=UserOut)
async def reactivate_user(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.admin)),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = True
    db.commit()
    db.refresh(user)

    await cache.delete(f"user:{user_id}")
    await cache.delete_pattern("users:*")
    return user


# ── List agents (for ticket assignment dropdown) ──────────────────────────────

@router.get("/agents/list", response_model=List[UserSummary])
async def list_agents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cache_key = "users:agents"
    cached = await cache.get(cache_key)
    if cached:
        return cached

    agents = db.query(User).filter(
        User.role == UserRole.support_agent,
        User.is_active == True
    ).all()

    result = [UserSummary.model_validate(a).model_dump(mode="json") for a in agents]
    await cache.set(cache_key, result, ttl=USERS_TTL)
    return result