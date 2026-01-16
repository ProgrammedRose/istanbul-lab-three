from sqlalchemy.orm import Session
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

from .models import BookDB, UserDB, Base
from .session import engine

load_dotenv()


def seed_database():
    """Загружает тестовые данные в базу при запуске приложения"""
    db = Session(engine)

    try:
        # Проверяем, есть ли уже данные
        if db.query(BookDB).count() == 0:
            print("Добавление тестовых данных для книг...")
            seed_books = [
                BookDB(title="Clean Code", author="Robert C. Martin", price=29.99),
                BookDB(title="The Pragmatic Programmer", author="David Thomas", price=35.50),
                BookDB(title="Design Patterns", author="Erich Gamma", price=45.00),
            ]
            db.add_all(seed_books)
            db.commit()
            print("Тестовые книги успешно добавлены")
        else:
            print("Книги уже существуют в базе")

        # Добавляем тестовых пользователей
        if db.query(UserDB).count() == 0:
            print("Добавление тестовых пользователей...")
            from passlib.context import CryptContext
            pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

            seed_users = [
                UserDB(
                    username="admin",
                    hashed_password=pwd_context.hash("admin"),
                    role="admin"
                ),
                UserDB(
                    username="user",
                    hashed_password=pwd_context.hash("user"),
                    role="user"
                ),
            ]
            db.add_all(seed_users)
            db.commit()
            print("Тестовые пользователи успешно добавлены")
        else:
            print("Пользователи уже существуют в базе")

    except Exception as e:
        print(f"Ошибка при добавлении тестовых данных: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()