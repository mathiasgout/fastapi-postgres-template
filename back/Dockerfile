FROM python:3.12-slim

WORKDIR /app

COPY ./app /app/app
COPY ./requirements.txt /app/requirements.txt

# Installer les dépendances
RUN pip install --no-cache-dir -r requirements.txt

# Lancer l'application avec uvicorn
CMD ["fastapi", "run", "app/main.py", "--host", "0.0.0.0", "--port", "8000"]
