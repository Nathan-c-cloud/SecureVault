import tkinter as tk
from tkinter import ttk, messagebox


class GeneratorDialog:
    """Dialogue du générateur de mots de passe"""

    def __init__(self, parent, password_service):
        self.password_service = password_service

        # Création de la fenêtre
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("🎲 Générateur de Mots de Passe")
        self.dialog.geometry("500x600")
        self.dialog.resizable(False, False)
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

        self.create_widgets()

        # Génère un mot de passe initial
        self.generate_password()

        # Bind des raccourcis
        self.dialog.bind('<F5>', lambda e: self.generate_password())
        self.dialog.bind('<Control-c>', lambda e: self.copy_password())
        self.dialog.bind('<Escape>', lambda e: self.dialog.destroy())

        # Attend que la fenêtre soit fermée
        self.dialog.wait_window()

    def center_window(self):
        """Centre la fenêtre sur l'écran"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (600 // 2)
        self.dialog.geometry(f"500x600+{x}+{y}")

    def create_widgets(self):
        """Crée les widgets de la fenêtre"""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Titre
        title_label = ttk.Label(main_frame, text="🎲 Générateur de Mots de Passe", 
                               font=('Arial', 16, 'bold'))
        title_label.pack(pady=(0, 20))

        # Options de génération
        self.create_options_section(main_frame)

        # Résultat
        self.create_result_section(main_frame)

        # Évaluation
        self.create_strength_section(main_frame)

        # Mots de passe mémorables
        self.create_memorable_section(main_frame)

        # Boutons
        self.create_buttons(main_frame)

    def create_options_section(self, parent):
        """Crée la section des options"""
        options_frame = ttk.LabelFrame(parent, text="⚙️ Options de génération", padding="15")
        options_frame.pack(fill=tk.X, pady=(0, 15))

        # Longueur avec slider
        length_frame = ttk.Frame(options_frame)
        length_frame.pack(fill=tk.X, pady=5)

        ttk.Label(length_frame, text="Longueur:").pack(side=tk.LEFT)

        self.length_var = tk.IntVar(value=16)
        self.length_scale = ttk.Scale(length_frame, from_=4, to=64, 
                                     variable=self.length_var, 
                                     orient=tk.HORIZONTAL, 
                                     command=self.on_option_change)
        self.length_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 10))

        self.length_label = ttk.Label(length_frame, text="16", width=3)
        self.length_label.pack(side=tk.RIGHT)

        # Cases à cocher pour types de caractères
        self.use_uppercase = tk.BooleanVar(value=True)
        self.use_lowercase = tk.BooleanVar(value=True)
        self.use_digits = tk.BooleanVar(value=True)
        self.use_special = tk.BooleanVar(value=True)
        self.exclude_ambiguous = tk.BooleanVar(value=False)

        ttk.Checkbutton(options_frame, text="🔤 Majuscules (A-Z)", 
                       variable=self.use_uppercase, 
                       command=self.on_option_change).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(options_frame, text="🔡 Minuscules (a-z)", 
                       variable=self.use_lowercase, 
                       command=self.on_option_change).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(options_frame, text="🔢 Chiffres (0-9)", 
                       variable=self.use_digits, 
                       command=self.on_option_change).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(options_frame, text="🔣 Caractères spéciaux (!@#$...)", 
                       variable=self.use_special, 
                       command=self.on_option_change).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(options_frame, text="⚠️ Exclure caractères ambigus (0,O,l,1...)", 
                       variable=self.exclude_ambiguous, 
                       command=self.on_option_change).pack(anchor=tk.W, pady=2)

    def create_result_section(self, parent):
        """Crée la section du résultat"""
        result_frame = ttk.LabelFrame(parent, text="🔐 Mot de passe généré", padding="15")
        result_frame.pack(fill=tk.X, pady=(0, 15))

        # Champ de résultat
        self.password_var = tk.StringVar()
        self.password_entry = tk.Entry(result_frame, textvariable=self.password_var, 
                                      font=('Courier', 12), state='readonly',
                                      justify=tk.CENTER)
        self.password_entry.pack(fill=tk.X, pady=(0, 10))

        # Boutons d'action
        action_frame = ttk.Frame(result_frame)
        action_frame.pack(fill=tk.X)

        ttk.Button(action_frame, text="🔄 Régénérer (F5)", 
                  command=self.generate_password).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(action_frame, text="📋 Copier (Ctrl+C)", 
                  command=self.copy_password).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="👁️ Afficher", 
                  command=self.toggle_visibility).pack(side=tk.LEFT, padx=5)

        self.password_visible = False

    def create_strength_section(self, parent):
        """Crée la section d'évaluation de la force"""
        self.strength_frame = ttk.LabelFrame(parent, text="📊 Évaluation de la force", padding="15")
        self.strength_frame.pack(fill=tk.X, pady=(0, 15))

        # Label de force
        self.strength_label = ttk.Label(self.strength_frame, text="", 
                                       font=('Arial', 12, 'bold'))
        self.strength_label.pack(pady=(0, 5))

        # Barre de progression
        self.strength_bar = ttk.Progressbar(self.strength_frame, length=400, 
                                           maximum=100)
        self.strength_bar.pack(pady=(0, 10))

        # Recommandations
        self.recommendations_label = ttk.Label(self.strength_frame, text="", 
                                             wraplength=450, justify=tk.LEFT,
                                             font=('Arial', 9))
        self.recommendations_label.pack(anchor=tk.W)

    def create_memorable_section(self, parent):
        """Crée la section des mots de passe mémorables"""
        memorable_frame = ttk.LabelFrame(parent, text="🧠 Mot de passe mémorable", padding="15")
        memorable_frame.pack(fill=tk.X, pady=(0, 15))

        # Champ mémorable
        self.memorable_var = tk.StringVar()
        memorable_entry = tk.Entry(memorable_frame, textvariable=self.memorable_var, 
                                  font=('Arial', 11), state='readonly',
                                  justify=tk.CENTER)
        memorable_entry.pack(fill=tk.X, pady=(0, 10))

        # Boutons mémorables
        memorable_buttons = ttk.Frame(memorable_frame)
        memorable_buttons.pack()

        ttk.Button(memorable_buttons, text="🔄 Générer mémorable", 
                  command=self.generate_memorable).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(memorable_buttons, text="📋 Copier", 
                  command=self.copy_memorable).pack(side=tk.LEFT)

    def create_buttons(self, parent):
        """Crée les boutons de fermeture"""
        button_frame = ttk.Frame(parent)
        button_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(button_frame, text="Fermer", 
                  command=self.dialog.destroy).pack(side=tk.RIGHT)

        # Raccourcis
        shortcuts_label = ttk.Label(button_frame, 
                                   text="F5: Régénérer | Ctrl+C: Copier | Esc: Fermer", 
                                   font=('Arial', 8), foreground='gray')
        shortcuts_label.pack(side=tk.LEFT)

    def on_option_change(self, *args):
        """Gère le changement d'options"""
        # Met à jour le label de longueur
        length = int(self.length_var.get())
        self.length_label.config(text=str(length))

        # Régénère le mot de passe
        self.generate_password()

    def generate_password(self):
        """Génère un nouveau mot de passe"""
        try:
            # Vérifie qu'au moins un type de caractère est sélectionné
            if not any([
                self.use_uppercase.get(),
                self.use_lowercase.get(), 
                self.use_digits.get(),
                self.use_special.get()
            ]):
                messagebox.showwarning("Options invalides", 
                                     "Veuillez sélectionner au moins un type de caractère")
                self.use_lowercase.set(True)
                self.use_uppercase.set(True)

            # Génère le mot de passe
            password = self.password_service.generate_password(
                length=int(self.length_var.get()),
                use_uppercase=self.use_uppercase.get(),
                use_lowercase=self.use_lowercase.get(),
                use_digits=self.use_digits.get(),
                use_special=self.use_special.get(),
                exclude_ambiguous=self.exclude_ambiguous.get()
            )

            self.password_var.set(password)

            # Cache le mot de passe par défaut
            if not self.password_visible:
                display_password = "•" * len(password)
                self.password_entry.config(show="•")

            # Met à jour l'évaluation
            self.update_strength(password)

        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la génération : {e}")

    def generate_memorable(self):
        """Génère un mot de passe mémorable"""
        try:
            password = self.password_service.generate_memorable_password()
            self.memorable_var.set(password)
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur lors de la génération : {e}")

    def update_strength(self, password):
        """Met à jour l'affichage de la force du mot de passe"""
        try:
            strength = self.password_service.evaluate_password_strength(password)

            # Couleur selon le score
            if strength['score'] >= 90:
                color = "#27ae60"  # Vert foncé
                emoji = "🛡️"
            elif strength['score'] >= 80:
                color = "#2ecc71"  # Vert
                emoji = "🔒"
            elif strength['score'] >= 60:
                color = "#f39c12"  # Orange
                emoji = "⚠️"
            elif strength['score'] >= 40:
                color = "#e67e22"  # Orange foncé
                emoji = "😐"
            else:
                color = "#e74c3c"  # Rouge
                emoji = "⚡"

            # Met à jour le label
            self.strength_label.config(
                text=f"{emoji} {strength['strength']} ({strength['score']}/100)",
                foreground=color
            )

            # Met à jour la barre
            self.strength_bar.config(value=strength['score'])

            # Recommandations
            if strength['issues']:
                recommendations_text = "💡 Recommandations:\n• " + "\n• ".join(strength['issues'])
                self.recommendations_label.config(text=recommendations_text, foreground="#d35400")
            else:
                self.recommendations_label.config(text="✅ Excellent mot de passe !", foreground="#27ae60")

        except Exception as e:
            print(f"Erreur lors de l'évaluation : {e}")

    def toggle_visibility(self):
        """Bascule la visibilité du mot de passe"""
        if self.password_visible:
            self.password_entry.config(show="•")
            self.password_visible = False
        else:
            self.password_entry.config(show="")
            self.password_visible = True

    def copy_password(self):
        """Copie le mot de passe principal"""
        password = self.password_var.get()
        if password:
            try:
                self.dialog.clipboard_clear()
                self.dialog.clipboard_append(password)
                self.dialog.update()
                messagebox.showinfo("Copié", 
                                  f"Mot de passe copié dans le presse-papier !\n"
                                  f"Longueur: {len(password)} caractères")
            except Exception as e:
                messagebox.showerror("Erreur", f"Impossible de copier : {e}")

    def copy_memorable(self):
        """Copie le mot de passe mémorable"""
        password = self.memorable_var.get()
        if password:
            try:
                self.dialog.clipboard_clear()
                self.dialog.clipboard_append(password)
                self.dialog.update()
                messagebox.showinfo("Copié", "Mot de passe mémorable copié dans le presse-papier !")
            except Exception as e:
                messagebox.showerror("Erreur", f"Impossible de copier : {e}")
