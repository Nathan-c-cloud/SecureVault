import tkinter as tk
from tkinter import ttk, messagebox


class LoginDialog:
    """Dialogue de connexion/configuration du mot de passe maître"""

    def __init__(self, parent, title, message, is_setup=False):
        self.result = None
        self.is_setup = is_setup
        self.message = message

        # Création de la fenêtre
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("450x350")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)

        # Centre la fenêtre
        self.center_window()

        # Crée les widgets immédiatement
        self.create_widgets(message)

        # Essaie de définir le grab après que la fenêtre soit visible
        self.dialog.update_idletasks()
        try:
            self.dialog.grab_set()
        except tk.TclError:
            # Si grab_set échoue, essaie après un délai
            self.dialog.after(100, self._try_grab)

        # Focus sur le champ de mot de passe
        self.password_entry.focus()

        # Bind Enter key
        self.dialog.bind('<Return>', lambda e: self.ok_clicked())
        self.dialog.bind('<Escape>', lambda e: self.cancel_clicked())

        # Attend que la fenêtre soit fermée
        self.dialog.wait_window()

    def _try_grab(self):
        """Essaie de faire le grab avec gestion d'erreur"""
        try:
            self.dialog.grab_set()
        except tk.TclError:
            # Si ça échoue encore, on continue sans grab (non modal)
            print("Attention: Impossible de rendre la fenêtre modale")

    def center_window(self):
        """Centre la fenêtre sur l'écran"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (450 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (350 // 2)
        self.dialog.geometry(f"450x350+{x}+{y}")

    def create_widgets(self, message):
        """Crée les widgets de la fenêtre"""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Icône et titre
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill=tk.X, pady=(0, 20))

        icon_label = ttk.Label(title_frame, text="🔐", font=('Arial', 36))
        icon_label.pack()

        message_label = ttk.Label(title_frame, text=message, font=('Arial', 12), 
                                 wraplength=400, justify=tk.CENTER)
        message_label.pack(pady=(10, 0))

        # Champ mot de passe
        password_frame = ttk.LabelFrame(main_frame, text="Authentification", padding="15")
        password_frame.pack(fill=tk.X, pady=(0, 20))

        ttk.Label(password_frame, text="Mot de passe:").pack(anchor=tk.W)

        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(password_frame, textvariable=self.password_var, 
                                       show="•", font=('Arial', 12))
        self.password_entry.pack(fill=tk.X, pady=(5, 10))

        if self.is_setup:
            # Champ de confirmation pour la configuration
            ttk.Label(password_frame, text="Confirmez le mot de passe:").pack(anchor=tk.W, pady=(10, 0))

            self.confirm_var = tk.StringVar()
            self.confirm_entry = ttk.Entry(password_frame, textvariable=self.confirm_var, 
                                          show="•", font=('Arial', 12))
            self.confirm_entry.pack(fill=tk.X, pady=(5, 0))

            # Conseils de sécurité
            tips_frame = ttk.LabelFrame(main_frame, text="💡 Conseils de sécurité", padding="15")
            tips_frame.pack(fill=tk.X, pady=(0, 20))

            tips_text = ("• Utilisez au moins 8 caractères\n"
                        "• Mélangez majuscules, minuscules, chiffres\n"
                        "• Incluez des caractères spéciaux (!@#$%...)\n"
                        "• Évitez les mots du dictionnaire\n"
                        "• Ce mot de passe ne peut PAS être récupéré !")

            tips_label = ttk.Label(tips_frame, text=tips_text, justify=tk.LEFT, 
                                  foreground="#d35400")
            tips_label.pack(anchor=tk.W)

        # Boutons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))

        # Style des boutons
        style = ttk.Style()
        style.configure('Success.TButton', foreground='white')
        style.configure('Cancel.TButton', foreground='gray')

        cancel_btn = ttk.Button(button_frame, text="Annuler", command=self.cancel_clicked,
                               style='Cancel.TButton')
        cancel_btn.pack(side=tk.RIGHT, padx=(5, 0))

        ok_btn = ttk.Button(button_frame, text="OK", command=self.ok_clicked,
                           style='Success.TButton')
        ok_btn.pack(side=tk.RIGHT)

        # Rend le bouton OK par défaut
        self.dialog.bind('<Return>', lambda e: self.ok_clicked())

    def ok_clicked(self):
        """Gère le clic sur OK"""
        password = self.password_var.get()

        if not password:
            messagebox.showerror("Erreur", "Veuillez entrer un mot de passe")
            self.password_entry.focus()
            return

        if self.is_setup:
            confirm = self.confirm_var.get()
            if password != confirm:
                messagebox.showerror("Erreur", "Les mots de passe ne correspondent pas")
                self.confirm_entry.focus()
                return

            if len(password) < 8:
                messagebox.showerror("Erreur", 
                                   "Le mot de passe doit contenir au moins 8 caractères")
                self.password_entry.focus()
                return

            # Validation basique de la force
            if password.lower() in ['password', '12345678', 'motdepasse', 'admin']:
                if not messagebox.askyesno("Mot de passe faible", 
                                         "Ce mot de passe est très faible. Voulez-vous continuer ?"):
                    self.password_entry.focus()
                    return

        self.result = password
        self.dialog.destroy()

    def cancel_clicked(self):
        """Gère le clic sur Annuler"""
        self.result = None
        self.dialog.destroy()
