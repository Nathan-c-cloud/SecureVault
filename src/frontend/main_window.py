# Imports PySide6
import os
import signal
import sys
# Imports système
import time

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QTreeWidget, QTreeWidgetItem, QHeaderView,
    QMessageBox, QFrame, QGroupBox, QStatusBar, QMenu,
    QSizePolicy, QAbstractItemView, QDialog
)

# Imports du projet
try:
    from ..backend.password_service import PasswordService
    from ..utils.clipboard_manager import ClipboardManager
    from .dialogs.login_dialog import LoginDialog
    from .dialogs.password_entry_dialog import PasswordEntryDialog
    from .dialogs.generator_dialog import GeneratorDialog
except ImportError:
    # Essai avec import absolu si les imports relatifs échouent
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
    from src.backend.password_service import PasswordService
    from src.utils.clipboard_manager import ClipboardManager
    from src.frontend.dialogs.login_dialog import LoginDialog
    from src.frontend.dialogs.password_entry_dialog import PasswordEntryDialog
    from src.frontend.dialogs.generator_dialog import GeneratorDialog


class MainWindow(QMainWindow):
    """Interface graphique principale de l'application"""

    def __init__(self, db_path=None):
        super().__init__()
        self.setWindowTitle("SecureVault")
        self.setGeometry(70, 70, 1300, 800)
        self.setMinimumSize(800, 600)

        # Services
        self.password_service = PasswordService(db_path)
        self.clipboard_manager = ClipboardManager(auto_clear_delay=30)

        # Variables pour la session
        self.last_activity = time.time()
        self.session_timeout = 300  # 5 minutes
        self.is_locked = True
        self.closing_app = False  # Flag pour contrôler la confirmation de fermeture

        # Configuration du style
        self.setup_styles()

        # Interface utilisateur
        self.setup_ui()

        # Démarre la surveillance de session
        self.start_session_monitor()

        # Configuration de la gestion des signaux (Ctrl+C)
        self.setup_signal_handling()

        # Timer pour lancer le login après un court délai
        QTimer.singleShot(100, self.show_login)

    def _delayed_login(self):
        """Lance le login après que la fenêtre soit prête"""
        self.show()
        QTimer.singleShot(200, self.show_login)

    def setup_signal_handling(self):
        """Configure la gestion des signaux système (Ctrl+C)"""

        def signal_handler(signum, frame):
            print("\n🛑 Arrêt demandé (Ctrl+C)")
            self.closing_app = True
            QApplication.instance().quit()

        signal.signal(signal.SIGINT, signal_handler)

        # Timer simple pour traiter les signaux
        self.signal_timer = QTimer()
        self.signal_timer.timeout.connect(lambda: None)
        self.signal_timer.start(500)

    def setup_styles(self):
        """Configure les styles de l'interface"""
        # Couleurs de l'application
        self.colors = {
            'primary': '#3498db',
            'success': '#27ae60',
            'warning': '#f39c12',
            'danger': '#e74c3c',
            'light': '#ecf0f1',
            'dark': '#2c3e50',
            'brown': '#8B4513',
            'lightblue': '#87CEEB'
        }

        # Style CSS pour l'application
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {self.colors['light']};
            }}
            QPushButton {{
                padding: 8px 16px;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                background-color: white;
                font-size: 11px;
            }}
            QPushButton:hover {{
                background-color: #ecf0f1;
            }}
            QPushButton.success {{
                background-color: {self.colors['success']};
                color: white;
                border: 1px solid {self.colors['success']};
            }}
            QPushButton.danger {{
                background-color: {self.colors['danger']};
                color: white;
                border: 1px solid {self.colors['danger']};
            }}
            QLineEdit {{
                padding: 6px;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                font-size: 11px;
            }}
            QTreeWidget {{
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                alternate-background-color: #f8f9fa;
            }}
            QTreeWidget::item {{
                padding: 6px;
                border-bottom: 1px solid #ecf0f1;
            }}
            QTreeWidget::item:selected {{
                background-color: {self.colors['primary']};
                color: white;
            }}
            QGroupBox {{
                font-weight: bold;
                font-size: 12px;
                border: 2px solid #bdc3c7;
                border-radius: 8px;
                margin: 10px 0px;
                padding-top: 10px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
                background-color: {self.colors['light']};
            }}
        """)

    def setup_ui(self):
        """Configure l'interface utilisateur"""
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Layout principal
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)

        # En-tête avec titre et statistiques
        self.setup_header(main_layout)

        # Barre d'outils avec recherche et actions
        self.setup_toolbar(main_layout)

        # Zone principale avec liste des mots de passe
        self.setup_password_list(main_layout)

        # Barre de statut
        self.setup_status_bar()

        # Menu contextuel
        self.setup_context_menu()

        # Initialement désactivé
        self.set_ui_enabled(False)

    def setup_header(self, parent_layout):
        """Configure l'en-tête avec titre et statistiques"""
        header_frame = QFrame()
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(0, 0, 0, 0)

        # Titre principal
        title_label = QLabel("Gestionnaire de Mots de Passe")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {self.colors['brown']};")
        header_layout.addWidget(title_label)

        # Spacer pour pousser les stats à droite
        header_layout.addStretch()

        # Frame pour les statistiques
        self.stats_frame = QFrame()
        stats_layout = QHBoxLayout(self.stats_frame)
        stats_layout.setContentsMargins(0, 0, 0, 0)

        # Labels de statistiques
        self.stats_labels = {}
        stats = ['total', 'weak', 'session']
        for stat in stats:
            self.stats_labels[stat] = QLabel("")
            stats_font = QFont()
            stats_font.setPointSize(12)
            self.stats_labels[stat].setFont(stats_font)
            self.stats_labels[stat].setStyleSheet("color: #7f8c8d; padding: 0 10px;")
            stats_layout.addWidget(self.stats_labels[stat])

        header_layout.addWidget(self.stats_frame)
        parent_layout.addWidget(header_frame)

    def setup_toolbar(self, parent_layout):
        """Configure la barre d'outils"""
        toolbar_frame = QFrame()
        toolbar_layout = QHBoxLayout(toolbar_frame)
        toolbar_layout.setContentsMargins(0, 0, 0, 0)

        # Section recherche
        # search_label = QLabel("🔍")
        # search_label.setStyleSheet("font-size: 16px;")
        # toolbar_layout.addWidget(search_label)

        self.search_entry = QLineEdit()
        self.search_entry.setPlaceholderText("Rechercher dans vos mots de passe...")
        self.search_entry.setMinimumWidth(300)
        self.search_entry.textChanged.connect(self.on_search_change)
        toolbar_layout.addWidget(self.search_entry)

        toolbar_layout.addStretch()

        # Boutons d'action
        self.action_buttons = {}

        self.action_buttons['add'] = QPushButton("+ Ajouter")
        self.action_buttons['add'].clicked.connect(self.add_password)
        self.action_buttons['add'].setProperty("class", "success")
        toolbar_layout.addWidget(self.action_buttons['add'])

        self.action_buttons['generator'] = QPushButton("Générateur")
        self.action_buttons['generator'].clicked.connect(self.show_generator)
        toolbar_layout.addWidget(self.action_buttons['generator'])

        self.action_buttons['refresh'] = QPushButton("Actualiser")
        self.action_buttons['refresh'].clicked.connect(self.refresh_data)
        toolbar_layout.addWidget(self.action_buttons['refresh'])

        self.action_buttons['lock'] = QPushButton("Verrouiller")
        self.action_buttons['lock'].clicked.connect(self.logout)
        self.action_buttons['lock'].setProperty("class", "danger")
        toolbar_layout.addWidget(self.action_buttons['lock'])

        parent_layout.addWidget(toolbar_frame)

    def setup_password_list(self, parent_layout):
        """Configure la liste des mots de passe"""
        # GroupBox pour la liste
        list_group = QGroupBox("Vos mots de passe")
        list_layout = QVBoxLayout(list_group)

        # Configuration du TreeWidget
        self.password_tree = QTreeWidget()
        self.password_tree.setHeaderLabels([
            'Titre', 'URL', 'Utilisateur', 'Force', 'Modifié'
        ])

        # Configuration des colonnes
        header = self.password_tree.header()
        header.setDefaultSectionSize(200)
        header.setMinimumSectionSize(100)
        header.resizeSection(0, 250)  # Titre
        header.resizeSection(1, 280)  # URL
        header.resizeSection(2, 200)  # Utilisateur
        header.resizeSection(3, 140)  # Force
        header.resizeSection(4, 130)  # Modifié

        # Permet le redimensionnement et tri
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setStretchLastSection(True)
        header.setSortIndicatorShown(True)
        header.sectionClicked.connect(self.sort_column)

        # Configuration de l'affichage
        self.password_tree.setAlternatingRowColors(True)
        self.password_tree.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.password_tree.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)

        # Événements
        self.password_tree.itemDoubleClicked.connect(self.view_password)
        self.password_tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.password_tree.customContextMenuRequested.connect(self.show_context_menu)

        list_layout.addWidget(self.password_tree)
        parent_layout.addWidget(list_group)

    def setup_context_menu(self):
        """Configure le menu contextuel"""
        self.context_menu = QMenu(self)

        view_action = self.context_menu.addAction("Voir les détails")
        view_action.triggered.connect(self.view_password)

        copy_pwd_action = self.context_menu.addAction("Copier mot de passe")
        copy_pwd_action.triggered.connect(self.copy_password)

        copy_user_action = self.context_menu.addAction("Copier nom d'utilisateur")
        copy_user_action.triggered.connect(self.copy_username)

        self.context_menu.addSeparator()

        edit_action = self.context_menu.addAction("Modifier")
        edit_action.triggered.connect(self.edit_password)

        regen_action = self.context_menu.addAction("Régénérer mot de passe")
        regen_action.triggered.connect(self.regenerate_password)

        self.context_menu.addSeparator()

        delete_action = self.context_menu.addAction("Supprimer")
        delete_action.triggered.connect(self.delete_password)

    def setup_status_bar(self):
        """Configure la barre de statut"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        self.status_bar.showMessage("Prêt")

        # Indicateur de session
        self.session_indicator = QLabel("Lock")
        self.session_indicator.setStyleSheet("color: red; font-weight: bold; padding: 5px;")
        self.status_bar.addPermanentWidget(self.session_indicator)

    def set_ui_enabled(self, enabled):
        """Active/désactive l'interface utilisateur"""
        # Boutons d'action
        for button in self.action_buttons.values():
            button.setEnabled(enabled)

        # Champ de recherche
        self.search_entry.setEnabled(enabled)

        # Indicateur de session
        if enabled:
            self.session_indicator.setText("🔓")
            self.session_indicator.setStyleSheet("color: green; font-weight: bold; padding: 5px;")
        else:
            self.session_indicator.setText("🔒")
            self.session_indicator.setStyleSheet("color: red; font-weight: bold; padding: 5px;")
            # Vide la liste
            self.password_tree.clear()
            # Reset des statistiques
            for label in self.stats_labels.values():
                label.setText("")

    def update_stats(self):
        """Met à jour les statistiques affichées"""
        if not self.password_service.is_authenticated():
            return

        try:
            stats = self.password_service.get_dashboard_stats()

            self.stats_labels['total'].setText(f"{stats['total_passwords']} mots de passe")

            if stats['weak_passwords_count'] > 0:
                self.stats_labels['weak'].setText(f"{stats['weak_passwords_count']} faibles")
                self.stats_labels['weak'].setStyleSheet(f"color: {self.colors['warning']}; padding: 0 10px;")
            else:
                self.stats_labels['weak'].setText("Tous forts")
                self.stats_labels['weak'].setStyleSheet(f"color: {self.colors['success']}; padding: 0 10px;")

            session_duration = stats['session_duration']
            minutes = session_duration // 60
            self.stats_labels['session'].setText(f"Session: {minutes} min")

        except Exception as e:
            print(f"Erreur lors de la mise à jour des stats: {e}")

    def show_login(self):
        """Affiche la fenêtre de connexion"""
        self.is_locked = True
        self.set_ui_enabled(False)

        try:
            is_setup = not self.password_service.has_master_password()

            if is_setup:
                dialog = LoginDialog(
                    self,
                    "Configuration initiale",
                    "Bienvenue ! Définissez votre mot de passe maître sécurisé:",
                    is_setup=True
                )
            else:
                dialog = LoginDialog(
                    self,
                    "Authentification",
                    "Entrez votre mot de passe maître:"
                )

            if dialog.exec() == QDialog.DialogCode.Accepted and dialog.result:
                password = dialog.result

                if is_setup:
                    print(f"🔧 Configuration du mot de passe maître...")
                    success, message = self.password_service.setup_master_password(password)
                    print(f"📝 Résultat configuration: {success}, Message: {message}")
                else:
                    print(f"🔐 Tentative d'authentification...")
                    success, message = self.password_service.authenticate_user(password)

                if success:
                    self.is_locked = False
                    self.set_ui_enabled(True)
                    self.load_passwords()
                    self.update_activity()
                    self.status_bar.showMessage("Connecté avec succès")
                    self.update_stats()
                    print("✅ Connexion réussie")
                    return  # Arrêter ici si connexion réussie
                else:
                    print(f"❌ Erreur: {message}")
                    QMessageBox.critical(self, "Erreur d'authentification", message)
                    # Pour la configuration initiale, ne pas reboucler automatiquement
                    if is_setup:
                        reply = QMessageBox.question(
                            self,
                            "Configuration échouée",
                            f"La configuration a échoué: {message}\n\nVoulez-vous réessayer ?",
                            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                        )
                        if reply == QMessageBox.StandardButton.Yes:
                            QTimer.singleShot(100, self.show_login)
                        else:
                            self.closing_app = True
                            self.close()
                    else:
                        # Pour l'authentification, réessayer automatiquement
                        QTimer.singleShot(100, self.show_login)
            else:
                # Si dialog annulé, fermer l'application
                print("🚪 Dialogue annulé par l'utilisateur")
                self.closing_app = True
                self.close()

        except Exception as e:
            print(f"💥 Exception dans show_login: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Erreur", f"Erreur lors de l'authentification : {e}")
            # En cas d'erreur, fermer l'application
            self.closing_app = True
            self.close()

    def logout(self):
        """Déconnecte l'utilisateur"""
        self.password_service.logout()
        if hasattr(self, 'clipboard_manager'):
            self.clipboard_manager.cancel_auto_clear()
        self.is_locked = True
        self.set_ui_enabled(False)
        self.status_bar.showMessage("Session verrouillée")
        QTimer.singleShot(100, self.show_login)

    def load_passwords(self):
        """Charge les mots de passe dans la liste"""
        # Vide la liste
        self.password_tree.clear()

        try:
            # Charge les mots de passe
            passwords = self.password_service.get_all_passwords()

            for password in passwords:
                # Évalue la force du mot de passe
                strength = self.password_service.evaluate_password_strength(password['password'])
                strength_text = f"{strength['strength']} ({strength['score']}%)"

                # Formate la date
                updated_date = password['updated_at'][:10] if password['updated_at'] else ""

                # Tronque les valeurs trop longues
                title = password['title'][:50] + "..." if len(password['title']) > 50 else password['title']
                url = password['url'][:60] + "..." if password['url'] and len(password['url']) > 60 else password[
                                                                                                             'url'] or ""
                username = password['username'][:30] + "..." if password['username'] and len(
                    password['username']) > 30 else \
                    password['username'] or ""

                # Crée l'item
                item = QTreeWidgetItem([
                    title,
                    url,
                    username,
                    strength_text,
                    updated_date
                ])

                # Stocke l'ID dans les données de l'item
                item.setData(0, Qt.ItemDataRole.UserRole, password['id'])

                # Couleur selon la force
                if strength['score'] >= 80:
                    item.setBackground(3, Qt.GlobalColor.green)
                    item.setForeground(3, Qt.GlobalColor.green)
                elif strength['score'] >= 60:
                    item.setBackground(3, Qt.GlobalColor.yellow)
                    item.setForeground(3, Qt.GlobalColor.yellow)
                else:
                    item.setBackground(3, Qt.GlobalColor.red)
                    item.setForeground(3, Qt.GlobalColor.red)

                self.password_tree.addTopLevelItem(item)

            count = len(passwords)
            self.status_bar.showMessage(f"{count} mot(s) de passe chargé(s)")
            self.update_stats()

        except Exception as e:
            print(f"Erreur lors du chargement des mots de passe : {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Erreur", f"Erreur lors du chargement des données : {e}")

    def on_search_change(self, query):
        """Gère le changement dans la recherche"""
        if self.is_locked:
            return

        query = query.strip()

        # Vide la liste
        self.password_tree.clear()

        try:
            # Charge les mots de passe filtrés
            passwords = self.password_service.search_passwords(
                query) if query else self.password_service.get_all_passwords()

            for password in passwords:
                strength = self.password_service.evaluate_password_strength(password['password'])
                strength_text = f"{strength['strength']} ({strength['score']}%)"

                updated_date = password['updated_at'][:10] if password['updated_at'] else ""

                title = password['title'][:50] + "..." if len(password['title']) > 50 else password['title']
                url = password['url'][:60] + "..." if password['url'] and len(password['url']) > 60 else password[
                                                                                                             'url'] or ""
                username = password['username'][:30] + "..." if password['username'] and len(
                    password['username']) > 30 else \
                    password['username'] or ""

                item = QTreeWidgetItem([
                    title,
                    url,
                    username,
                    strength_text,
                    updated_date
                ])
                item.setData(0, Qt.ItemDataRole.UserRole, password['id'])
                self.password_tree.addTopLevelItem(item)

            count = len(passwords)
            if query:
                self.status_bar.showMessage(f"{count} résultat(s) pour '{query}'")
            else:
                self.status_bar.showMessage(f"{count} mot(s) de passe affiché(s)")

        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de la recherche : {e}")

    def sort_column(self, column):
        """Trie les données par colonne"""
        if self.is_locked:
            return

        current_order = self.password_tree.header().sortIndicatorOrder()
        new_order = Qt.SortOrder.DescendingOrder if current_order == Qt.SortOrder.AscendingOrder else Qt.SortOrder.AscendingOrder

        self.password_tree.sortItems(column, new_order)
        self.status_bar.showMessage(f"Trié par colonne {column + 1}")

    def refresh_data(self):
        """Actualise les données"""
        if not self.is_locked:
            self.load_passwords()
            self.status_bar.showMessage("Données actualisées")

    def add_password(self):
        """Ajoute un nouveau mot de passe"""
        if self.is_locked:
            return

        dialog = PasswordEntryDialog(
            self,
            "Ajouter un nouveau mot de passe",
            self.password_service
        )

        if dialog.exec() == QDialog.DialogCode.Accepted and dialog.result:
            data = dialog.result
            success, message = self.password_service.add_password_entry(
                data['title'], data['url'], data['username'],
                data['password'], data['notes']
            )

            if success:
                self.load_passwords()
                QMessageBox.information(self, "Succès", message)
            else:
                QMessageBox.critical(self, "Erreur", message)

    def view_password(self, event=None):
        """Affiche les détails d'un mot de passe"""
        if self.is_locked:
            return

        current_item = self.password_tree.currentItem()
        if not current_item:
            return

        password_data = self._get_selected_password()
        if password_data:
            dialog = PasswordEntryDialog(
                self,
                f"Détails - {password_data['title']}",
                self.password_service,
                password_data,
                view_mode=True
            )
            dialog.exec()

    def edit_password(self):
        """Modifie un mot de passe existant"""
        if self.is_locked:
            return

        password_data = self._get_selected_password()
        if not password_data:
            QMessageBox.warning(self, "Sélection", "Veuillez sélectionner un mot de passe à modifier")
            return

        dialog = PasswordEntryDialog(
            self,
            f"Modifier - {password_data['title']}",
            self.password_service,
            password_data
        )

        if dialog.exec() == QDialog.DialogCode.Accepted and dialog.result:
            data = dialog.result
            success, message = self.password_service.update_password_entry(
                password_data['id'], data['title'], data['url'],
                data['username'], data['password'], data['notes']
            )

            if success:
                self.load_passwords()
                QMessageBox.information(self, "Succès", message)
            else:
                QMessageBox.critical(self, "Erreur", message)

    def delete_password(self):
        """Supprime un mot de passe"""
        if self.is_locked:
            return

        password_data = self._get_selected_password()
        if not password_data:
            QMessageBox.warning(self, "Sélection", "Veuillez sélectionner un mot de passe à supprimer")
            return

        # Confirmation avec détails
        reply = QMessageBox.question(
            self,
            "Confirmation de suppression",
            f"Êtes-vous sûr de vouloir supprimer définitivement :\n\n"
            f"Titre : {password_data['title']}\n"
            f"URL : {password_data['url'] or 'Aucune'}\n"
            f"Utilisateur : {password_data['username'] or 'Aucun'}\n\n"
            f"Cette action est irréversible !",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        success, message = self.password_service.delete_password_entry(password_data['id'])

        if success:
            self.load_passwords()
            QMessageBox.information(self, "Succès", message)
        else:
            QMessageBox.critical(self, "Erreur", message)

    def copy_password(self):
        """Copie le mot de passe dans le presse-papier"""
        if self.is_locked:
            return

        password_data = self._get_selected_password()
        if not password_data:
            QMessageBox.warning(self, "Sélection", "Veuillez sélectionner un mot de passe à copier")
            return

        success, message = self.clipboard_manager.copy_to_clipboard(password_data['password'])
        if success:
            self.status_bar.showMessage(f"{message}")
        else:
            QMessageBox.critical(self, "Erreur", message)

    def copy_username(self):
        """Copie le nom d'utilisateur dans le presse-papier"""
        if self.is_locked:
            return

        password_data = self._get_selected_password()
        if not password_data:
            QMessageBox.warning(self, "Sélection", "Veuillez sélectionner une entrée")
            return

        if not password_data['username']:
            QMessageBox.information(self, "Information", "Aucun nom d'utilisateur défini pour cette entrée")
            return

        success, message = self.clipboard_manager.copy_to_clipboard(password_data['username'], auto_clear=False)
        if success:
            self.status_bar.showMessage("👤 Nom d'utilisateur copié")
        else:
            QMessageBox.critical(self, "Erreur", message)

    def regenerate_password(self):
        """Régénère le mot de passe d'une entrée"""
        if self.is_locked:
            return

        password_data = self._get_selected_password()
        if not password_data:
            QMessageBox.warning(self, "Sélection", "Veuillez sélectionner une entrée")
            return

        reply = QMessageBox.question(
            self,
            "Régénérer le mot de passe",
            f"Voulez-vous générer un nouveau mot de passe pour '{password_data['title']}'?\n\n"
            f"L'ancien mot de passe sera remplacé définitivement.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        # Génère un nouveau mot de passe fort
        new_password = self.password_service.generate_password(length=16, use_special=True)

        # Met à jour l'entrée
        success, message = self.password_service.update_password_entry(
            password_data['id'], password_data['title'], password_data['url'],
            password_data['username'], new_password, password_data['notes']
        )

        if success:
            self.load_passwords()
            # Copie automatiquement le nouveau mot de passe
            self.clipboard_manager.copy_to_clipboard(new_password)
            QMessageBox.information(
                self,
                "Mot de passe régénéré",
                f"Nouveau mot de passe généré et copié dans le presse-papier !\n\n"
                f"Force : {self.password_service.evaluate_password_strength(new_password)['strength']}"
            )
        else:
            QMessageBox.critical(self, "Erreur", message)

    def show_context_menu(self, point):
        """Affiche le menu contextuel"""
        if self.is_locked:
            return

        item = self.password_tree.itemAt(point)
        if item:
            self.password_tree.setCurrentItem(item)
            self.context_menu.exec(self.password_tree.mapToGlobal(point))

    def show_generator(self):
        """Affiche le générateur de mots de passe"""
        if self.is_locked:
            return

        GeneratorDialog(self, self.password_service)

    def _get_selected_password(self):
        """Récupère les données du mot de passe sélectionné"""
        current_item = self.password_tree.currentItem()
        if not current_item:
            return None

        # Récupère l'ID
        password_id = current_item.data(0, Qt.ItemDataRole.UserRole)
        if password_id is None:
            return None

        return self.password_service.get_password_by_id(password_id)

    def update_activity(self, event=None):
        """Met à jour l'heure de dernière activité"""
        if not self.is_locked:
            self.last_activity = time.time()

    def start_session_monitor(self):
        """Démarre la surveillance de session avec un timer Qt"""
        self.session_timer = QTimer()
        self.session_timer.timeout.connect(self._check_session_timeout)
        self.session_timer.start(30000)  # Vérifie toutes les 30 secondes

    def _check_session_timeout(self):
        """Vérifie si la session a expiré"""
        if not self.is_locked and time.time() - self.last_activity > self.session_timeout:
            QMessageBox.warning(
                self,
                "Session expirée",
                f"Session expirée après {self.session_timeout // 60} minutes d'inactivité."
            )
            self.logout()

    def run(self):
        """Lance l'application"""
        try:
            # Centre la fenêtre
            screen = QApplication.primaryScreen().geometry()
            x = (screen.width() - self.width()) // 2
            y = (screen.height() - self.height()) // 2
            self.move(x, y)

            self.show()
            return QApplication.instance().exec()
        except Exception as e:
            QMessageBox.critical(self, "Erreur fatale", f"Erreur : {e}")
            return 1
        finally:
            self.cleanup()

    def closeEvent(self, event):
        """Gère la fermeture de l'application"""
        if not self.closing_app:
            reply = QMessageBox.question(
                self,
                "Quitter l'application",
                "Voulez-vous vraiment quitter ?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply != QMessageBox.StandardButton.Yes:
                event.ignore()
                return

        # Nettoyage
        self.cleanup()
        event.accept()

    def cleanup(self):
        """Nettoie les ressources avant fermeture"""
        if hasattr(self, 'signal_timer'):
            self.signal_timer.stop()
        if hasattr(self, 'session_timer'):
            self.session_timer.stop()
        if hasattr(self, 'password_service'):
            self.password_service.logout()
        if hasattr(self, 'clipboard_manager'):
            self.clipboard_manager.cancel_auto_clear()
