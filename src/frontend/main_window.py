import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import os
import sys

try:
    from ..backend.password_service import PasswordService
    from ..utils.clipboard_manager import ClipboardManager
    from .dialogs.login_dialog import LoginDialog
    from .dialogs.password_entry_dialog import PasswordEntryDialog
    from .dialogs.generator_dialog import GeneratorDialog
except ImportError as e:
    print(f"Erreur d'import dans main_window.py : {e}")
    # Essai avec import absolu
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
    try:
        from src.backend.password_service import PasswordService
        from src.utils.clipboard_manager import ClipboardManager
        from src.frontend.dialogs.login_dialog import LoginDialog
        from src.frontend.dialogs.password_entry_dialog import PasswordEntryDialog
        from src.frontend.dialogs.generator_dialog import GeneratorDialog
        print("✅ Imports réussis avec chemin absolu")
    except ImportError as e2:
        print(f"Erreur d'import critique : {e2}")
        raise


class MainWindow:
    """Interface graphique principale de l'application"""

    def __init__(self, db_path=None):
        self.root = tk.Tk()
        self.root.title("🔐 Gestionnaire de Mots de Passe Sécurisé")
        self.root.geometry("1200x800")
        self.root.minsize(900, 600)

        # Cache la fenêtre principale au début
        self.root.withdraw()

        # Services
        self.password_service = PasswordService(db_path)
        self.clipboard_manager = ClipboardManager(auto_clear_delay=30)
        self.clipboard_manager.set_fallback_widget(self.root)

        # Variables pour la session
        self.last_activity = time.time()
        self.session_timeout = 300  # 5 minutes
        self.is_locked = True

        # Configuration du style
        self.setup_styles()

        # Interface utilisateur
        self.setup_ui()

        # Démarre la surveillance de session
        self.start_session_monitor()

        # Affiche la fenêtre et lance le login après un court délai
        self.root.after(100, self._delayed_login)

    def _delayed_login(self):
        """Lance le login après que la fenêtre soit prête"""
        self.root.deiconify()  # Réaffiche la fenêtre
        self.root.update()     # Force la mise à jour
        self.show_login()

    def setup_styles(self):
        """Configure les styles de l'interface"""
        style = ttk.Style()

        # Thème moderne
        try:
            style.theme_use('clam')
        except:
            pass

        # Styles personnalisés
        style.configure('Title.TLabel', font=('Arial', 18, 'bold'), foreground='#2c3e50')
        style.configure('Action.TButton', font=('Arial', 10), padding=(10, 5))
        style.configure('Danger.TButton', font=('Arial', 10), foreground='white', background='#e74c3c')
        style.configure('Success.TButton', font=('Arial', 10), foreground='white', background='#27ae60')
        style.configure('Treeview.Heading', font=('Arial', 10, 'bold'))
        style.configure('Stats.TLabel', font=('Arial', 9), foreground='#7f8c8d')

        # Couleurs de l'application
        self.colors = {
            'primary': '#3498db',
            'success': '#27ae60',
            'warning': '#f39c12',
            'danger': '#e74c3c',
            'light': '#ecf0f1',
            'dark': '#2c3e50'
        }

        self.root.configure(bg=self.colors['light'])

    def setup_ui(self):
        """Configure l'interface utilisateur"""

        # Frame principale avec padding
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configuration du redimensionnement
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)

        # En-tête avec titre et statistiques
        self.setup_header(main_frame)

        # Barre d'outils avec recherche et actions
        self.setup_toolbar(main_frame)

        # Zone principale avec liste des mots de passe
        self.setup_password_list(main_frame)

        # Barre de statut
        self.setup_status_bar(main_frame)

        # Initialement désactivé
        self.set_ui_enabled(False)

    def setup_header(self, parent):
        """Configure l'en-tête avec titre et statistiques"""
        header_frame = ttk.Frame(parent)
        header_frame.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))
        header_frame.columnconfigure(0, weight=1)

        # Titre principal
        title_label = ttk.Label(header_frame, text="🔐 Gestionnaire de Mots de Passe", 
                               style='Title.TLabel')
        title_label.grid(row=0, column=0, sticky=tk.W)

        # Frame pour les statistiques
        self.stats_frame = ttk.Frame(header_frame)
        self.stats_frame.grid(row=0, column=1, sticky=tk.E)

        # Labels de statistiques
        self.stats_labels = {}
        stats = ['total', 'weak', 'session']
        for i, stat in enumerate(stats):
            self.stats_labels[stat] = ttk.Label(self.stats_frame, text="", style='Stats.TLabel')
            self.stats_labels[stat].grid(row=0, column=i, padx=(15, 0))

    def setup_toolbar(self, parent):
        """Configure la barre d'outils"""
        toolbar_frame = ttk.Frame(parent)
        toolbar_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        toolbar_frame.columnconfigure(1, weight=1)

        # Section recherche
        search_label = ttk.Label(toolbar_frame, text="🔍")
        search_label.grid(row=0, column=0, padx=(0, 5))

        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.on_search_change)
        self.search_entry = ttk.Entry(toolbar_frame, textvariable=self.search_var, 
                                     font=('Arial', 11), width=30)
        self.search_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 15))

        # Boutons d'action
        self.action_buttons = {}

        self.action_buttons['add'] = ttk.Button(toolbar_frame, text="➕ Ajouter", 
                                               command=self.add_password, style='Success.TButton')
        self.action_buttons['add'].grid(row=0, column=2, padx=2)

        self.action_buttons['generator'] = ttk.Button(toolbar_frame, text="🎲 Générateur", 
                                                     command=self.show_generator, style='Action.TButton')
        self.action_buttons['generator'].grid(row=0, column=3, padx=2)

        self.action_buttons['refresh'] = ttk.Button(toolbar_frame, text="🔄 Actualiser", 
                                                   command=self.refresh_data, style='Action.TButton')
        self.action_buttons['refresh'].grid(row=0, column=4, padx=2)

        self.action_buttons['lock'] = ttk.Button(toolbar_frame, text="🔒 Verrouiller", 
                                                command=self.logout, style='Danger.TButton')
        self.action_buttons['lock'].grid(row=0, column=5, padx=2)

    def setup_password_list(self, parent):
        """Configure la liste des mots de passe"""
        list_frame = ttk.LabelFrame(parent, text="📋 Vos mots de passe", padding="10")
        list_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        # Configuration de l'arbre avec plus de colonnes
        columns = ('Title', 'URL', 'Username', 'Strength', 'Updated')
        self.password_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=20)

        # Configuration des colonnes
        self.password_tree.heading('Title', text='📝 Titre', command=lambda: self.sort_column('Title'))
        self.password_tree.heading('URL', text='🌐 URL', command=lambda: self.sort_column('URL'))
        self.password_tree.heading('Username', text='👤 Utilisateur', command=lambda: self.sort_column('Username'))
        self.password_tree.heading('Strength', text='🛡️ Force', command=lambda: self.sort_column('Strength'))
        self.password_tree.heading('Updated', text='📅 Modifié', command=lambda: self.sort_column('Updated'))

        # Largeurs des colonnes
        self.password_tree.column('Title', width=250, minwidth=150)
        self.password_tree.column('URL', width=300, minwidth=150)
        self.password_tree.column('Username', width=180, minwidth=100)
        self.password_tree.column('Strength', width=100, minwidth=80)
        self.password_tree.column('Updated', width=120, minwidth=100)

        # Scrollbars
        v_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.password_tree.yview)
        h_scrollbar = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL, command=self.password_tree.xview)
        self.password_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        # Placement des scrollbars
        self.password_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))

        # Menu contextuel amélioré
        self.setup_context_menu()

        # Bind des événements
        self.password_tree.bind('<Double-1>', self.view_password)
        self.password_tree.bind('<Button-3>', self.show_context_menu)
        self.password_tree.bind('<Return>', self.view_password)

        # Événements pour l'activité utilisateur
        self.root.bind('<Motion>', self.update_activity)
        self.root.bind('<Key>', self.update_activity)
        self.root.bind('<Button-1>', self.update_activity)

    def setup_context_menu(self):
        """Configure le menu contextuel"""
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="👁️  Voir les détails", command=self.view_password)
        self.context_menu.add_command(label="📋 Copier mot de passe", command=self.copy_password)
        self.context_menu.add_command(label="👤 Copier nom d'utilisateur", command=self.copy_username)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="✏️  Modifier", command=self.edit_password)
        self.context_menu.add_command(label="🔄 Régénérer mot de passe", command=self.regenerate_password)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="🗑️  Supprimer", command=self.delete_password)

    def setup_status_bar(self, parent):
        """Configure la barre de statut"""
        status_frame = ttk.Frame(parent)
        status_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(15, 0))
        status_frame.columnconfigure(0, weight=1)

        self.status_var = tk.StringVar(value="Prêt")
        self.status_label = ttk.Label(status_frame, textvariable=self.status_var, 
                                     relief=tk.SUNKEN, anchor=tk.W, padding=(5, 2))
        self.status_label.grid(row=0, column=0, sticky=(tk.W, tk.E))

        # Indicateur de session
        self.session_indicator = ttk.Label(status_frame, text="🔒", foreground='red')
        self.session_indicator.grid(row=0, column=1, padx=(10, 0))

    def set_ui_enabled(self, enabled):
        """Active/désactive l'interface utilisateur"""
        state = 'normal' if enabled else 'disabled'

        # Boutons d'action
        for button in self.action_buttons.values():
            button.configure(state=state)

        # Champ de recherche
        self.search_entry.configure(state=state)

        # Indicateur de session
        if enabled:
            self.session_indicator.configure(text="🔓", foreground='green')
        else:
            self.session_indicator.configure(text="🔒", foreground='red')
            # Vide la liste
            for item in self.password_tree.get_children():
                self.password_tree.delete(item)
            # Reset des statistiques
            for label in self.stats_labels.values():
                label.configure(text="")

    def update_stats(self):
        """Met à jour les statistiques affichées"""
        if not self.password_service.is_authenticated():
            return

        try:
            stats = self.password_service.get_dashboard_stats()

            self.stats_labels['total'].configure(
                text=f"📊 {stats['total_passwords']} mots de passe"
            )

            if stats['weak_passwords_count'] > 0:
                self.stats_labels['weak'].configure(
                    text=f"⚠️ {stats['weak_passwords_count']} faibles",
                    foreground=self.colors['warning']
                )
            else:
                self.stats_labels['weak'].configure(
                    text="✅ Tous forts",
                    foreground=self.colors['success']
                )

            session_duration = stats['session_duration']
            minutes = session_duration // 60
            self.stats_labels['session'].configure(
                text=f"⏱️ Session: {minutes}min"
            )

        except Exception as e:
            print(f"Erreur lors de la mise à jour des stats: {e}")

    def show_login(self):
        """Affiche la fenêtre de connexion"""
        self.is_locked = True
        self.set_ui_enabled(False)

        try:
            if not self.password_service.has_master_password():
                # Premier lancement - définir le mot de passe maître
                dialog = LoginDialog(
                    self.root, 
                    "Configuration initiale", 
                    "Bienvenue ! Définissez votre mot de passe maître sécurisé:",
                    is_setup=True
                )
            else:
                # Login normal
                dialog = LoginDialog(
                    self.root, 
                    "Authentification", 
                    "Entrez votre mot de passe maître:"
                )

            if dialog.result:
                password = dialog.result

                if not self.password_service.has_master_password():
                    # Configuration initiale
                    success, message = self.password_service.setup_master_password(password)
                else:
                    # Authentification
                    success, message = self.password_service.authenticate_user(password)

                if success:
                    self.is_locked = False
                    self.set_ui_enabled(True)
                    self.load_passwords()
                    self.update_activity()
                    self.status_var.set("✅ Connecté avec succès")
                    self.update_stats()
                    print("✅ Authentification réussie")
                else:
                    messagebox.showerror("Erreur d'authentification", message)
                    self.root.after(100, self.show_login)
            else:
                # Ferme l'application si annulation
                print("🚪 Fermeture de l'application")
                self.root.quit()

        except Exception as e:
            print(f"❌ Erreur lors du login : {e}")
            messagebox.showerror("Erreur", f"Erreur lors de l'authentification : {e}")
            self.root.quit()

    def logout(self):
        """Déconnecte l'utilisateur"""
        self.password_service.logout()
        self.clipboard_manager.cancel_auto_clear()
        self.is_locked = True
        self.set_ui_enabled(False)
        self.status_var.set("🔒 Session verrouillée")
        self.root.after(100, self.show_login)

    def load_passwords(self):
        """Charge les mots de passe dans la liste"""
        # Vide la liste
        for item in self.password_tree.get_children():
            self.password_tree.delete(item)

        try:
            # Charge les mots de passe
            passwords = self.password_service.get_all_passwords()

            for password in passwords:
                # Évalue la force du mot de passe
                strength = self.password_service.evaluate_password_strength(password['password'])
                strength_text = f"{strength['strength']} ({strength['score']}%)"

                # Couleur selon la force
                if strength['score'] >= 80:
                    strength_color = self.colors['success']
                elif strength['score'] >= 60:
                    strength_color = self.colors['warning']
                else:
                    strength_color = self.colors['danger']

                # Formate la date
                updated_date = password['updated_at'][:10] if password['updated_at'] else ""

                # Tronque les valeurs trop longues
                title = password['title'][:50] + "..." if len(password['title']) > 50 else password['title']
                url = password['url'][:60] + "..." if password['url'] and len(password['url']) > 60 else password['url'] or ""
                username = password['username'][:30] + "..." if password['username'] and len(password['username']) > 30 else password['username'] or ""

                item = self.password_tree.insert('', tk.END, values=(
                    title,
                    url,
                    username,
                    strength_text,
                    updated_date
                ), tags=(password['id'], strength['score']))

            count = len(passwords)
            self.status_var.set(f"📊 {count} mot(s) de passe chargé(s)")
            self.update_stats()

        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors du chargement des données : {e}")

    def on_search_change(self, *args):
        """Gère le changement dans la recherche"""
        if self.is_locked:
            return

        query = self.search_var.get().strip()

        # Vide la liste
        for item in self.password_tree.get_children():
            self.password_tree.delete(item)

        try:
            # Charge les mots de passe filtrés
            passwords = self.password_service.search_passwords(query) if query else self.password_service.get_all_passwords()

            for password in passwords:
                strength = self.password_service.evaluate_password_strength(password['password'])
                strength_text = f"{strength['strength']} ({strength['score']}%)"

                updated_date = password['updated_at'][:10] if password['updated_at'] else ""

                title = password['title'][:50] + "..." if len(password['title']) > 50 else password['title']
                url = password['url'][:60] + "..." if password['url'] and len(password['url']) > 60 else password['url'] or ""
                username = password['username'][:30] + "..." if password['username'] and len(password['username']) > 30 else password['username'] or ""

                self.password_tree.insert('', tk.END, values=(
                    title,
                    url,
                    username,
                    strength_text,
                    updated_date
                ), tags=(password['id'], strength['score']))

            count = len(passwords)
            if query:
                self.status_var.set(f"🔍 {count} résultat(s) pour '{query}'")
            else:
                self.status_var.set(f"📊 {count} mot(s) de passe affiché(s)")

        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la recherche : {e}")

    def sort_column(self, column):
        """Trie les données par colonne"""
        # Cette fonctionnalité sera implémentée dans une version future
        pass

    def refresh_data(self):
        """Actualise les données"""
        if not self.is_locked:
            self.load_passwords()
            self.status_var.set("🔄 Données actualisées")

    def add_password(self):
        """Ajoute un nouveau mot de passe"""
        if self.is_locked:
            return

        dialog = PasswordEntryDialog(
            self.root, 
            "➕ Ajouter un nouveau mot de passe", 
            self.password_service
        )

        if dialog.result:
            data = dialog.result
            success, message = self.password_service.add_password_entry(
                data['title'], data['url'], data['username'], 
                data['password'], data['notes']
            )

            if success:
                self.load_passwords()
                messagebox.showinfo("Succès", message)
            else:
                messagebox.showerror("Erreur", message)

    def view_password(self, event=None):
        """Affiche les détails d'un mot de passe"""
        if self.is_locked:
            return

        selection = self.password_tree.selection()
        if not selection:
            return

        password_data = self._get_selected_password()
        if password_data:
            dialog = PasswordEntryDialog(
                self.root, 
                f"👁️ Détails - {password_data['title']}", 
                self.password_service,
                password_data, 
                view_mode=True
            )

    def edit_password(self):
        """Modifie un mot de passe existant"""
        if self.is_locked:
            return

        password_data = self._get_selected_password()
        if not password_data:
            messagebox.showwarning("Sélection", "Veuillez sélectionner un mot de passe à modifier")
            return

        dialog = PasswordEntryDialog(
            self.root, 
            f"✏️ Modifier - {password_data['title']}", 
            self.password_service,
            password_data
        )

        if dialog.result:
            data = dialog.result
            success, message = self.password_service.update_password_entry(
                password_data['id'], data['title'], data['url'], 
                data['username'], data['password'], data['notes']
            )

            if success:
                self.load_passwords()
                messagebox.showinfo("Succès", message)
            else:
                messagebox.showerror("Erreur", message)

    def delete_password(self):
        """Supprime un mot de passe"""
        if self.is_locked:
            return

        password_data = self._get_selected_password()
        if not password_data:
            messagebox.showwarning("Sélection", "Veuillez sélectionner un mot de passe à supprimer")
            return

        # Confirmation avec détails
        if not messagebox.askyesno(
            "Confirmation de suppression", 
            f"Êtes-vous sûr de vouloir supprimer définitivement :\n\n"
            f"Titre : {password_data['title']}\n"
            f"URL : {password_data['url'] or 'Aucune'}\n"
            f"Utilisateur : {password_data['username'] or 'Aucun'}\n\n"
            f"Cette action est irréversible !"
        ):
            return

        success, message = self.password_service.delete_password_entry(password_data['id'])

        if success:
            self.load_passwords()
            messagebox.showinfo("Succès", message)
        else:
            messagebox.showerror("Erreur", message)

    def copy_password(self):
        """Copie le mot de passe dans le presse-papier"""
        if self.is_locked:
            return

        password_data = self._get_selected_password()
        if not password_data:
            messagebox.showwarning("Sélection", "Veuillez sélectionner un mot de passe à copier")
            return

        success, message = self.clipboard_manager.copy_to_clipboard(password_data['password'])
        if success:
            self.status_var.set(f"📋 {message}")
        else:
            messagebox.showerror("Erreur", message)

    def copy_username(self):
        """Copie le nom d'utilisateur dans le presse-papier"""
        if self.is_locked:
            return

        password_data = self._get_selected_password()
        if not password_data:
            messagebox.showwarning("Sélection", "Veuillez sélectionner une entrée")
            return

        if not password_data['username']:
            messagebox.showinfo("Information", "Aucun nom d'utilisateur défini pour cette entrée")
            return

        success, message = self.clipboard_manager.copy_to_clipboard(password_data['username'], auto_clear=False)
        if success:
            self.status_var.set("👤 Nom d'utilisateur copié")
        else:
            messagebox.showerror("Erreur", message)

    def regenerate_password(self):
        """Régénère le mot de passe d'une entrée"""
        if self.is_locked:
            return

        password_data = self._get_selected_password()
        if not password_data:
            messagebox.showwarning("Sélection", "Veuillez sélectionner une entrée")
            return

        if not messagebox.askyesno(
            "Régénérer le mot de passe",
            f"Voulez-vous générer un nouveau mot de passe pour '{password_data['title']}'?\n\n"
            f"L'ancien mot de passe sera remplacé définitivement."
        ):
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
            messagebox.showinfo(
                "Mot de passe régénéré", 
                f"Nouveau mot de passe généré et copié dans le presse-papier !\n\n"
                f"Force : {self.password_service.evaluate_password_strength(new_password)['strength']}"
            )
        else:
            messagebox.showerror("Erreur", message)

    def show_context_menu(self, event):
        """Affiche le menu contextuel"""
        if self.is_locked:
            return

        # Sélectionne l'élément sous le curseur
        item = self.password_tree.identify_row(event.y)
        if item:
            self.password_tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)

    def show_generator(self):
        """Affiche le générateur de mots de passe"""
        if self.is_locked:
            return

        GeneratorDialog(self.root, self.password_service)

    def _get_selected_password(self):
        """Récupère les données du mot de passe sélectionné"""
        selection = self.password_tree.selection()
        if not selection:
            return None

        # Récupère l'ID
        item = self.password_tree.item(selection[0])
        password_id = int(item['tags'][0])

        return self.password_service.get_password_by_id(password_id)

    def update_activity(self, event=None):
        """Met à jour l'heure de dernière activité"""
        if not self.is_locked:
            self.last_activity = time.time()

    def start_session_monitor(self):
        """Démarre la surveillance de session"""
        def monitor():
            while True:
                try:
                    if not self.is_locked and time.time() - self.last_activity > self.session_timeout:
                        self.root.after(0, self._handle_session_timeout)
                        break
                    time.sleep(30)  # Vérifie toutes les 30 secondes
                except:
                    break

        thread = threading.Thread(target=monitor, daemon=True)
        thread.start()

    def _handle_session_timeout(self):
        """Gère le timeout de session"""
        if not self.is_locked:  # Double vérification
            messagebox.showwarning(
                "Session expirée", 
                f"Votre session a expiré après {self.session_timeout // 60} minutes d'inactivité.\n"
                f"L'application va être verrouillée pour votre sécurité."
            )
            self.logout()

    def run(self):
        """Lance l'application"""
        try:
            self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

            # Centre la fenêtre
            self.root.update_idletasks()
            x = (self.root.winfo_screenwidth() // 2) - (1200 // 2)
            y = (self.root.winfo_screenheight() // 2) - (800 // 2)
            self.root.geometry(f"1200x800+{x}+{y}")

            self.root.mainloop()
        except KeyboardInterrupt:
            pass
        except Exception as e:
            messagebox.showerror("Erreur fatale", f"Une erreur inattendue s'est produite :\n{e}")

    def on_closing(self):
        """Gère la fermeture de l'application"""
        if messagebox.askokcancel(
            "Quitter l'application", 
            "Voulez-vous vraiment quitter le gestionnaire de mots de passe ?\n\n"
            "Vos données sont automatiquement sauvegardées."
        ):
            self.password_service.logout()
            self.clipboard_manager.cancel_auto_clear()
            self.root.quit()
