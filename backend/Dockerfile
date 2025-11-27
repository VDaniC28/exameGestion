FROM python:3.10-slim

WORKDIR /app

# Copiar requirements primero para aprovechar cache de Docker
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código de la aplicación
COPY . .

# Exponer el puerto 8000 (FastAPI/Uvicorn)
EXPOSE 8000

# Comando para iniciar el backend
CMD ["python", "main.py"]
