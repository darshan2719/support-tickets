from fastapi import APIRouter, Depends, HTTPException, Response, Cookie
from sqlalchemy.orm import Session
from typing import Optional

from ..database import get_db
from ..models.user import User, UserRole
from ..schemas.auth import LoginRequest
from ..schemas.user import UserCreate, UserOut
from ..services.auth_service import AuthService
from ..services.cache_service import CacheService
from ..dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])
cache = CacheService()
auth_service = AuthService(cache)


@router.post("/login")
async def login(
    payload: LoginRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    try:
        user = db.query(User).filter(User.email == payload.email).first()
        if not user:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        if not auth_service.verify_password(payload.password, user.hashed_password):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        if not user.is_active:
            raise HTTPException(status_code=403, detail="Account is deactivated")

        from ..config import settings
        session_id = await auth_service.create_session(
            str(user.id),
            ttl_seconds=settings.SESSION_TTL_SECONDS
        )
        response.set_cookie(
            key="session_id",
            value=session_id,
            httponly=True,
            samesite="lax",
            max_age=settings.SESSION_TTL_SECONDS
        )
        return {
            "message": "Logged in",
            "role": user.role,
            "user_id": str(user.id),
            "username": user.username
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/register", response_model=UserOut)
async def register(
    payload: UserCreate,
    db: Session = Depends(get_db)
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
        role=UserRole.viewer,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/logout")
async def logout(
    response: Response,
    session_id: Optional[str] = Cookie(default=None)
):
    if session_id:
        await auth_service.destroy_session(session_id)
    response.delete_cookie("session_id")
    return {"message": "Logged out"}


@router.get("/session")
async def check_session(
    session_id: Optional[str] = Cookie(default=None)
):
    if not session_id:
        return {"authenticated": False}
    session = await auth_service.get_session(session_id)
    if not session:
        return {"authenticated": False}
    return {"authenticated": True, "session": session}

@router.get("/superset-token")
async def get_superset_token(
    current_user: User = Depends(get_current_user)
):
    import requests

    SUPERSET_URL   = "http://localhost:8088"
    SUPERSET_ADMIN = "admin"
    SUPERSET_PASS  = "admin123"
    DASHBOARD_ID   = "1fc42189-8526-4341-9f28-bc2adf9f234f"

    try:
        login_res = requests.post(
            SUPERSET_URL + "/api/v1/security/login",
            json={
                "username": SUPERSET_ADMIN,
                "password": SUPERSET_PASS,
                "provider": "db",
                "refresh": True
            },
            timeout=10
        )

        if login_res.status_code != 200:
            raise HTTPException(
                status_code=500,
                detail="Superset login failed: " + login_res.text
            )

        access_token = login_res.json().get("access_token")

        csrf_res = requests.get(
            SUPERSET_URL + "/api/v1/security/csrf_token/",
            headers={"Authorization": "Bearer " + access_token},
            timeout=10
        )

        csrf_token = csrf_res.json().get("result")

        guest_res = requests.post(
            SUPERSET_URL + "/api/v1/security/guest_token/",
            json={
                "user": {
                    "username": current_user.username,
                    "first_name": current_user.username,
                    "last_name": ""
                },
                "resources": [
                    {
                        "type": "dashboard",
                        "id": DASHBOARD_ID
                    }
                ],
                "rls": []
            },
            headers={
                "Authorization": "Bearer " + access_token,
                "X-CSRFToken": csrf_token,
                "Referer": SUPERSET_URL,
                "Content-Type": "application/json"
            },
            timeout=10
        )

        if guest_res.status_code != 200:
            raise HTTPException(
                status_code=500,
                detail="Guest token failed: " + guest_res.text
            )

        guest_token = guest_res.json().get("token")

        return {"token": guest_token}

    except HTTPException:
        raise
    except requests.exceptions.ConnectionError:
        raise HTTPException(
            status_code=500,
            detail="Cannot connect to Superset at " + SUPERSET_URL
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))