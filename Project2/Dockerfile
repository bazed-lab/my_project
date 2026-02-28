FROM python:3.11-slim

WORKDIR /app

# Копируем requirements.txt из текущей папки (Project2)
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь остальной код из текущей папки
COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]