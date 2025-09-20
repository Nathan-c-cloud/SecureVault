#!/bin/bash

echo "🔐 Configuration Git pour SecureVault..."
echo

echo "1. Suppression de l'index Git actuel..."
git rm -r --cached .

echo
echo "2. Ajout des fichiers appropriés (en ignorant .gitignore)..."
git add .

echo
echo "3. Vérification des fichiers à committer..."
git status

echo
echo "4. Premier commit..."
git commit -m "Initial commit: Gestionnaire de mots de passe sécurisé"

echo
echo "5. Configuration de la branche main..."
git branch -M main

echo
echo "6. Push vers GitHub..."
git push -u origin main

echo
echo "✅ Configuration Git terminée avec succès!"
