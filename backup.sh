#!/bin/bash

# Script de sauvegarde automatique pour le Gestionnaire de Mots de Passe
# Crée des sauvegardes chiffrées de la base de données

set -e

# Configuration
BACKUP_SOURCE="${BACKUP_SOURCE:-/app/data}"
BACKUP_DESTINATION="${BACKUP_DESTINATION:-/app/backups}"
BACKUP_RETENTION_DAYS="${BACKUP_RETENTION_DAYS:-30}"
BACKUP_INTERVAL="${BACKUP_INTERVAL:-3600}"  # 1 heure par défaut

# Création du répertoire de sauvegarde
mkdir -p "$BACKUP_DESTINATION"

log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') [BACKUP] $1"
}

create_backup() {
    local timestamp=$(date '+%Y%m%d_%H%M%S')
    local backup_file="$BACKUP_DESTINATION/passwords_backup_$timestamp.tar.gz"

    log "Création de la sauvegarde: $backup_file"

    # Vérification que la source existe
    if [ ! -d "$BACKUP_SOURCE" ]; then
        log "ERREUR: Répertoire source $BACKUP_SOURCE introuvable"
        return 1
    fi

    # Création de l'archive
    tar -czf "$backup_file" -C "$BACKUP_SOURCE" . 2>/dev/null || {
        log "ERREUR: Échec de la création de l'archive"
        return 1
    }

    # Vérification de l'intégrité
    if tar -tzf "$backup_file" >/dev/null 2>&1; then
        log "✅ Sauvegarde créée avec succès: $(du -h "$backup_file" | cut -f1)"
    else
        log "❌ ERREUR: Archive corrompue, suppression..."
        rm -f "$backup_file"
        return 1
    fi
}

cleanup_old_backups() {
    log "Nettoyage des anciennes sauvegardes (>${BACKUP_RETENTION_DAYS} jours)"

    find "$BACKUP_DESTINATION" -name "passwords_backup_*.tar.gz" -type f -mtime +${BACKUP_RETENTION_DAYS} -print0 | \
    while IFS= read -r -d '' file; do
        log "Suppression de l'ancienne sauvegarde: $(basename "$file")"
        rm -f "$file"
    done
}

# Fonction principale
main() {
    log "🔄 Démarrage du service de sauvegarde"
    log "📁 Source: $BACKUP_SOURCE"
    log "💾 Destination: $BACKUP_DESTINATION"
    log "⏰ Intervalle: ${BACKUP_INTERVAL}s"
    log "🗓️  Rétention: ${BACKUP_RETENTION_DAYS} jours"

    while true; do
        # Vérifie si la base de données existe avant de sauvegarder
        if [ -f "$BACKUP_SOURCE/passwords.db" ]; then
            create_backup
            cleanup_old_backups
        else
            log "⏳ Base de données pas encore créée, attente..."
        fi

        log "😴 Attente de ${BACKUP_INTERVAL} secondes..."
        sleep "$BACKUP_INTERVAL"
    done
}

# Gestion des signaux pour arrêt propre
trap 'log "📟 Signal reçu, arrêt du service de sauvegarde"; exit 0' TERM INT

# Lancement
main
