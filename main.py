#!/usr/bin/env python3
"""
SecureVault - Gestionnaire de Mots de Passe Sécurisé
"""

import os
import sys

def main():
    print("🔐 Gestionnaire de Mots de Passe SecureVault v1.0.0")

    # Configuration pour l'affichage graphique
    # Suppression du mode offscreen qui empêche l'affichage de l'interface
    os.environ['QT_LOGGING_RULES'] = '*.debug=false'

    try:
        from PySide6.QtWidgets import QApplication
        print("✅ Dépendances vérifiées")
    except ImportError as e:
        print(f"❌ Erreur: {e}")
        print("Installez: pip install PySide6 cryptography")
        return 1

    # Ajoute src au path
    sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

    try:
        from src.frontend.main_window import MainWindow

        # Crée l'app Qt
        app = QApplication(sys.argv)
        app.setApplicationName("SecureVault")

        # Crée la fenêtre
        db_path = os.path.join(os.getcwd(), "passwords.db")
        window = MainWindow(db_path=db_path)

        # Lance l'app
        return window.run()

    except Exception as e:
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
