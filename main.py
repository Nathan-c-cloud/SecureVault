#!/usr/bin/env python3
"""
Gestionnaire de Mots de Passe Sécurisé
Application desktop pour la gestion sécurisée des mots de passe
"""

import sys
import os
import tkinter as tk
from tkinter import messagebox

# Ajout du répertoire src au path Python
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def check_dependencies():
    """Vérifie que toutes les dépendances sont installées"""
    missing_deps = []

    try:
        from cryptography.hazmat.primitives import hashes
    except ImportError:
        missing_deps.append("cryptography")

    try:
        from Crypto.Cipher import AES
    except ImportError:
        missing_deps.append("pycryptodome")

    try:
        import tkinter as tk
    except ImportError:
        missing_deps.append("tkinter")

    if missing_deps:
        error_msg = f"Dépendances manquantes : {', '.join(missing_deps)}\n\n"
        error_msg += "Installez les dépendances avec :\n"
        error_msg += "pip install -r requirements.txt"

        # Essaie d'afficher l'erreur graphiquement, sinon en console
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Dépendances manquantes", error_msg)
            root.destroy()
        except:
            print(f"ERREUR: {error_msg}")

        return False
    return True

def main():
    """Point d'entrée principal"""
    print("🔐 Gestionnaire de Mots de Passe v1.0.0")
    print("Initialisation...")

    # Vérifie les dépendances
    if not check_dependencies():
        sys.exit(1)

    try:
        # Importe et lance l'interface graphique
        from src.frontend.main_window import MainWindow

        print("✅ Dépendances vérifiées")
        print("🚀 Lancement de l'interface graphique...")

        # Affiche le répertoire de travail actuel
        print(f"📁 Répertoire de travail : {os.getcwd()}")

        # Crée et lance l'application
        app = MainWindow()
        app.run()

    except ImportError as e:
        error_msg = f"Erreur d'import : {e}\n\n"
        error_msg += "Vérifiez que tous les fichiers sont présents et que la structure du projet est correcte."

        try:
            messagebox.showerror("Erreur d'import", error_msg)
        except:
            print(f"ERREUR: {error_msg}")

        sys.exit(1)

    except Exception as e:
        error_msg = f"Une erreur inattendue s'est produite :\n{str(e)}\n\n"

        # Informations de debug supplémentaires
        import traceback
        print(f"ERREUR FATALE: {error_msg}")
        print("STACK TRACE:")
        traceback.print_exc()

        try:
            messagebox.showerror("Erreur fatale", error_msg + "Consultez la console pour plus de détails.")
        except:
            print(f"Impossible d'afficher la boîte de dialogue d'erreur")

        sys.exit(1)

def show_version():
    """Affiche les informations de version"""
    try:
        from src import __version__, __author__, __description__
        print(f"Version: {__version__}")
        print(f"Auteur: {__author__}")
        print(f"Description: {__description__}")
    except ImportError:
        print("Informations de version non disponibles")

if __name__ == "__main__":
    # Gestion des arguments de ligne de commande
    if len(sys.argv) > 1:
        if sys.argv[1] in ['--version', '-v']:
            show_version()
            sys.exit(0)
        elif sys.argv[1] in ['--help', '-h']:
            print("Usage: python main.py [options]")
            print("Options:")
            print("  --version, -v    Affiche la version")
            print("  --help, -h       Affiche cette aide")
            sys.exit(0)

    main()
