import ctypes
import os
import sys
import tkinter as tk

try:
    from tkinterdnd2 import TkinterDnD
    TEM_TKDND = True
except ImportError:
    TkinterDnD = None
    TEM_TKDND = False

from config import garantir_streams_padrao
from ui import BaixadorApp


def main():
    garantir_streams_padrao()
    if len(sys.argv) >= 2 and sys.argv[1] == "--login-embutido":
        from auth_browser import SITES_LOGIN, executar_janela_login
        url_alvo = sys.argv[2] if len(sys.argv) >= 3 else SITES_LOGIN["youtube"][1]
        raise SystemExit(executar_janela_login(url_alvo, finalizar_processo=True))
    if os.name == "nt":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "Baixador.App"
            )
        except (AttributeError, OSError):
            pass
        try:
            # PER_MONITOR_AWARE_V2 (-4) para nitidez em monitores com DPI diferente (Windows 10/11)
            ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
        except (AttributeError, OSError):
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(2)
            except (AttributeError, OSError):
                try:
                    ctypes.windll.shcore.SetProcessDpiAwareness(1)
                except (AttributeError, OSError):
                    try:
                        ctypes.windll.user32.SetProcessDPIAware()
                    except (AttributeError, OSError):
                        pass
    janela = TkinterDnD.Tk() if TEM_TKDND else tk.Tk()
    BaixadorApp(janela)
    janela.mainloop()


if __name__ == "__main__":
    main()
