FROM python:3.12-slim

WORKDIR /app

# Installer curl pour le healthcheck
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

COPY ./app /app/app
COPY ./requirements.txt /app/requirements.txt
COPY ./prestart.py /app/prestart.py

# Installer les dépendances
RUN pip install --no-cache-dir -r requirements.txt

# Lancer l'application FastAPI
CMD python prestart.py && fastapi run app/main.py --host 0.0.0.0 --port 8000
