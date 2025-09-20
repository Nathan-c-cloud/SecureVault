"""
Gestionnaire du presse-papier avec sécurité renforcée
"""

import threading
import time
from typing import Optional

# Import conditionnel de pyperclip
try:
    import pyperclip
    PYPERCLIP_AVAILABLE = True
except ImportError:
    PYPERCLIP_AVAILABLE = False


class ClipboardManager:
    """Gestionnaire sécurisé du presse-papier"""

    def __init__(self, auto_clear_delay: int = 30):
        self.auto_clear_delay = auto_clear_delay  # secondes
        self._clear_timer = None
        self._last_copied_content = None
        self._fallback_root = None

    def set_fallback_widget(self, root_widget):
        """Définit le widget racine pour le fallback Tkinter"""
        self._fallback_root = root_widget

    def copy_to_clipboard(self, text: str, auto_clear: bool = True) -> tuple[bool, str]:
        """
        Copie du texte dans le presse-papier

        Args:
            text: Texte à copier
            auto_clear: Effacer automatiquement après délai

        Returns:
            tuple: (succès, message)
        """
        try:
            # Annule le timer précédent s'il existe
            if self._clear_timer:
                self._clear_timer.cancel()

            success = False

            # Tentative avec pyperclip
            if PYPERCLIP_AVAILABLE:
                try:
                    pyperclip.copy(text)
                    success = True
                except Exception:
                    pass

            # Fallback avec Tkinter
            if not success and self._fallback_root:
                try:
                    self._fallback_root.clipboard_clear()
                    self._fallback_root.clipboard_append(text)
                    self._fallback_root.update()
                    success = True
                except Exception:
                    pass

            if success:
                self._last_copied_content = text

                # Programme l'effacement automatique
                if auto_clear and self.auto_clear_delay > 0:
                    self._schedule_auto_clear()

                return True, f"Copié dans le presse-papier (effacement dans {self.auto_clear_delay}s)"
            else:
                return False, "Impossible d'accéder au presse-papier"

        except Exception as e:
            return False, f"Erreur lors de la copie : {e}"

    def get_clipboard_content(self) -> Optional[str]:
        """Récupère le contenu du presse-papier"""
        try:
            if PYPERCLIP_AVAILABLE:
                return pyperclip.paste()
            elif self._fallback_root:
                return self._fallback_root.clipboard_get()
        except Exception:
            pass
        return None

    def clear_clipboard(self) -> tuple[bool, str]:
        """Efface le presse-papier"""
        try:
            success = False

            # Tentative avec pyperclip
            if PYPERCLIP_AVAILABLE:
                try:
                    pyperclip.copy("")
                    success = True
                except Exception:
                    pass

            # Fallback avec Tkinter
            if not success and self._fallback_root:
                try:
                    self._fallback_root.clipboard_clear()
                    self._fallback_root.update()
                    success = True
                except Exception:
                    pass

            if success:
                return True, "Presse-papier effacé"
            else:
                return False, "Impossible d'effacer le presse-papier"

        except Exception as e:
            return False, f"Erreur lors de l'effacement : {e}"

    def _schedule_auto_clear(self):
        """Programme l'effacement automatique"""
        def auto_clear():
            try:
                # Vérifie si le contenu n'a pas été changé par une autre application
                current_content = self.get_clipboard_content()
                if current_content == self._last_copied_content:
                    self.clear_clipboard()
                    self._last_copied_content = None
            except Exception:
                pass

        self._clear_timer = threading.Timer(self.auto_clear_delay, auto_clear)
        self._clear_timer.daemon = True
        self._clear_timer.start()

    def cancel_auto_clear(self):
        """Annule l'effacement automatique programmé"""
        if self._clear_timer:
            self._clear_timer.cancel()
            self._clear_timer = None

    def is_clipboard_content_ours(self) -> bool:
        """Vérifie si le contenu actuel du presse-papier est celui qu'on a copié"""
        try:
            current_content = self.get_clipboard_content()
            return current_content == self._last_copied_content
        except Exception:
            return False

    def get_security_info(self) -> dict:
        """Retourne des informations sur la sécurité du presse-papier"""
        return {
            'pyperclip_available': PYPERCLIP_AVAILABLE,
            'fallback_available': self._fallback_root is not None,
            'auto_clear_delay': self.auto_clear_delay,
            'has_scheduled_clear': self._clear_timer is not None,
            'last_copied_length': len(self._last_copied_content) if self._last_copied_content else 0
        }
