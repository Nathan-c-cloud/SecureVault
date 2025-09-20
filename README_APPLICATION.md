# 🔐 Gestionnaire de Mots de Passe Sécurisé

Une application desktop sécurisée pour la gestion de vos mots de passe, développée en Python avec interface Tkinter.

## 🚀 Installation et Lancement

### Prérequis
- Python 3.7 ou supérieur
- pip (gestionnaire de paquets Python)

### Installation avec Environnement Virtuel (Recommandé)

1. **Clonez ou téléchargez les fichiers du projet**

2. **Créez un environnement virtuel** :
   ```bash
   python3 -m venv password_manager_env
   ```

3. **Activez l'environnement virtuel** :
   ```bash
   # Sur Windows
   password_manager_env\Scripts\activate

   # Sur Linux/macOS
   source password_manager_env/bin/activate
   ```

   Vous devriez voir `(password_manager_env)` au début de votre ligne de commande.

4. **Mettez à jour pip** (recommandé) :
   ```bash
   pip install --upgrade pip
   ```

5. **Installez les dépendances** :
   ```bash
   pip install -r requirements.txt
   ```

   Si vous rencontrez des problèmes, installez les packages individuellement :
   ```bash
   pip install cryptography==41.0.7
   pip install pycryptodome==3.19.0
   pip install argon2-cffi==23.1.0
   pip install pyperclip
   ```

6. **Lancez l'application** :
   ```bash
   python3 main.py
   ```

### Lancement Quotidien

Une fois l'installation terminée, pour lancer l'application :

1. **Activez l'environnement virtuel** (si pas déjà fait) :
   ```bash
   # Sur Windows (WSL/Git Bash)
   source envv/Scripts/activate

   # Sur Linux/macOS
   source envv/bin/activate
   ```

2. **Lancez l'application** :
   ```bash
   python3 main.py
   ```

3. **Désactiver l'environnement** (après utilisation, optionnel) :
   ```bash
   deactivate
   ```

### Installation Simple (Alternative)

Si vous préférez ne pas utiliser d'environnement virtuel :

1. **Installez directement les dépendances** :
   ```bash
   pip3 install -r requirements.txt
   ```

2. **Lancez l'application** :
   ```bash
   python3 main.py
   ```

## 🐳 Déploiement Docker (Recommandé pour Production)

Docker permet un déploiement standardisé, sécurisé et reproductible de l'application avec sauvegardes automatiques.

### Prérequis Docker

- **Docker Engine** : Version 20.10 ou supérieure
- **Docker Compose** : Version 2.0 ou supérieure
- **Système X11** : Pour l'affichage de l'interface graphique

### Installation et Lancement avec Docker

1. **Vérifiez Docker** :
   ```bash
   docker --version
   docker-compose --version
   ```

2. **Créez les répertoires nécessaires** :
   ```bash
   mkdir -p data backups
   chmod 755 data backups
   ```

3. **Construisez les images Docker** :
   ```bash
   docker-compose build
   ```
   *Cette étape peut prendre 2-3 minutes pour télécharger et construire les images.*

4. **Configurez l'affichage X11** (Linux/WSL) :
   ```bash
   # Autorise l'accès X11 pour Docker
   xhost +local:docker

   # Ou pour plus de sécurité (recommandé)
   xhost +local:$(id -u)
   ```

5. **Lancez l'application** :
   ```bash
   docker-compose up -d
   ```

6. **Vérifiez le statut** :
   ```bash
   docker-compose ps
   ```

### Configuration Docker Avancée

#### Variables d'Environnement

Créez un fichier `.env` pour personnaliser la configuration :

## 🎯 Première Utilisation

### Configuration initiale
1. **Mot de passe maître** : Au premier lancement, vous devrez définir un mot de passe maître
   - Choisissez un mot de passe fort (minimum 8 caractères)
   - Mélangez majuscules, minuscules, chiffres et caractères spéciaux
   - **IMPORTANT** : Ce mot de passe ne peut pas être récupéré s'il est oublié !

2. **Sécurité** : Votre mot de passe maître :
   - N'est jamais stocké en clair
   - Est haché avec PBKDF2 (100 000 itérations)
   - Sert à dériver la clé de chiffrement AES-256

## 📝 Guide d'Utilisation

### Fonctionnalités Principales

#### 🔍 **Recherche**
- Tapez dans la barre de recherche pour filtrer par titre ou URL
- La recherche est instantanée et insensible à la casse

#### ➕ **Ajouter un mot de passe**
1. Cliquez sur "➕ Ajouter"
2. Remplissez les champs (titre et mot de passe obligatoires)
3. Utilisez le générateur intégré (🎲) pour créer des mots de passe forts
4. Cliquez "OK" pour sauvegarder

#### ✏️ **Modifier un mot de passe**
1. Sélectionnez une entrée dans la liste
2. Double-cliquez ou clic droit → "Modifier"
3. Modifiez les informations souhaitées
4. Cliquez "OK" pour sauvegarder

#### 👁️ **Voir les détails**
1. Sélectionnez une entrée
2. Double-cliquez ou clic droit → "Voir les détails"
3. Consultez toutes les informations (dates de création/modification incluses)

#### 📋 **Copier un mot de passe**
1. Sélectionnez une entrée
2. Clic droit → "Copier mot de passe"
3. Le mot de passe est copié dans le presse-papier
4. **Sécurité** : Le presse-papier est automatiquement effacé après 30 secondes

#### 🗑️ **Supprimer un mot de passe**
1. Sélectionnez une entrée
2. Clic droit → "Supprimer"
3. Confirmez la suppression

### 🎲 Générateur de Mots de Passe

Le générateur intégré offre plusieurs options :

#### **Options de génération**
- **Longueur** : De 4 à 128 caractères
- **Types de caractères** :
  - Majuscules (A-Z)
  - Minuscules (a-z)
  - Chiffres (0-9)
  - Caractères spéciaux (!@#$%^&*...)
- **Exclure les caractères ambigus** : Évite 0, O, l, 1, etc.

#### **Mots de passe mémorables**
- Génère des mots de passe basés sur des mots courants
- Format : "Mot-Mot-Mot-Nombre"
- Plus faciles à retenir tout en restant sécurisés

#### **Évaluation de la force**
- Score de 0 à 100
- Recommandations personnalisées
- Analyse en temps réel

### 🔒 Sécurité et Session

#### **Verrouillage automatique**
- L'application se verrouille automatiquement après 5 minutes d'inactivité
- Cliquez sur "🔒 Verrouiller" pour verrouiller manuellement

#### **Sécurité des données**
- Toutes les données sensibles sont chiffrées avec AES-256
- La base de données SQLite stocke uniquement des données chiffrées
- Aucun mot de passe n'est jamais stocké en clair

## 🗂️ Structure des Fichiers
