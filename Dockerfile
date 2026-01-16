FROM python:3.11-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV GRPC_PORT=50051

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    git \
    build-essential \
    netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

# Установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование прото файлов
COPY src/app/grpc/proto/ ./src/app/grpc/proto/

# Генерация gRPC кода с ПРАВИЛЬНЫМИ ПУТЯМИ
#RUN python -m grpc_tools.protoc \
#    -I./src/app/grpc/proto/ \
#    --python_out=./src/app/grpc/proto/ \
#    --grpc_python_out=./src/app/grpc/proto/ \
#    --pyi_out=./src/app/grpc/proto/ \
#    ./src/app/grpc/proto/*.proto

# РУЧНОЕ ИСПРАВЛЕНИЕ ИМПОРТОВ в сгенерированных файлах
RUN sed -i "s/import book_service_pb2/from src.app.grpc.proto import book_service_pb2/" ./src/app/grpc/proto/book_service_pb2_grpc.py && \
    sed -i "s/import purchase_service_pb2/from src.app.grpc.proto import purchase_service_pb2/" ./src/app/grpc/proto/purchase_service_pb2_grpc.py

# Копирование остального проекта
COPY . .

# Установка прав на выполнение скрипта
RUN chmod +x /app/entrypoint.sh

# Экспорт портов
EXPOSE 8000
EXPOSE 50051

# Команда запуска
ENTRYPOINT ["/app/entrypoint.sh"]
# Команда запуска (миграции будут применяться при запуске)
#ENTRYPOINT ["/app/entrypoint.sh"]
#CMD ["sh", "-c", "uvicorn src.app.main:app --host 0.0.0.0 --port 8000"]