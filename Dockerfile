# Используем официальный образ Python
FROM python:3.11-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем файл зависимостей
COPY requirements.txt .

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем proto файлы и генерируем код
COPY proto/ ./proto/
RUN python -m grpc_tools.protoc \
    -I./proto \
    --python_out=. \
    --grpc_python_out=. \
    ./proto/glossary.proto

# Копируем код приложения
COPY app/ ./app/

# Копируем клиент для тестирования
COPY client/ ./client/

# Создаем директорию для данных
RUN mkdir -p /app/data

# Открываем порт для gRPC
EXPOSE 50051

# Запускаем сервер
CMD ["python", "-m", "app.server"]
