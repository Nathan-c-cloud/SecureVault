#!/bin/bash

# Script de démarrage pour le conteneur Docker
# Gestionnaire de Mots de Passe Sécurisé

set -e

echo "🐳 Démarrage du Gestionnaire de Mots de Passe..."

# Configuration de l'affichage X11 pour GUI
if [ -z "$DISPLAY" ]; then
    echo "⚠️  Variable DISPLAY non définie - Mode headless activé"
    # Démarre un serveur X virtuel pour les applications GUI
    Xvfb :99 -screen 0 1024x768x24 > /dev/null 2>&1 &
    export DISPLAY=:99
    echo "✅ Serveur X virtuel démarré sur DISPLAY=:99"
fi

# Vérification des permissions sur le répertoire de données
if [ ! -w "/app/data" ]; then
    echo "❌ Erreur: Pas de permissions d'écriture sur /app/data"
    exit 1
fi

# Configuration du chemin de la base de données
export DATABASE_PATH="/app/data/passwords.db"

# Information de démarrage
echo "📁 Répertoire de données: /app/data"
echo "🗄️  Base de données: $DATABASE_PATH"
echo "👤 Utilisateur: $(whoami)"
echo "🐍 Version Python: $(python3 --version)"

# Vérification des dépendances critiques
echo "🔍 Vérification des dépendances..."
python3 -c "
import sys
try:
    from cryptography.hazmat.primitives import hashes
    from Crypto.Cipher import AES
    from PySide6.QtWidgets import QApplication
    print('✅ Toutes les dépendances sont disponibles')
except ImportError as e:
    print(f'❌ Dépendance manquante: {e}')
    sys.exit(1)
"

# Sauvegarde automatique (si activée)
if [ "$ENABLE_BACKUP" = "true" ]; then
    echo "📦 Sauvegarde automatique activée"
    # Lance le script de sauvegarde en arrière-plan
    /app/backup.sh &
fi

echo "🚀 Lancement de l'application..."

# Exécute la commande passée en paramètre
exec "$@"
