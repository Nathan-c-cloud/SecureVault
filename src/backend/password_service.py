"""
Service métier pour la gestion des mots de passe
Couche d'abstraction entre le frontend et la base de données
"""

from datetime import datetime
from .database_manager import DatabaseManager
from ..utils.password_generator import PasswordGenerator


class PasswordService:
    """Service de gestion des mots de passe avec logique métier"""

    def __init__(self, db_path=None):
        self.db_manager = DatabaseManager(db_path)
        self.password_generator = PasswordGenerator()
        self._session_start_time = None

    def authenticate_user(self, master_password):
        """Authentifie l'utilisateur et démarre une session"""
        success, message = self.db_manager.authenticate(master_password)
        if success:
            self._session_start_time = datetime.now()
        return success, message

    def setup_master_password(self, master_password):
        """Configure le mot de passe maître initial"""
        if len(master_password) < 8:
            return False, "Le mot de passe maître doit contenir au moins 8 caractères"

        # Évalue la force du mot de passe maître
        strength = self.password_generator.check_strength(master_password)
        if strength['score'] < 40:
            return False, f"Mot de passe trop faible (score: {strength['score']}/100). Utilisez un mot de passe plus fort."

        return self.db_manager.set_master_password(master_password)

    def has_master_password(self):
        """Vérifie si un mot de passe maître est configuré"""
        return self.db_manager.has_master_password()

    def is_authenticated(self):
        """Vérifie si l'utilisateur est authentifié"""
        return self.db_manager.is_authenticated()

    def logout(self):
        """Déconnecte l'utilisateur"""
        self.db_manager.logout()
        self._session_start_time = None

    def get_session_duration(self):
        """Retourne la durée de la session actuelle en secondes"""
        if self._session_start_time and self.is_authenticated():
            return int((datetime.now() - self._session_start_time).total_seconds())
        return 0

    def add_password_entry(self, title, url="", username="", password="", notes=""):
        """Ajoute une nouvelle entrée de mot de passe avec validations"""
        # Validations
        if not title.strip():
            return False, "Le titre est obligatoire"

        if not password:
            return False, "Le mot de passe est obligatoire"

        # Vérifie les doublons
        existing_passwords = self.db_manager.get_all_passwords()
        for existing in existing_passwords:
            if existing['title'].lower() == title.lower().strip():
                return False, f"Une entrée avec le titre '{title}' existe déjà"

        return self.db_manager.add_password(
            title.strip(), url.strip(), username.strip(), password, notes.strip()
        )

    def update_password_entry(self, password_id, title, url="", username="", password="", notes=""):
        """Met à jour une entrée existante avec validations"""
        if not title.strip():
            return False, "Le titre est obligatoire"

        if not password:
            return False, "Le mot de passe est obligatoire"

        # Vérifie les doublons (exclut l'entrée actuelle)
        existing_passwords = self.db_manager.get_all_passwords()
        for existing in existing_passwords:
            if existing['id'] != password_id and existing['title'].lower() == title.lower().strip():
                return False, f"Une entrée avec le titre '{title}' existe déjà"

        return self.db_manager.update_password(
            password_id, title.strip(), url.strip(), username.strip(), password, notes.strip()
        )

    def delete_password_entry(self, password_id):
        """Supprime une entrée de mot de passe"""
        return self.db_manager.delete_password(password_id)

    def get_all_passwords(self):
        """Récupère toutes les entrées de mots de passe"""
        return self.db_manager.get_all_passwords()

    def search_passwords(self, query):
        """Recherche des mots de passe avec amélioration de la recherche"""
        if not query.strip():
            return self.get_all_passwords()

        return self.db_manager.search_passwords(query.strip())

    def get_password_by_id(self, password_id):
        """Récupère une entrée spécifique par son ID"""
        passwords = self.get_all_passwords()
        for password in passwords:
            if password['id'] == password_id:
                return password
        return None

    def generate_password(self, length=16, **options):
        """Génère un nouveau mot de passe avec les options spécifiées"""
        return self.password_generator.generate_password(length=length, **options)

    def generate_memorable_password(self, **options):
        """Génère un mot de passe mémorisable"""
        return self.password_generator.generate_memorable_password(**options)

    def evaluate_password_strength(self, password):
        """Évalue la force d'un mot de passe"""
        return self.password_generator.check_strength(password)

    def get_dashboard_stats(self):
        """Retourne des statistiques pour le tableau de bord"""
        db_stats = self.db_manager.get_database_stats()
        passwords = self.get_all_passwords()

        # Analyse de la force des mots de passe
        weak_passwords = 0
        average_strength = 0

        if passwords:
            total_strength = 0
            for pwd in passwords:
                strength = self.password_generator.check_strength(pwd['password'])
                total_strength += strength['score']
                if strength['score'] < 60:
                    weak_passwords += 1

            average_strength = total_strength / len(passwords)

        # Dernière activité
        last_activity = None
        if passwords:
            sorted_passwords = sorted(passwords, key=lambda x: x['updated_at'], reverse=True)
            last_activity = sorted_passwords[0]['updated_at']

        return {
            **db_stats,
            'weak_passwords_count': weak_passwords,
            'average_password_strength': round(average_strength, 1),
            'last_activity': last_activity,
            'session_duration': self.get_session_duration()
        }

    def export_data(self, include_passwords=False):
        """Exporte les données (pour sauvegardes)"""
        passwords = self.get_all_passwords()

        export_data = {
            'export_date': datetime.now().isoformat(),
            'total_entries': len(passwords),
            'entries': []
        }

        for pwd in passwords:
            entry = {
                'title': pwd['title'],
                'url': pwd['url'],
                'username': pwd['username'],
                'notes': pwd['notes'],
                'created_at': pwd['created_at'],
                'updated_at': pwd['updated_at']
            }

            # N'inclut le mot de passe que si demandé explicitement
            if include_passwords:
                entry['password'] = pwd['password']

            export_data['entries'].append(entry)

        return export_data

    def get_security_recommendations(self):
        """Retourne des recommandations de sécurité"""
        passwords = self.get_all_passwords()
        recommendations = []

        if not passwords:
            recommendations.append({
                'type': 'info',
                'message': 'Commencez par ajouter vos premiers mots de passe'
            })
            return recommendations

        # Analyse des mots de passe faibles
        weak_count = 0
        duplicate_passwords = {}

        for pwd in passwords:
            strength = self.password_generator.check_strength(pwd['password'])

            if strength['score'] < 60:
                weak_count += 1

            # Détection de doublons
            if pwd['password'] in duplicate_passwords:
                duplicate_passwords[pwd['password']].append(pwd['title'])
            else:
                duplicate_passwords[pwd['password']] = [pwd['title']]

        if weak_count > 0:
            recommendations.append({
                'type': 'warning',
                'message': f'{weak_count} mot(s) de passe faible(s) détecté(s)',
                'action': 'Utilisez le générateur pour créer des mots de passe plus forts'
            })

        # Vérification des doublons
        duplicates = {pwd: titles for pwd, titles in duplicate_passwords.items() if len(titles) > 1}
        if duplicates:
            recommendations.append({
                'type': 'error',
                'message': f'{len(duplicates)} mot(s) de passe dupliqué(s) trouvé(s)',
                'action': 'Changez les mots de passe identiques'
            })

        # Recommandations générales
        if len(passwords) > 50:
            recommendations.append({
                'type': 'info',
                'message': 'Pensez à organiser vos mots de passe avec des titres clairs',
                'action': 'Utilisez des préfixes comme "Travail-", "Personnel-", etc.'
            })

        if not recommendations:
            recommendations.append({
                'type': 'success',
                'message': 'Excellente sécurité ! Aucun problème détecté'
            })

        return recommendations
