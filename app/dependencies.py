from fastapi import Header, HTTPException, Depends
from .schemas import User
from .storage import get_storage

def get_current_user(
    x_user_id: str = Header(None, alias="X-User-Id"),
    x_user_role: str = Header("user", alias="X-User-Role")
) -> User:
    if not x_user_id:
        raise HTTPException(status_code=401, detail="X-User-Id header missing")
    
    try:
        user_id = int(x_user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="X-User-Id must be an integer")
    
    return User(id=user_id, role=x_user_role)

def require_admin(user: User = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin role required")
    return user
