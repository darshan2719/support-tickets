from fastapi import Depends, HTTPException, Cookie
from sqlalchemy.orm import Session
from .database import get_db
from .models.user import User, UserRole
from .services.cache_service import CacheService
from .services.auth_service import AuthService

cache = CacheService()
auth_service = AuthService(cache)

async def get_current_user(
    session_id: str = Cookie(default=None),
    db: Session = Depends(get_db)
) -> User:
    if not session_id:
        raise HTTPException(status_code=401, detail="Not authenticated")
    session = await auth_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=401, detail="Session expired")
    user = db.query(User).filter(User.id == session["user_id"]).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

def require_role(*roles: UserRole):
    async def check(current_user: User = Depends(get_current_user)):
        if current_user.role not in roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return current_user
    return check