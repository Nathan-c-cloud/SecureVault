# Import des modules standards
import secrets
import string

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
# Import PySide6
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QCheckBox, QSpinBox, QTextEdit, QProgressBar, QGroupBox,
    QFrame, QMessageBox, QApplication
)

# Import des autres modules du projet
try:
    from ...utils.clipboard_manager import ClipboardManager
except ImportError:
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    from src.utils.clipboard_manager import ClipboardManager


class GeneratorDialog(QDialog):
    """Dialog de génération de mots de passe sécurisés"""

    def __init__(self, parent, password_service):
        super().__init__(parent)
        self.password_service = password_service
        self.clipboard_manager = ClipboardManager(auto_clear_delay=30)

        # Configuration de la fenêtre
        self.setWindowTitle("Générateur de Mots de Passe")
        self.setFixedSize(600, 700)
        self.setModal(True)

        # Variables de contrôle
        self.password_visible = False
        self.current_password = ""

        # Création de l'interface
        self.setup_ui()

        # Génération initiale
        self.generate_password()

        # Affichage
        self.exec()

    def setup_ui(self):
        """Configure l'interface utilisateur"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # Titre
        title_label = QLabel("Générateur de Mots de Passe")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # Options de longueur
        length_group = QGroupBox("Longueur")
        length_layout = QHBoxLayout(length_group)

        length_layout.addWidget(QLabel("Caractères:"))
        self.length_spin = QSpinBox()
        self.length_spin.setRange(8, 64)
        self.length_spin.setValue(16)
        self.length_spin.valueChanged.connect(self.generate_password)
        length_layout.addWidget(self.length_spin)
        length_layout.addStretch()

        layout.addWidget(length_group)

        # Options de types de caractères
        options_group = QGroupBox("Types de caractères")
        options_layout = QVBoxLayout(options_group)

        self.use_uppercase = QCheckBox("Majuscules (A-Z)")
        self.use_uppercase.setChecked(True)
        self.use_uppercase.toggled.connect(self.generate_password)
        options_layout.addWidget(self.use_uppercase)

        self.use_lowercase = QCheckBox("Minuscules (a-z)")
        self.use_lowercase.setChecked(True)
        self.use_lowercase.toggled.connect(self.generate_password)
        options_layout.addWidget(self.use_lowercase)

        self.use_digits = QCheckBox("Chiffres (0-9)")
        self.use_digits.setChecked(True)
        self.use_digits.toggled.connect(self.generate_password)
        options_layout.addWidget(self.use_digits)

        self.use_special = QCheckBox("Caractères spéciaux (!@#$...)")
        self.use_special.setChecked(True)
        self.use_special.toggled.connect(self.generate_password)
        options_layout.addWidget(self.use_special)

        self.exclude_ambiguous = QCheckBox("Exclure caractères ambigus (0,O,l,1)")
        self.exclude_ambiguous.setChecked(True)
        self.exclude_ambiguous.toggled.connect(self.generate_password)
        options_layout.addWidget(self.exclude_ambiguous)

        layout.addWidget(options_group)

        # Affichage du mot de passe
        result_group = QGroupBox("Mot de passe généré")
        result_layout = QVBoxLayout(result_group)

        self.password_display = QTextEdit()
        self.password_display.setMaximumHeight(80)
        self.password_display.setReadOnly(True)
        password_font = QFont("Consolas")
        password_font.setPointSize(12)
        self.password_display.setFont(password_font)
        result_layout.addWidget(self.password_display)

        # Boutons d'action
        button_frame = QFrame()
        button_layout = QHBoxLayout(button_frame)

        generate_btn = QPushButton("Générer")
        generate_btn.clicked.connect(self.generate_password)
        button_layout.addWidget(generate_btn)

        copy_btn = QPushButton("Copier")
        copy_btn.clicked.connect(self.copy_password)
        button_layout.addWidget(copy_btn)

        toggle_btn = QPushButton("Voir/Cacher")
        toggle_btn.clicked.connect(self.toggle_visibility)
        button_layout.addWidget(toggle_btn)

        result_layout.addWidget(button_frame)
        layout.addWidget(result_group)

        # Évaluation de la force
        strength_group = QGroupBox("Force du mot de passe")
        strength_layout = QVBoxLayout(strength_group)

        self.strength_label = QLabel("En attente...")
        strength_layout.addWidget(self.strength_label)

        self.strength_bar = QProgressBar()
        self.strength_bar.setMaximum(100)
        strength_layout.addWidget(self.strength_bar)

        layout.addWidget(strength_group)

        # Bouton de fermeture
        close_btn = QPushButton("Fermer")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)

    def generate_password(self):
        """Génère un nouveau mot de passe"""
        try:
            length = self.length_spin.value()

            # Construction du jeu de caractères
            charset = ""

            if self.use_lowercase.isChecked():
                charset += string.ascii_lowercase
            if self.use_uppercase.isChecked():
                charset += string.ascii_uppercase
            if self.use_digits.isChecked():
                charset += string.digits
            if self.use_special.isChecked():
                charset += "!@#$%^&*()_+-=[]{}|;:,.<>?"

            # Exclusion des caractères ambigus
            if self.exclude_ambiguous.isChecked():
                for char in "0O1lI":
                    charset = charset.replace(char, "")

            if not charset:
                self.current_password = "Erreur: Aucun type de caractère sélectionné"
            else:
                # Génération sécurisée
                self.current_password = ''.join(secrets.choice(charset) for _ in range(length))

            # Mise à jour de l'affichage
            self.display_password()
            self.update_strength()

        except Exception as e:
            self.current_password = f"Erreur: {str(e)}"
            self.display_password()

    def display_password(self):
        """Affiche le mot de passe"""
        if self.password_visible:
            self.password_display.setText(self.current_password)
        else:
            hidden = "●" * len(self.current_password) if "Erreur" not in self.current_password else self.current_password
            self.password_display.setText(hidden)

    def toggle_visibility(self):
        """Bascule la visibilité du mot de passe"""
        self.password_visible = not self.password_visible
        self.display_password()

    def update_strength(self):
        """Met à jour l'évaluation de la force"""
        if "Erreur" in self.current_password:
            self.strength_label.setText("Impossible d'évaluer")
            self.strength_bar.setValue(0)
            return

        try:
            strength = self.password_service.evaluate_password_strength(self.current_password)
            score = strength['score']
            level = strength['strength']

            self.strength_bar.setValue(score)

            if score >= 80:
                color = "green"
                emoji = "🟢"
            elif score >= 60:
                color = "orange"
                emoji = "🟡"
            else:
                color = "red"
                emoji = "🔴"

            self.strength_label.setText(f"{emoji} {level} ({score}%)")
            self.strength_label.setStyleSheet(f"color: {color}; font-weight: bold;")

        except Exception as e:
            self.strength_label.setText(f"Erreur: {str(e)}")
            self.strength_bar.setValue(0)

    def copy_password(self):
        """Copie le mot de passe dans le presse-papier"""
        if "Erreur" not in self.current_password:
            try:
                clipboard = QApplication.clipboard()
                clipboard.setText(self.current_password)
                QMessageBox.information(self, "Copié", "Mot de passe copié dans le presse-papier !")
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Erreur de copie: {e}")