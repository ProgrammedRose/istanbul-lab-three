from abc import ABC, abstractmethod
from typing import Optional
from src.app.domain.entities.user import User


class UserRepository(ABC):
    @abstractmethod
    def get_by_username(self, username: str) -> Optional[User]:
        pass

    @abstractmethod
    def create(self, user: User) -> int:
        pass