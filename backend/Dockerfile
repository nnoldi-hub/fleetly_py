FROM python:3.12-slim

WORKDIR /app

# Instalare dependențe sistem
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Instalare poetry
RUN pip install --no-cache-dir poetry==1.8.3

# Copiere fișiere dependențe
COPY pyproject.toml poetry.lock* ./

# Instalare dependențe Python (fără dev în producție)
RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi

# Copiere cod sursă
COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
