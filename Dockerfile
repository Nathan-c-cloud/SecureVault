FROM python:3.11-slim

# Métadonnées
LABEL maintainer="Password Manager Team"
LABEL description="Gestionnaire de Mots de Passe Sécurisé - Application Desktop"
LABEL version="1.0"

# Variables d'environnement
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DISPLAY=:0

# Installation des dépendances système
RUN apt-get update && apt-get install -y \
    python3-tk \
    xvfb \
    x11-apps \
    && rm -rf /var/lib/apt/lists/*

# Création d'un utilisateur non-root pour la sécurité
RUN useradd --create-home --shell /bin/bash appuser

# Répertoire de travail
WORKDIR /app

# Copie des fichiers de configuration
COPY requirements.txt .

# Installation des dépendances Python
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copie du code source
COPY --chown=appuser:appuser . .

# Création du répertoire pour la base de données
RUN mkdir -p /app/data && chown appuser:appuser /app/data

# Volume pour persister les données
VOLUME ["/app/data"]

# Passage à l'utilisateur non-root
USER appuser

# Script de démarrage
COPY --chown=appuser:appuser docker-entrypoint.sh /app/
RUN chmod +x /app/docker-entrypoint.sh

# Port d'exposition (pour d'éventuelles extensions web)
EXPOSE 8080

# Point d'entrée
ENTRYPOINT ["/app/docker-entrypoint.sh"]
CMD ["python3", "main.py"]
