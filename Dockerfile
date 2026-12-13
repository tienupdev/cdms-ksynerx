FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY config ./config
COPY src ./src
COPY vietful_emulator ./vietful_emulator

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8080"]
