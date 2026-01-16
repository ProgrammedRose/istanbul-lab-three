import grpc
from src.app.grpc.proto import book_service_pb2
from src.app.grpc.proto import book_service_pb2_grpc

from src.app.application.services.book_service import BookService as BookApplicationService
from src.app.infrastructure.db.session import SessionLocal
from src.app.web.dependencies import get_book_service


class BookService(book_service_pb2_grpc.BookServiceServicer):
    def __init__(self):
        self.db = SessionLocal()
        self.service = get_book_service(self.db)

    def GetBooks(self, request, context):
        try:
            books = self.service.get_all_books()
            return book_service_pb2.GetBooksResponse(
                books=[
                    book_service_pb2.Book(
                        id=book.id,
                        title=book.title,
                        author=book.author,
                        price=book.price
                    ) for book in books
                ]
            )
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return book_service_pb2.GetBooksResponse()

    def CreateBook(self, request, context):
        try:
            from src.app.application.dto.book_dto import BookCreateDTO

            dto = BookCreateDTO(
                title=request.title,
                author=request.author,
                price=request.price
            )
            book_id = self.service.add_book(dto)
            return book_service_pb2.CreateBookResponse(id=book_id)
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return book_service_pb2.CreateBookResponse()

    def DeleteBook(self, request, context):
        try:
            self.service.delete_book(request.book_id)
            return book_service_pb2.DeleteBookResponse()
        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return book_service_pb2.DeleteBookResponse()