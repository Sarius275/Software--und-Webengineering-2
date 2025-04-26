FROM python:3.13-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libmariadb-dev \
    pkg-config \
    gcc \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml .
RUN pip install --no-cache-dir uv && \
    uv pip install --system .

COPY . .

EXPOSE 8080

CMD ["python", "-u", "-m", "app.main"]