from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from src.app.web.schemas.purchase import (
    PurchaseCreateSchema,
    PurchaseReadSchema
)
from src.app.web.dependencies import get_purchase_service
from src.app.application.services.purchase_service import PurchaseService
from src.app.application.dto.purchase_dto import PurchaseCreateDTO
from src.app.web.role_checker import user_or_admin_required
from src.app.web.security import get_current_user

router = APIRouter(
    prefix="/api/purchases",
    tags=["Purchases"]
)

@router.get("", response_model=List[PurchaseReadSchema])
def get_purchases(
    service: PurchaseService = Depends(get_purchase_service),
    current_user: dict = Depends(get_current_user)  # Требует аутентификацию
):
    return service.get_all_purchases()

@router.post("", status_code=status.HTTP_201_CREATED)
def create_purchase(
    schema: PurchaseCreateSchema,
    service: PurchaseService = Depends(get_purchase_service),
    current_user: dict = Depends(user_or_admin_required)  # Только для авторизованных
):
    dto = PurchaseCreateDTO(**schema.model_dump())
    try:
        service.create_purchase(dto)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))