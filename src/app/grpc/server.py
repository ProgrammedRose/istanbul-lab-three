import grpc
from concurrent import futures
import time
import os
from dotenv import load_dotenv

from src.app.grpc.services.book_service import BookService
from src.app.grpc.services.purchase_service import PurchaseService
from src.app.grpc.proto import book_service_pb2_grpc
from src.app.grpc.proto import purchase_service_pb2_grpc

load_dotenv()


def start_grpc_server():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))

    # Добавляем сервисы
    book_service_pb2_grpc.add_BookServiceServicer_to_server(BookService(), server)
    purchase_service_pb2_grpc.add_PurchaseServiceServicer_to_server(PurchaseService(), server)

    # Получаем порт из переменной окружения или используем стандартный
    grpc_port = os.getenv("GRPC_PORT", "50051")
    server.add_insecure_port(f"[::]:{grpc_port}")

    server.start()
    print(f"gRPC server started on port {grpc_port}")
    server.wait_for_termination()