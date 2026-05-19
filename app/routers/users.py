from fastapi import APIRouter, Depends
from ..schemas import User
from ..dependencies import get_current_user

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me", response_model=User)
def get_me(user: User = Depends(get_current_user)):
    return user

@router.get("/{user_id}", response_model=User)
def get_user(user_id: int, user: User = Depends(get_current_user)):
    # In a real app we would fetch user from DB, here we just echo for simplicity
    return User(id=user_id, role="user")
