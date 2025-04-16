FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libmariadb-dev \
    pkg-config \
    gcc \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8080

CMD ["python", "-u", "-m", "app.main"]