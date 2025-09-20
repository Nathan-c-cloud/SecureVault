import sqlite3
import json
import os
from datetime import datetime
from .security_manager import SecurityManager


class DatabaseManager:
    """Gestionnaire de base de données pour les mots de passe"""

    def __init__(self, db_path=None):
        # Utilise la variable d'environnement Docker si disponible
        if db_path is None:
            db_path = os.getenv("DATABASE_PATH", "passwords.db")

        # Assure que le chemin est absolu et sécurisé
        if not os.path.isabs(db_path):
            # Si c'est un chemin relatif, le place dans le répertoire courant
            db_path = os.path.abspath(db_path)

        self.db_path = db_path
        self.security_manager = SecurityManager()
        self.encryption_key = None

        # Affiche le chemin pour debug
        print(f"📁 Chemin de la base de données : {self.db_path}")

        self.init_database()

    def init_database(self):
        """Initialise la base de données"""
        try:
            # Crée le répertoire parent si nécessaire (seulement si le chemin contient des répertoires)
            db_dir = os.path.dirname(self.db_path)
            if db_dir and db_dir != '' and db_dir != '.':
                print(f"📂 Création du répertoire : {db_dir}")
                os.makedirs(db_dir, exist_ok=True)

            # Teste les permissions d'écriture
            test_file = self.db_path + '.test'
            try:
                with open(test_file, 'w') as f:
                    f.write('test')
                os.remove(test_file)
                print("✅ Permissions d'écriture vérifiées")
            except Exception as perm_error:
                raise Exception(f"Pas de permissions d'écriture dans {db_dir}: {perm_error}")

            print(f"🔗 Connexion à la base de données...")
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Table pour les paramètres de l'application
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS app_settings (
                    id INTEGER PRIMARY KEY,
                    master_password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Table pour les mots de passe
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS passwords (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    url TEXT,
                    username TEXT,
                    password TEXT NOT NULL,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            conn.commit()
            conn.close()
            print("✅ Base de données initialisée avec succès")

        except Exception as e:
            error_msg = f"Erreur lors de l'initialisation de la base : {e}"
            print(f"❌ {error_msg}")
            raise Exception(error_msg)

    def set_master_password(self, master_password):
        """Définit le mot de passe maître"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Vérifie s'il y a déjà un mot de passe maître
            cursor.execute("SELECT COUNT(*) FROM app_settings")
            count = cursor.fetchone()[0]

            if count > 0:
                conn.close()
                return False, "Un mot de passe maître existe déjà"

            # Hash le mot de passe maître
            password_hash = self.security_manager.hash_master_password(master_password)

            # Génère une clé de chiffrement
            salt = self.security_manager.generate_salt()
            self.encryption_key = self.security_manager.derive_key_from_password(master_password, salt)

            # Sauvegarde en base
            cursor.execute(
                "INSERT INTO app_settings (master_password_hash, salt) VALUES (?, ?)",
                (password_hash, salt.hex())
            )

            conn.commit()
            conn.close()
            return True, "Mot de passe maître défini avec succès"

        except Exception as e:
            return False, f"Erreur : {e}"

    def authenticate(self, master_password):
        """Authentifie l'utilisateur avec le mot de passe maître"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("SELECT master_password_hash, salt FROM app_settings LIMIT 1")
            result = cursor.fetchone()

            if not result:
                conn.close()
                return False, "Aucun mot de passe maître configuré"

            stored_hash, salt_hex = result

            # Vérifie le mot de passe
            if self.security_manager.verify_master_password(master_password, stored_hash):
                # Génère la clé de chiffrement
                salt = bytes.fromhex(salt_hex)
                self.encryption_key = self.security_manager.derive_key_from_password(master_password, salt)
                conn.close()
                return True, "Authentification réussie"
            else:
                conn.close()
                return False, "Mot de passe incorrect"

        except Exception as e:
            return False, f"Erreur d'authentification : {e}"

    def add_password(self, title, url, username, password, notes=""):
        """Ajoute un nouveau mot de passe"""
        if not self.encryption_key:
            return False, "Non authentifié"

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Chiffre les données sensibles
            encrypted_password = self.security_manager.encrypt_data(password, self.encryption_key)
            encrypted_username = self.security_manager.encrypt_data(username, self.encryption_key) if username else ""
            encrypted_notes = self.security_manager.encrypt_data(notes, self.encryption_key) if notes else ""

            cursor.execute('''
                INSERT INTO passwords (title, url, username, password, notes, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (title, url, encrypted_username, encrypted_password, encrypted_notes, datetime.now()))

            conn.commit()
            conn.close()
            return True, "Mot de passe ajouté avec succès"

        except Exception as e:
            return False, f"Erreur lors de l'ajout : {e}"

    def update_password(self, password_id, title, url, username, password, notes=""):
        """Met à jour un mot de passe existant"""
        if not self.encryption_key:
            return False, "Non authentifié"

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Chiffre les données sensibles
            encrypted_password = self.security_manager.encrypt_data(password, self.encryption_key)
            encrypted_username = self.security_manager.encrypt_data(username, self.encryption_key) if username else ""
            encrypted_notes = self.security_manager.encrypt_data(notes, self.encryption_key) if notes else ""

            cursor.execute('''
                UPDATE passwords 
                SET title=?, url=?, username=?, password=?, notes=?, updated_at=?
                WHERE id=?
            ''', (title, url, encrypted_username, encrypted_password, encrypted_notes, datetime.now(), password_id))

            conn.commit()
            conn.close()
            return True, "Mot de passe modifié avec succès"

        except Exception as e:
            return False, f"Erreur lors de la modification : {e}"

    def delete_password(self, password_id):
        """Supprime un mot de passe"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("DELETE FROM passwords WHERE id=?", (password_id,))

            conn.commit()
            conn.close()
            return True, "Mot de passe supprimé avec succès"

        except Exception as e:
            return False, f"Erreur lors de la suppression : {e}"

    def get_all_passwords(self):
        """Récupère tous les mots de passe"""
        if not self.encryption_key:
            return []

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                SELECT id, title, url, username, password, notes, created_at, updated_at
                FROM passwords ORDER BY title
            ''')

            results = cursor.fetchall()
            passwords = []

            for row in results:
                try:
                    # Déchiffre les données sensibles
                    username = self.security_manager.decrypt_data(row[3], self.encryption_key) if row[3] else ""
                    password = self.security_manager.decrypt_data(row[4], self.encryption_key)
                    notes = self.security_manager.decrypt_data(row[5], self.encryption_key) if row[5] else ""

                    passwords.append({
                        'id': row[0],
                        'title': row[1],
                        'url': row[2],
                        'username': username,
                        'password': password,
                        'notes': notes,
                        'created_at': row[6],
                        'updated_at': row[7]
                    })
                except Exception:
                    # Ignore les entrées corrompues
                    continue

            conn.close()
            return passwords

        except Exception as e:
            return []

    def search_passwords(self, query):
        """Recherche des mots de passe par titre ou URL"""
        passwords = self.get_all_passwords()
        query_lower = query.lower()

        filtered = []
        for password in passwords:
            if (query_lower in password['title'].lower() or 
                (password['url'] and query_lower in password['url'].lower())):
                filtered.append(password)

        return filtered

    def logout(self):
        """Déconnecte l'utilisateur"""
        self.encryption_key = None

    def is_authenticated(self):
        """Vérifie si l'utilisateur est authentifié"""
        return self.encryption_key is not None

    def has_master_password(self):
        """Vérifie s'il y a un mot de passe maître configuré"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM app_settings")
            count = cursor.fetchone()[0]
            conn.close()
            return count > 0
        except Exception:
            return False

    def get_database_stats(self):
        """Retourne des statistiques sur la base de données"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("SELECT COUNT(*) FROM passwords")
            total_passwords = cursor.fetchone()[0]

            cursor.execute("SELECT created_at FROM app_settings LIMIT 1")
            created_at = cursor.fetchone()
            created_date = created_at[0] if created_at else None

            # Taille du fichier de base de données
            db_size = os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0

            conn.close()

            return {
                'total_passwords': total_passwords,
                'created_date': created_date,
                'database_size': db_size,
                'is_authenticated': self.is_authenticated()
            }
        except Exception as e:
            return {
                'total_passwords': 0,
                'created_date': None,
                'database_size': 0,
                'is_authenticated': False,
                'error': str(e)
            }
