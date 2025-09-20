import secrets
import string
from typing import Dict, List, Optional


class PasswordGenerator:
    """Générateur de mots de passe sécurisés et configurables"""

    def __init__(self):
        self.lowercase = string.ascii_lowercase
        self.uppercase = string.ascii_uppercase  
        self.digits = string.digits
        self.special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"

    def generate_password(self, length: int = 12, use_uppercase: bool = True, 
                         use_lowercase: bool = True, use_digits: bool = True, 
                         use_special: bool = True, exclude_ambiguous: bool = False) -> str:
        """
        Génère un mot de passe selon les critères spécifiés

        Args:
            length: Longueur du mot de passe (min 4, max 128)
            use_uppercase: Inclure les majuscules
            use_lowercase: Inclure les minuscules  
            use_digits: Inclure les chiffres
            use_special: Inclure les caractères spéciaux
            exclude_ambiguous: Exclure les caractères ambigus (0, O, l, 1, etc.)

        Returns:
            str: Mot de passe généré
        """

        # Validation des paramètres
        length = max(4, min(128, length))

        # Construction du jeu de caractères
        charset = ""
        required_chars = []

        if use_lowercase:
            chars = self.lowercase
            if exclude_ambiguous:
                chars = chars.replace('l', '').replace('o', '')
            charset += chars
            if chars:
                required_chars.append(secrets.choice(chars))

        if use_uppercase:
            chars = self.uppercase
            if exclude_ambiguous:
                chars = chars.replace('I', '').replace('O', '')
            charset += chars
            if chars:
                required_chars.append(secrets.choice(chars))

        if use_digits:
            chars = self.digits
            if exclude_ambiguous:
                chars = chars.replace('0', '').replace('1', '')
            charset += chars
            if chars:
                required_chars.append(secrets.choice(chars))

        if use_special:
            chars = self.special_chars
            charset += chars
            if chars:
                required_chars.append(secrets.choice(chars))

        if not charset:
            # Fallback si aucun caractère sélectionné
            charset = self.lowercase + self.uppercase + self.digits
            required_chars = [
                secrets.choice(self.lowercase),
                secrets.choice(self.uppercase),
                secrets.choice(self.digits)
            ]

        # Génère le mot de passe
        password_list = required_chars[:]

        # Complète avec des caractères aléatoires
        remaining_length = length - len(required_chars)
        for _ in range(remaining_length):
            password_list.append(secrets.choice(charset))

        # Mélange les caractères pour éviter un pattern prévisible
        for i in range(len(password_list)):
            j = secrets.randbelow(len(password_list))
            password_list[i], password_list[j] = password_list[j], password_list[i]

        return ''.join(password_list)

    def generate_memorable_password(self, num_words: int = 4, separator: str = '-', 
                                   capitalize: bool = True, add_numbers: bool = True) -> str:
        """
        Génère un mot de passe mémorisable basé sur des mots

        Args:
            num_words: Nombre de mots
            separator: Séparateur entre les mots
            capitalize: Capitaliser les mots
            add_numbers: Ajouter des chiffres

        Returns:
            str: Mot de passe mémorisable
        """

        # Liste de mots courants (peut être étendue)
        word_list = [
            'apple', 'banana', 'cherry', 'dragon', 'eagle', 'forest', 'guitar', 'house',
            'island', 'jungle', 'keyboard', 'laptop', 'mountain', 'ocean', 'piano', 'queen',
            'river', 'sunset', 'tiger', 'umbrella', 'violet', 'window', 'yellow', 'zebra',
            'bridge', 'castle', 'diamond', 'elephant', 'flower', 'garden', 'hammer', 'ice',
            'jacket', 'kite', 'lemon', 'mirror', 'notebook', 'orange', 'pencil', 'quartz',
            'rocket', 'silver', 'thunder', 'unicorn', 'victory', 'wizard', 'xylophone', 'zodiac'
        ]

        words = []
        for _ in range(num_words):
            word = secrets.choice(word_list)
            if capitalize:
                word = word.capitalize()
            words.append(word)

        password = separator.join(words)

        # Ajoute un nombre aléatoire à la fin
        if add_numbers:
            number = secrets.randbelow(9999)
            password += str(number)

        return password

    def check_strength(self, password: str) -> Dict[str, any]:
        """
        Évalue la force d'un mot de passe

        Args:
            password: Mot de passe à évaluer

        Returns:
            dict: Score et recommandations
        """

        score = 0
        issues = []

        # Longueur
        if len(password) >= 16:
            score += 30
        elif len(password) >= 12:
            score += 25
        elif len(password) >= 8:
            score += 15
        else:
            issues.append("Le mot de passe devrait faire au moins 8 caractères")

        # Complexité des caractères
        has_lower = any(c.islower() for c in password)
        has_upper = any(c.isupper() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(c in self.special_chars for c in password)

        char_types = sum([has_lower, has_upper, has_digit, has_special])

        if char_types >= 4:
            score += 25
        elif char_types >= 3:
            score += 20
        elif char_types >= 2:
            score += 10
        else:
            issues.append("Utilisez différents types de caractères (maj, min, chiffres, spéciaux)")

        # Répétitions
        unique_chars = len(set(password))
        if unique_chars >= len(password) * 0.8:
            score += 15
        elif unique_chars >= len(password) * 0.6:
            score += 10
        else:
            score -= 10
            issues.append("Évitez trop de caractères répétés")

        # Patterns courants
        common_patterns = ['123', 'abc', 'qwerty', 'password', 'admin', 'letmein', '000']
        if any(pattern in password.lower() for pattern in common_patterns):
            score -= 20
            issues.append("Évitez les motifs courants comme '123', 'abc', etc.")
        else:
            score += 15

        # Détection de mots du dictionnaire
        common_words = ['password', 'admin', 'user', 'login', 'root', 'test']
        if any(word in password.lower() for word in common_words):
            score -= 15
            issues.append("Évitez les mots courants du dictionnaire")
        else:
            score += 15

        # Normalise le score entre 0 et 100
        score = max(0, min(100, score))

        # Détermine le niveau
        if score >= 90:
            strength = "Excellent"
        elif score >= 80:
            strength = "Très fort"
        elif score >= 60:
            strength = "Fort"
        elif score >= 40:
            strength = "Moyen"
        else:
            strength = "Faible"

        return {
            'score': score,
            'strength': strength,
            'issues': issues,
            'has_lower': has_lower,
            'has_upper': has_upper,
            'has_digit': has_digit,
            'has_special': has_special,
            'unique_chars': unique_chars,
            'length': len(password)
        }

    def generate_batch_passwords(self, count: int = 10, **options) -> List[str]:
        """Génère plusieurs mots de passe d'un coup"""
        return [self.generate_password(**options) for _ in range(count)]

    def suggest_improvements(self, password: str) -> List[str]:
        """Suggère des améliorations pour un mot de passe"""
        strength = self.check_strength(password)
        suggestions = []

        if strength['length'] < 12:
            suggestions.append("Augmentez la longueur à au moins 12 caractères")

        if not strength['has_upper']:
            suggestions.append("Ajoutez des lettres majuscules")

        if not strength['has_lower']:
            suggestions.append("Ajoutez des lettres minuscules")

        if not strength['has_digit']:
            suggestions.append("Ajoutez des chiffres")

        if not strength['has_special']:
            suggestions.append("Ajoutez des caractères spéciaux (!@#$%...)")

        if strength['unique_chars'] < len(password) * 0.7:
            suggestions.append("Réduisez les répétitions de caractères")

        return suggestions
