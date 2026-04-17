FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.lock requirements-dev.txt ./
COPY apps/server/requirements.txt apps/server/requirements.txt
COPY packages/core/requirements.txt packages/core/requirements.txt

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r apps/server/requirements.txt -c requirements.lock && \
    pip install --no-cache-dir -r packages/core/requirements.txt -c requirements.lock

COPY . .

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "apps.server.main:app", "--host", "0.0.0.0", "--port", "8000"]
