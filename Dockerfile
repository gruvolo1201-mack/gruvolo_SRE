# Dockerfile para as aplicações Python (Ingestor e Streamlit)
FROM python:3.9-slim

WORKDIR /app

# Instala dependências de sistema necessárias para conectores e Excel
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copia e instala dependências Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# O comando de entrada será sobrescrito no docker-compose
CMD ["python"]
