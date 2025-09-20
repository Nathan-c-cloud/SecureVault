import tkinter as tk
from tkinter import ttk, messagebox


class PasswordEntryDialog:
    """Dialogue d'ajout/modification de mot de passe"""

    def __init__(self, parent, title, password_service, password_data=None, view_mode=False):
        self.result = None
        self.password_service = password_service
        self.view_mode = view_mode

        # Création de la fenêtre
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("600x700")
        self.dialog.resizable(True, True)
        self.dialog.transient(parent)

        # Centre la fenêtre
        self.center_window()

        # Grab sécurisé
        self.dialog.update_idletasks()
        try:
            self.dialog.grab_set()
        except tk.TclError:
            self.dialog.after(100, self._try_grab)

    def _try_grab(self):
        """Essaie de faire le grab avec gestion d'erreur"""
        try:
            self.dialog.grab_set()
        except tk.TclError:
            print("Attention: Impossible de rendre la fenêtre modale")

        self.create_widgets(password_data)

        # Focus sur le premier champ
        if not view_mode:
            self.title_entry.focus()

        # Bind des raccourcis
        if not view_mode:
            self.dialog.bind('<Control-s>', lambda e: self.ok_clicked())
        self.dialog.bind('<Escape>', lambda e: self.cancel_clicked())

        # Attend que la fenêtre soit fermée
        self.dialog.wait_window()

    def center_window(self):
        """Centre la fenêtre sur l'écran"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (700 // 2)
        self.dialog.geometry(f"600x700+{x}+{y}")

    def create_widgets(self, password_data):
        """Crée les widgets de la fenêtre"""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Titre avec icône
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill=tk.X, pady=(0, 20))

        icon = "👁️" if self.view_mode else ("✏️" if password_data else "➕")
        title_text = f"{icon} {'Détails' if self.view_mode else ('Modifier' if password_data else 'Nouveau')} mot de passe"

        title_label = ttk.Label(title_frame, text=title_text, 
                               font=('Arial', 16, 'bold'))
        title_label.pack()

        # Formulaire principal
        form_frame = ttk.LabelFrame(main_frame, text="📝 Informations", padding="15")
        form_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        # Configuration de la grille
        form_frame.columnconfigure(1, weight=1)

        # Titre *
        ttk.Label(form_frame, text="Titre *:", font=('Arial', 10, 'bold')).grid(
            row=0, column=0, sticky=tk.W, pady=5, padx=(0, 10))
        self.title_var = tk.StringVar(value=password_data['title'] if password_data else "")
        self.title_entry = ttk.Entry(form_frame, textvariable=self.title_var, 
                                    font=('Arial', 11), 
                                    state='readonly' if self.view_mode else 'normal')
        self.title_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)

        # URL
        ttk.Label(form_frame, text="URL:", font=('Arial', 10)).grid(
            row=1, column=0, sticky=tk.W, pady=5, padx=(0, 10))
        self.url_var = tk.StringVar(value=password_data['url'] if password_data and password_data['url'] else "")
        self.url_entry = ttk.Entry(form_frame, textvariable=self.url_var, 
                                  font=('Arial', 11),
                                  state='readonly' if self.view_mode else 'normal')
        self.url_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)

        # Nom d'utilisateur
        ttk.Label(form_frame, text="Utilisateur:", font=('Arial', 10)).grid(
            row=2, column=0, sticky=tk.W, pady=5, padx=(0, 10))
        self.username_var = tk.StringVar(value=password_data['username'] if password_data and password_data['username'] else "")
        self.username_entry = ttk.Entry(form_frame, textvariable=self.username_var, 
                                       font=('Arial', 11),
                                       state='readonly' if self.view_mode else 'normal')
        self.username_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)

        # Mot de passe avec outils
        self.create_password_section(form_frame, password_data)

        # Notes
        self.create_notes_section(form_frame, password_data)

        # Informations supplémentaires en mode vue
        if password_data and self.view_mode:
            self.create_info_section(main_frame, password_data)

        # Boutons
        self.create_buttons(main_frame)

    def create_password_section(self, parent, password_data):
        """Crée la section mot de passe avec les outils"""
        # Label mot de passe
        ttk.Label(parent, text="Mot de passe *:", font=('Arial', 10, 'bold')).grid(
            row=3, column=0, sticky=(tk.W, tk.N), pady=5, padx=(0, 10))

        # Frame pour mot de passe et boutons
        password_frame = ttk.Frame(parent)
        password_frame.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5)
        password_frame.columnconfigure(0, weight=1)

        # Champ mot de passe
        self.password_var = tk.StringVar(value=password_data['password'] if password_data else "")
        self.password_entry = ttk.Entry(password_frame, textvariable=self.password_var, 
                                       show="•", font=('Courier', 11),
                                       state='readonly' if self.view_mode else 'normal')
        self.password_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))

        # Boutons d'outils
        tools_frame = ttk.Frame(password_frame)
        tools_frame.grid(row=0, column=1)

        if not self.view_mode:
            generate_btn = ttk.Button(tools_frame, text="🎲", width=3,
                                     command=self.generate_password,
                                     tooltip="Générer un mot de passe")
            generate_btn.pack(side=tk.LEFT, padx=1)

        visibility_btn = ttk.Button(tools_frame, text="👁️", width=3,
                                   command=self.toggle_password_visibility)
        visibility_btn.pack(side=tk.LEFT, padx=1)

        copy_btn = ttk.Button(tools_frame, text="📋", width=3,
                             command=self.copy_password)
        copy_btn.pack(side=tk.LEFT, padx=1)

        self.password_visible = False

        # Évaluation de la force du mot de passe
        if password_data or not self.view_mode:
            self.create_strength_indicator(password_frame, password_data)

    def create_strength_indicator(self, parent, password_data):
        """Crée l'indicateur de force du mot de passe"""
        strength_frame = ttk.Frame(parent)
        strength_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(5, 0))

        if password_data:
            strength = self.password_service.evaluate_password_strength(password_data['password'])

            ttk.Label(strength_frame, text="Force:", font=('Arial', 9)).pack(side=tk.LEFT)

            # Couleur selon la force
            if strength['score'] >= 80:
                color = "#27ae60"  # Vert
            elif strength['score'] >= 60:
                color = "#f39c12"  # Orange
            else:
                color = "#e74c3c"  # Rouge

            strength_label = tk.Label(strength_frame, 
                                     text=f"{strength['strength']} ({strength['score']}%)",
                                     fg=color, font=('Arial', 9, 'bold'))
            strength_label.pack(side=tk.LEFT, padx=(5, 0))

            # Barre de progression
            progress_var = tk.IntVar(value=strength['score'])
            progress = ttk.Progressbar(strength_frame, variable=progress_var, 
                                     maximum=100, length=100)
            progress.pack(side=tk.RIGHT)

    def create_notes_section(self, parent, password_data):
        """Crée la section notes"""
        ttk.Label(parent, text="Notes:", font=('Arial', 10)).grid(
            row=4, column=0, sticky=(tk.W, tk.N), pady=5, padx=(0, 10))

        notes_frame = ttk.Frame(parent)
        notes_frame.grid(row=4, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        notes_frame.columnconfigure(0, weight=1)
        notes_frame.rowconfigure(0, weight=1)

        # Zone de texte avec scrollbar
        self.notes_text = tk.Text(notes_frame, height=6, font=('Arial', 10),
                                 state='disabled' if self.view_mode else 'normal',
                                 wrap=tk.WORD)
        notes_scrollbar = ttk.Scrollbar(notes_frame, orient=tk.VERTICAL, 
                                       command=self.notes_text.yview)
        self.notes_text.configure(yscrollcommand=notes_scrollbar.set)

        self.notes_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        notes_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # Contenu des notes
        if password_data and password_data['notes']:
            self.notes_text.insert(1.0, password_data['notes'])
            if self.view_mode:
                self.notes_text.configure(state='disabled')

        # Configuration du redimensionnement
        parent.rowconfigure(4, weight=1)

    def create_info_section(self, parent, password_data):
        """Crée la section d'informations (mode vue)"""
        info_frame = ttk.LabelFrame(parent, text="ℹ️  Informations", padding="10")
        info_frame.pack(fill=tk.X, pady=(10, 0))

        # Dates formatées
        created_date = password_data['created_at'][:19] if password_data['created_at'] else "Inconnue"
        updated_date = password_data['updated_at'][:19] if password_data['updated_at'] else "Inconnue"

        ttk.Label(info_frame, text=f"📅 Créé le: {created_date}").pack(anchor=tk.W)
        ttk.Label(info_frame, text=f"🔄 Modifié le: {updated_date}").pack(anchor=tk.W, pady=(2, 0))

        # ID pour debug (optionnel)
        if password_data.get('id'):
            ttk.Label(info_frame, text=f"🔗 ID: {password_data['id']}", 
                     foreground='gray', font=('Arial', 8)).pack(anchor=tk.W, pady=(2, 0))

    def create_buttons(self, parent):
        """Crée les boutons d'action"""
        button_frame = ttk.Frame(parent)
        button_frame.pack(fill=tk.X, pady=(15, 0))

        if self.view_mode:
            ttk.Button(button_frame, text="Fermer", 
                      command=self.cancel_clicked).pack(side=tk.RIGHT)
        else:
            # Boutons pour édition
            cancel_btn = ttk.Button(button_frame, text="Annuler", 
                                   command=self.cancel_clicked)
            cancel_btn.pack(side=tk.RIGHT, padx=(5, 0))

            ok_btn = ttk.Button(button_frame, text="💾 Enregistrer", 
                               command=self.ok_clicked)
            ok_btn.pack(side=tk.RIGHT)

            # Raccourci clavier
            shortcut_label = ttk.Label(button_frame, text="Ctrl+S pour enregistrer", 
                                      font=('Arial', 8), foreground='gray')
            shortcut_label.pack(side=tk.LEFT)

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

        self.password_var.set(new_password)

        # Met à jour l'indicateur de force
        strength = self.password_service.evaluate_password_strength(new_password)
        messagebox.showinfo("Mot de passe généré", 
                          f"Nouveau mot de passe généré !\n"
                          f"Force: {strength['strength']} ({strength['score']}%)")

    def toggle_password_visibility(self):
        """Bascule la visibilité du mot de passe"""
        if self.password_visible:
            self.password_entry.configure(show="•")
            self.password_visible = False
        else:
            self.password_entry.configure(show="")
            self.password_visible = True

    def copy_password(self):
        """Copie le mot de passe dans le presse-papier"""
        password = self.password_var.get()
        if password:
            try:
                self.dialog.clipboard_clear()
                self.dialog.clipboard_append(password)
                self.dialog.update()
                messagebox.showinfo("Copié", "Mot de passe copié dans le presse-papier")
            except Exception as e:
                messagebox.showerror("Erreur", f"Impossible de copier : {e}")

    def ok_clicked(self):
        """Gère le clic sur OK/Enregistrer"""
        if self.view_mode:
            self.cancel_clicked()
            return

        # Validation des champs obligatoires
        title = self.title_var.get().strip()
        password = self.password_var.get().strip()

        if not title:
            messagebox.showerror("Champ obligatoire", "Le titre est obligatoire")
            self.title_entry.focus()
            return

        if not password:
            messagebox.showerror("Champ obligatoire", "Le mot de passe est obligatoire")
            self.password_entry.focus()
            return

        # Récupération des autres champs
        url = self.url_var.get().strip()
        username = self.username_var.get().strip()
        notes = self.notes_text.get(1.0, tk.END).strip()

        # Validation optionnelle de l'URL
        if url and not (url.startswith('http://') or url.startswith('https://')):
            if messagebox.askyesno("Format URL", 
                                 "L'URL ne commence pas par http:// ou https://.\n"
                                 "Voulez-vous ajouter https:// automatiquement ?"):
                url = f"https://{url}"
                self.url_var.set(url)

        # Prépare le résultat
        self.result = {
            'title': title,
            'url': url,
            'username': username,
            'password': password,
            'notes': notes
        }

        self.dialog.destroy()

    def cancel_clicked(self):
        """Gère le clic sur Annuler/Fermer"""
        self.result = None
        self.dialog.destroy()
