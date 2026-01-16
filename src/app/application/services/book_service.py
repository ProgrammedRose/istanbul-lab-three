
from typing import List
from src.app.application.ports.book_repository import BookRepository
from src.app.application.dto.book_dto import (
    BookCreateDTO,
    BookUpdateDTO,
    BookReadDTO
)
from src.app.domain.entities.book import Book
from src.app.domain.rules.role_rules import check_admin_role


# Сервис книжки
# Создает ее, добовляет, удаляет и обновляет книги, и еще есть гетер всех книг.

class BookService:

    def __init__(self, repository: BookRepository):
        self.repository = repository

    def get_all_books(self) -> List[BookReadDTO]:
        books = self.repository.get_all()
        return [
            BookReadDTO(
                id=book.id,
                title=book.title,
                author=book.author,
                price=book.price
            ) for book in books
        ]
    def update_book(self, book_id: int, dto: BookUpdateDTO, current_role: str = "admin") -> None:
        check_admin_role(current_role)
        book = Book(dto.title, dto.author, dto.price)
        self.repository.update(book_id, book)

    def delete_book(self, book_id: int, current_role: str = "admin") -> None:
        check_admin_role(current_role)
        self.repository.delete(book_id)