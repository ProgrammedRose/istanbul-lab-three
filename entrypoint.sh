#!/bin/sh
set -e

# Устанавливаем PYTHONPATH для корректного поиска модулей
export PYTHONPATH=/app/src:/app:$PYTHONPATH

# Ждем готовности базы данных
echo "Waiting for PostgreSQL to start..."
while ! nc -z db 5432; do
  sleep 1
done
echo "PostgreSQL is ready!"

# Применяем миграции
echo "Applying database migrations..."
alembic upgrade head

# Проверяем наличие сгенерированных файлов (для отладки)
echo "Check generated protobuf files:"
ls -la /app/src/app/grpc/proto/

# Запускаем gRPC сервер в фоновом режиме
echo "Starting gRPC server..."
python -c "from src.app.grpc.server import start_grpc_server; start_grpc_server()" &

# Запускаем основное приложение
echo "Starting application..."
exec uvicorn src.app.main:app --host 0.0.0.0 --port 8000