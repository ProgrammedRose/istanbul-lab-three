import os
import threading
from fastapi import FastAPI, Request, Depends, Form, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.status import HTTP_303_SEE_OTHER
from dotenv import load_dotenv
from sqlalchemy.orm import Session

# gRPC server
from src.app.grpc.server import start_grpc_server

# API routers
from src.app.web.api.books import router as books_api_router
from src.app.web.api.purchases import router as purchases_api_router
from src.app.web.api.auth import router as auth_api_router

# dependencies
from src.app.web.dependencies import get_book_service, get_purchase_service, get_db
from src.app.web.security import get_current_user

# application services
from src.app.application.services.book_service import BookService
from src.app.application.services.purchase_service import PurchaseService

# DTO
from src.app.application.dto.purchase_dto import PurchaseCreateDTO

# DB initialization
from src.app.infrastructure.db.base import Base
from src.app.infrastructure.db.session import engine, SessionLocal
from src.app.infrastructure.db.models import BookDB, PurchaseDB, UserDB  # noqa: F401
from src.app.infrastructure.db.seed import seed_database  # noqa: F401

import os
import threading
from dotenv import load_dotenv

# Сначала загружаем переменные окружения
load_dotenv()

# Применяем миграции ДО импорта других модулей
from src.app.infrastructure.db.base import Base
from src.app.infrastructure.db.session import engine
from src.app.infrastructure.db.models import BookDB, PurchaseDB, UserDB

# Создаем таблицы если они еще не существуют
Base.metadata.create_all(bind=engine)

# Применяем миграции Alembic
from alembic.config import Config
from alembic import command

def apply_migrations():
    alembic_cfg = Config("alembic.ini")
    command.upgrade(alembic_cfg, "head")

apply_migrations()

# Теперь импортируем остальные модули
from fastapi import FastAPI, Request, Depends, Form, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.status import HTTP_303_SEE_OTHER
from sqlalchemy.orm import Session

# gRPC server
from src.app.grpc.server import start_grpc_server

# Seed database with test data
seed_database()

app = FastAPI(
    title="Bookstore Application",
    description="Lab 03 - WEB Techs with PostgreSQL, Roles and gRPC",
    version="3.0.0"
)

# Include API routers
app.include_router(auth_api_router)
app.include_router(
    books_api_router,
    dependencies=[Depends(get_current_user)]
)
app.include_router(
    purchases_api_router,
    dependencies=[Depends(get_current_user)]
)

templates = Jinja2Templates(directory="src/app/web/views")

@app.get("/web/books", response_class=HTMLResponse)
def web_books(
    request: Request,
    service: BookService = Depends(get_book_service),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    books = service.get_all_books()
    return templates.TemplateResponse(
        "books.html",
        {"request": request, "books": books, "user": current_user}
    )

@app.get("/web/purchase", response_class=HTMLResponse)
def web_purchase_form(
    request: Request,
    service: BookService = Depends(get_book_service),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    books = service.get_all_books()
    return templates.TemplateResponse(
        "purchase.html",
        {"request": request, "books": books, "user": current_user}
    )

@app.post("/web/purchase")
def web_create_purchase(
    book_id: int = Form(...),
    quantity: int = Form(...),
    purchase_service: PurchaseService = Depends(get_purchase_service),
    current_user: dict = Depends(get_current_user)
):
    dto = PurchaseCreateDTO(book_id=book_id, quantity=quantity)

    try:
        purchase_service.create_purchase(dto, current_role=current_user["role"])
    except ValueError as e:
        return HTMLResponse(
            f"<h3>Error: {e}</h3><a href='/web/purchase'>Back</a>",
            status_code=400
        )

    return RedirectResponse(
        url="/web/purchases",
        status_code=HTTP_303_SEE_OTHER
    )

@app.get("/web/purchases", response_class=HTMLResponse)
def web_purchases(
    request: Request,
    service: PurchaseService = Depends(get_purchase_service),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    purchases = service.get_all_purchases()
    return templates.TemplateResponse(
        "purchases.html",
        {"request": request, "purchases": purchases, "user": current_user}
    )

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(
        url="/web/books",
        status_code=HTTP_303_SEE_OTHER
    )

# Запуск gRPC сервера в отдельном потоке
grpc_thread = threading.Thread(target=start_grpc_server, daemon=True)
grpc_thread.start()

@app.on_event("shutdown")
def shutdown_event():
    print("Shutting down gRPC server...")