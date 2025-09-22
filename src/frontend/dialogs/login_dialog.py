from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QPixmap
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QFrame, QMessageBox, QApplication, QCheckBox, QGroupBox
)


class LoginDialog(QDialog):
    """Dialogue de connexion/configuration du mot de passe maître"""

    def __init__(self, parent, title, message, is_setup=False):
        super().__init__(parent)
        self.result = None
        self.is_setup = is_setup

        # Configuration de la fenêtre
        self.setWindowTitle(title)
        self.setFixedSize(450, 350)
        self.setModal(True)

        # Centre la fenêtre
        self.center_window()

        # Crée l'interface
        self.create_widgets(message)

        # Focus sur le champ mot de passe après un délai
        from PySide6.QtCore import QTimer
        QTimer.singleShot(100, lambda: self.password_entry.setFocus())

    def center_window(self):
        """Centre la fenêtre sur l'écran"""
        if self.parent():
            parent_geo = self.parent().geometry()
            x = parent_geo.x() + (parent_geo.width() - self.width()) // 2
            y = parent_geo.y() + (parent_geo.height() - self.height()) // 2
            self.move(x, y)
        else:
            screen = QApplication.primaryScreen().geometry()
            x = (screen.width() - self.width()) // 2
            y = (screen.height() - self.height()) // 2
            self.move(x, y)

    def create_widgets(self, message):
        """Crée les widgets de la fenêtre"""
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Icône et titre
        title_frame = QFrame()
        title_layout = QVBoxLayout(title_frame)
        title_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon_label = QLabel("🔐")
        icon_font = QFont()
        icon_font.setPointSize(36)
        icon_label.setFont(icon_font)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_layout.addWidget(icon_label)

        message_label = QLabel(message)
        message_font = QFont()
        message_font.setPointSize(12)
        message_label.setFont(message_font)
        message_label.setWordWrap(True)
        message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_layout.addWidget(message_label)

        main_layout.addWidget(title_frame)

        # Champ mot de passe
        password_group = QGroupBox("Authentification")
        password_layout = QVBoxLayout(password_group)

        password_layout.addWidget(QLabel("Mot de passe:"))

        self.password_entry = QLineEdit()
        self.password_entry.setEchoMode(QLineEdit.EchoMode.Password)
        password_font = QFont()
        password_font.setPointSize(12)
        self.password_entry.setFont(password_font)
        password_layout.addWidget(self.password_entry)

        if self.is_setup:
            # Champ de confirmation pour la configuration
            password_layout.addWidget(QLabel("Confirmez le mot de passe:"))

            self.confirm_entry = QLineEdit()
            self.confirm_entry.setEchoMode(QLineEdit.EchoMode.Password)
            self.confirm_entry.setFont(password_font)
            password_layout.addWidget(self.confirm_entry)

            # Conseils de sécurité
            tips_group = QGroupBox("💡 Conseils de sécurité")
            tips_layout = QVBoxLayout(tips_group)

            tips_text = ("• Utilisez au moins 8 caractères\n"
                         "• Mélangez majuscules, minuscules, chiffres\n"
                         "• Incluez des caractères spéciaux (!@#$%...)\n"
                         "• Évitez les mots du dictionnaire\n"
                         "• Ce mot de passe ne peut PAS être récupéré !")

            tips_label = QLabel(tips_text)
            tips_label.setStyleSheet("color: #d35400;")
            tips_layout.addWidget(tips_label)

            main_layout.addWidget(tips_group)

        main_layout.addWidget(password_group)

        # Boutons
        button_frame = QFrame()
        button_layout = QHBoxLayout(button_frame)
        button_layout.addStretch()

        cancel_btn = QPushButton("Annuler")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(self.accept_login)
        ok_btn.setDefault(True)
        button_layout.addWidget(ok_btn)

        main_layout.addWidget(button_frame)

    def accept_login(self):
        """Gère le clic sur OK"""
        password = self.password_entry.text().strip()

        if not password:
            QMessageBox.critical(self, "Erreur", "Veuillez entrer un mot de passe")
            self.password_entry.setFocus()
            return

        if self.is_setup:
            confirm = self.confirm_entry.text().strip()
            if password != confirm:
                QMessageBox.critical(self, "Erreur", "Les mots de passe ne correspondent pas")
                self.confirm_entry.clear()
                self.confirm_entry.setFocus()
                return

            if len(password) < 8:
                QMessageBox.critical(self, "Erreur",
                                     "Le mot de passe doit contenir au moins 8 caractères")
                self.password_entry.setFocus()
                return

            # Validation basique de la force
            if password.lower() in ['password', '12345678', 'motdepasse', 'admin', 'azerty', 'qwerty']:
                reply = QMessageBox.question(self, "Mot de passe faible",
                                             "Ce mot de passe est très faible. Voulez-vous continuer ?")
                if reply != QMessageBox.StandardButton.Yes:
                    self.password_entry.setFocus()
                    return

            # Vérification de la complexité
            has_upper = any(c.isupper() for c in password)
            has_lower = any(c.islower() for c in password)
            has_digit = any(c.isdigit() for c in password)
            has_special = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)

            complexity_score = sum([has_upper, has_lower, has_digit, has_special])

            if complexity_score < 3:
                reply = QMessageBox.question(self, "Mot de passe simple",
                                             f"Votre mot de passe pourrait être plus complexe.\n"
                                             f"Il contient : {'✓' if has_upper else '✗'} Majuscules, "
                                             f"{'✓' if has_lower else '✗'} Minuscules, "
                                             f"{'✓' if has_digit else '✗'} Chiffres, "
                                             f"{'✓' if has_special else '✗'} Caractères spéciaux\n\n"
                                             f"Voulez-vous continuer ?")
                if reply != QMessageBox.StandardButton.Yes:
                    self.password_entry.setFocus()
                    return

        print(f"🔑 Mot de passe validé, longueur: {len(password)}")
        self.result = password
        self.accept()

    def keyPressEvent(self, event):
        """Gère les touches pressées"""
        if event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
            self.accept_login()
        elif event.key() == Qt.Key.Key_Escape:
            self.reject()
        else:
            super().keyPressEvent(event)
