from typing import Optional
from sqlalchemy.orm import Session
from src.app.application.ports.user_repository import UserRepository
from src.app.domain.entities.user import User
from src.app.infrastructure.db.models import UserDB


class SQLAlchemyUserRepository(UserRepository):
    def __init__(self, db: Session):
        self.db = db

    def get_by_username(self, username: str) -> Optional[User]:
        user_db = self.db.query(UserDB).filter(UserDB.username == username).first()
        if not user_db:
            return None
        return User(
            id=user_db.id,
            username=user_db.username,
            hashed_password=user_db.hashed_password,
            role=user_db.role
        )

    def create(self, user: User) -> int:
        db_user = UserDB(
            username=user.username,
            hashed_password=user.hashed_password,
            role=user.role
        )
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user.id