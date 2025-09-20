import hashlib
import secrets
import os
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import base64


class SecurityManager:
    """Gestionnaire de sécurité pour le chiffrement et le hachage"""

    def __init__(self):
        self.key_derivation_iterations = 100000

    def generate_salt(self, length=32):
        """Génère un salt aléatoirement"""
        return secrets.token_bytes(length)

    def derive_key_from_password(self, password, salt):
        """Dérive une clé de chiffrement à partir d'un mot de passe"""
        try:
            password_bytes = password.encode('utf-8')
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=self.key_derivation_iterations,
            )
            key = kdf.derive(password_bytes)
            return key
        except Exception as e:
            raise Exception(f"Erreur lors de la dérivation de clé : {e}")

    def hash_master_password(self, password, salt=None):
        """Hash le mot de passe maître avec PBKDF2"""
        try:
            if salt is None:
                salt = self.generate_salt()

            password_bytes = password.encode('utf-8')
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=self.key_derivation_iterations,
            )
            hash_value = kdf.derive(password_bytes)
            return base64.b64encode(salt + hash_value).decode('utf-8')
        except Exception as e:
            raise Exception(f"Erreur lors du hachage : {e}")

    def verify_master_password(self, password, stored_hash):
        """Vérifie le mot de passe maître"""
        try:
            decoded = base64.b64decode(stored_hash.encode('utf-8'))
            salt = decoded[:32]
            stored_hash_value = decoded[32:]

            password_bytes = password.encode('utf-8')
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=self.key_derivation_iterations,
            )
            derived_hash = kdf.derive(password_bytes)

            return secrets.compare_digest(stored_hash_value, derived_hash)
        except Exception as e:
            return False

    def encrypt_data(self, data, key):
        """Chiffre les données avec AES-256"""
        try:
            # Génère un IV aléatoire
            iv = secrets.token_bytes(16)

            # Crée le cipher AES en mode CBC
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
            encryptor = cipher.encryptor()

            # Padding PKCS7
            data_bytes = data.encode('utf-8')
            padding_length = 16 - (len(data_bytes) % 16)
            padded_data = data_bytes + bytes([padding_length] * padding_length)

            # Chiffrement
            encrypted_data = encryptor.update(padded_data) + encryptor.finalize()

            # Retourne IV + données chiffrées en base64
            return base64.b64encode(iv + encrypted_data).decode('utf-8')
        except Exception as e:
            raise Exception(f"Erreur lors du chiffrement : {e}")

    def decrypt_data(self, encrypted_data, key):
        """Déchiffre les données"""
        try:
            # Décode depuis base64
            encrypted_bytes = base64.b64decode(encrypted_data.encode('utf-8'))

            # Extrait IV et données chiffrées
            iv = encrypted_bytes[:16]
            cipher_text = encrypted_bytes[16:]

            # Crée le cipher AES en mode CBC
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
            decryptor = cipher.decryptor()

            # Déchiffrement
            decrypted_padded = decryptor.update(cipher_text) + decryptor.finalize()

            # Retire le padding PKCS7
            padding_length = decrypted_padded[-1]
            decrypted_data = decrypted_padded[:-padding_length]

            return decrypted_data.decode('utf-8')
        except Exception as e:
            raise Exception(f"Erreur lors du déchiffrement : {e}")

    def generate_secure_token(self, length=32):
        """Génère un token sécurisé pour les sessions"""
        return secrets.token_urlsafe(length)

    def constant_time_compare(self, a, b):
        """Comparaison en temps constant pour éviter les attaques temporelles"""
        return secrets.compare_digest(a, b)
