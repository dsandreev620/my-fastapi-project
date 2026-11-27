FROM python:3.11-slim

WORKDIR /app

# Копирование файла зависимостей и их установка
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование исходного кода приложения в контейнер
COPY . .

# Создание директории для хранения базы данных
RUN mkdir -p /app/data

# Объявление тома для сохранения данных между запусками
VOLUME ["/app/data"]

# Открытие порта для приема запросов
EXPOSE 80

# Команда запуска сервера Uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "80"]