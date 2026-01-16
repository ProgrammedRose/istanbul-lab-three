from fastapi import Depends, HTTPException, status
from src.app.web.security import get_current_user

def admin_required(current_user: dict = Depends(get_current_user)):
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can access this endpoint"
        )
    return current_user

def user_or_admin_required(current_user: dict = Depends(get_current_user)):
    if current_user.get("role") not in ["user", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only authorized users can access this endpoint"
        )
    return current_user