from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QClipboard
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit,
    QPushButton, QTextEdit, QGroupBox, QMessageBox, QProgressBar, QFrame,
    QCheckBox, QSpinBox, QApplication
)


class PasswordEntryDialog(QDialog):
    """Dialogue d'ajout/modification de mot de passe"""

    def __init__(self, parent, title, password_service, password_data=None, view_mode=False):
        super().__init__(parent)
        self.result = None
        self.password_service = password_service
        self.view_mode = view_mode

        # Configuration de la fenêtre
        self.setWindowTitle(title)
        self.setGeometry(300, 300, 600, 700)
        self.setModal(True)

        # Centre la fenêtre
        self.center_window()

        # Crée les widgets
        self.create_widgets(password_data)

        # Focus approprié
        if not view_mode:
            if password_data:
                self.password_entry.setFocus()
            else:
                self.title_entry.setFocus()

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

    def create_widgets(self, password_data):
        """Crée les widgets de la fenêtre"""
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Titre avec icône
        title_frame = QFrame()
        title_layout = QHBoxLayout(title_frame)
        title_layout.setContentsMargins(0, 0, 0, 20)

        icon = "👁️" if self.view_mode else ("✏️" if password_data else "➕")
        title_text = f"{icon} {'Détails' if self.view_mode else ('Modifier' if password_data else 'Nouveau')} mot de passe"

        title_label = QLabel(title_text)
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_layout.addWidget(title_label)
        title_layout.addStretch()

        main_layout.addWidget(title_frame)

        # Formulaire principal
        form_group = QGroupBox("Informations")
        form_layout = QGridLayout(form_group)
        form_layout.setSpacing(10)

        # Titre *
        title_label = QLabel("Titre *:")
        title_font = QFont()
        title_font.setBold(True)
        title_label.setFont(title_font)
        form_layout.addWidget(title_label, 0, 0)

        self.title_entry = QLineEdit(password_data['title'] if password_data else "")
        self.title_entry.setReadOnly(self.view_mode)
        form_layout.addWidget(self.title_entry, 0, 1)

        # URL
        form_layout.addWidget(QLabel("URL:"), 1, 0)
        self.url_entry = QLineEdit(password_data['url'] if password_data and password_data['url'] else "")
        self.url_entry.setReadOnly(self.view_mode)
        form_layout.addWidget(self.url_entry, 1, 1)

        # Nom d'utilisateur
        form_layout.addWidget(QLabel("Utilisateur:"), 2, 0)
        self.username_entry = QLineEdit(
            password_data['username'] if password_data and password_data['username'] else "")
        self.username_entry.setReadOnly(self.view_mode)
        form_layout.addWidget(self.username_entry, 2, 1)

        # Mot de passe avec outils
        self.create_password_section(form_layout, password_data, 3)

        # Notes
        self.create_notes_section(form_layout, password_data, 4)

        main_layout.addWidget(form_group)

        # Informations supplémentaires en mode vue
        if password_data and self.view_mode:
            self.create_info_section(main_layout, password_data)

        # Boutons
        self.create_buttons(main_layout)

    def create_password_section(self, parent_layout, password_data, row):
        """Crée la section mot de passe avec les outils"""
        # Label mot de passe
        pwd_label = QLabel("Mot de passe *:")
        pwd_font = QFont()
        pwd_font.setBold(True)
        pwd_label.setFont(pwd_font)
        parent_layout.addWidget(pwd_label, row, 0, Qt.AlignmentFlag.AlignTop)

        # Frame pour mot de passe et boutons
        password_frame = QFrame()
        password_layout = QHBoxLayout(password_frame)
        password_layout.setContentsMargins(0, 0, 0, 0)
        password_layout.setSpacing(5)

        # Champ mot de passe
        self.password_entry = QLineEdit(password_data['password'] if password_data else "")
        self.password_entry.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_entry.setReadOnly(self.view_mode)
        password_font = QFont("Courier")
        self.password_entry.setFont(password_font)
        self.password_entry.setMinimumWidth(300)
        password_layout.addWidget(self.password_entry)

        # Boutons d'outils
        if not self.view_mode:
            generate_btn = QPushButton("Générer")
            generate_btn.setMinimumWidth(80)
            generate_btn.setMaximumWidth(80)
            generate_btn.setToolTip("Générer un mot de passe")
            generate_btn.clicked.connect(self.generate_password)
            password_layout.addWidget(generate_btn)

        visibility_btn = QPushButton("Voir")
        visibility_btn.setMinimumWidth(60)
        visibility_btn.setMaximumWidth(60)
        visibility_btn.setToolTip("Afficher/masquer le mot de passe")
        visibility_btn.clicked.connect(self.toggle_password_visibility)
        password_layout.addWidget(visibility_btn)

        copy_btn = QPushButton("Copier")
        copy_btn.setMinimumWidth(70)
        copy_btn.setMaximumWidth(70)
        copy_btn.setToolTip("Copier le mot de passe")
        copy_btn.clicked.connect(self.copy_password)
        password_layout.addWidget(copy_btn)

        parent_layout.addWidget(password_frame, row, 1)
        self.password_visible = False

        # Évaluation de la force du mot de passe
        if password_data or not self.view_mode:
            self.create_strength_indicator(parent_layout, password_data, row + 1)

    def create_strength_indicator(self, parent_layout, password_data, row):
        """Crée l'indicateur de force du mot de passe"""
        if password_data:
            strength_frame = QFrame()
            strength_layout = QHBoxLayout(strength_frame)
            strength_layout.setContentsMargins(0, 5, 0, 0)

            strength = self.password_service.evaluate_password_strength(password_data['password'])

            strength_layout.addWidget(QLabel("Force:"))

            # Couleur selon la force
            if strength['score'] >= 80:
                color = "#27ae60"  # Vert
            elif strength['score'] >= 60:
                color = "#f39c12"  # Orange
            else:
                color = "#e74c3c"  # Rouge

            strength_label = QLabel(f"{strength['strength']} ({strength['score']}%)")
            strength_label.setStyleSheet(f"color: {color}; font-weight: bold;")
            strength_layout.addWidget(strength_label)

            # Barre de progression
            progress = QProgressBar()
            progress.setMaximum(100)
            progress.setValue(strength['score'])
            progress.setMaximumWidth(100)
            strength_layout.addWidget(progress)
            strength_layout.addStretch()

            parent_layout.addWidget(strength_frame, row, 1)

    def create_notes_section(self, parent_layout, password_data, row):
        """Crée la section notes"""
        parent_layout.addWidget(QLabel("Notes:"), row, 0, Qt.AlignmentFlag.AlignTop)

        # Zone de texte
        self.notes_text = QTextEdit()
        self.notes_text.setMaximumHeight(120)
        self.notes_text.setReadOnly(self.view_mode)

        # Contenu des notes
        if password_data and password_data['notes']:
            self.notes_text.setText(password_data['notes'])

        parent_layout.addWidget(self.notes_text, row, 1)

    def create_info_section(self, parent_layout, password_data):
        """Crée la section d'informations (mode vue)"""
        info_group = QGroupBox("Informations")
        info_layout = QVBoxLayout(info_group)

        # Dates formatées
        created_date = password_data['created_at'][:19] if password_data['created_at'] else "Inconnue"
        updated_date = password_data['updated_at'][:19] if password_data['updated_at'] else "Inconnue"

        info_layout.addWidget(QLabel(f"Créé le: {created_date}"))
        info_layout.addWidget(QLabel(f"Modifié le: {updated_date}"))

        # ID pour debug (optionnel)
        if password_data.get('id'):
            id_label = QLabel(f"ID: {password_data['id']}")
            id_label.setStyleSheet("color: gray; font-size: 9px;")
            info_layout.addWidget(id_label)

        parent_layout.addWidget(info_group)

    def create_buttons(self, parent_layout):
        """Crée les boutons d'action"""
        button_frame = QFrame()
        button_layout = QHBoxLayout(button_frame)

        if self.view_mode:
            close_btn = QPushButton("Fermer")
            close_btn.clicked.connect(self.reject)
            button_layout.addStretch()
            button_layout.addWidget(close_btn)
        else:
            # Raccourci clavier
            shortcut_label = QLabel("Ctrl+S pour enregistrer")
            shortcut_label.setStyleSheet("color: gray; font-size: 10px;")
            button_layout.addWidget(shortcut_label)
            button_layout.addStretch()

            # Boutons pour édition
            cancel_btn = QPushButton("Annuler")
            cancel_btn.clicked.connect(self.reject)
            button_layout.addWidget(cancel_btn)

            ok_btn = QPushButton("Enregistrer")
            ok_btn.clicked.connect(self.accept_dialog)
            ok_btn.setDefault(True)
            button_layout.addWidget(ok_btn)

        parent_layout.addWidget(button_frame)

    def generate_password(self):
        """Génère un nouveau mot de passe"""
        if self.view_mode:
            return

        # Génère un mot de passe fort par défaut
        new_password = self.password_service.generate_password(
            length=16,
            use_uppercase=True,
            use_lowercase=True,
            use_digits=True,
            use_special=True
        )

        self.password_entry.setText(new_password)

        # Met à jour l'indicateur de force
        strength = self.password_service.evaluate_password_strength(new_password)
        QMessageBox.information(self, "Mot de passe généré",
                                f"Nouveau mot de passe généré !\n"
                                f"Force: {strength['strength']} ({strength['score']}%)")

    def toggle_password_visibility(self):
        """Bascule la visibilité du mot de passe"""
        if self.password_visible:
            self.password_entry.setEchoMode(QLineEdit.EchoMode.Password)
            self.password_visible = False
        else:
            self.password_entry.setEchoMode(QLineEdit.EchoMode.Normal)
            self.password_visible = True

    def copy_password(self):
        """Copie le mot de passe dans le presse-papier"""
        password = self.password_entry.text()
        if password:
            try:
                clipboard = QApplication.clipboard()
                clipboard.setText(password)
                QMessageBox.information(self, "Copié", "Mot de passe copié dans le presse-papier")
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Impossible de copier : {e}")

    def accept_dialog(self):
        """Gère le clic sur OK/Enregistrer"""
        if self.view_mode:
            self.reject()
            return

        # Validation des champs obligatoires
        title = self.title_entry.text().strip()
        password = self.password_entry.text().strip()

        if not title:
            QMessageBox.critical(self, "Champ obligatoire", "Le titre est obligatoire")
            self.title_entry.setFocus()
            return

        if not password:
            QMessageBox.critical(self, "Champ obligatoire", "Le mot de passe est obligatoire")
            self.password_entry.setFocus()
            return

        # Récupération des autres champs
        url = self.url_entry.text().strip()
        username = self.username_entry.text().strip()
        notes = self.notes_text.toPlainText().strip()

        # Validation optionnelle de l'URL
        if url and not (url.startswith('http://') or url.startswith('https://')):
            reply = QMessageBox.question(self, "Format URL",
                                         "L'URL ne commence pas par http:// ou https://.\n"
                                         "Voulez-vous ajouter https:// automatiquement ?")
            if reply == QMessageBox.StandardButton.Yes:
                url = f"https://{url}"
                self.url_entry.setText(url)

        # Prépare le résultat
        self.result = {
            'title': title,
            'url': url,
            'username': username,
            'password': password,
            'notes': notes
        }

        self.accept()
