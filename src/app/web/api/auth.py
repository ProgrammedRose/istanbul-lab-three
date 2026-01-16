from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from src.app.web.security import create_access_token
from src.app.application.services.auth_service import AuthService
from src.app.web.dependencies import get_auth_service

router = APIRouter(
    tags=["Authentication"]
)


@router.post("/token")
def login_for_access_token(
        form_data: OAuth2PasswordRequestForm = Depends(),
        auth_service: AuthService = Depends(get_auth_service)
):
    user = auth_service.authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Создаем токен с информацией о роли
    access_token = create_access_token(
        data={
            "sub": user.username,
            "role": user.role
        }
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role
    }