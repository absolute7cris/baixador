"""Sistema leve de internacionalização (pt-BR, en, es, fr, de) para o Baixador."""

import threading

IDIOMAS = (
    ("pt-BR", "Português"),
    ("en", "English"),
    ("es", "Español"),
    ("fr", "Français"),
    ("de", "Deutsch"),
)

_CODIGOS_VALIDOS = {cod for cod, _ in IDIOMAS}
_LOCK = threading.Lock()
_IDIOMA_ATUAL = "pt-BR"

TRADUCOES = {
    "pt-BR": {
        "app_titulo": "Baixador",
        "pasta_label": "Pasta: {pasta}",
        "btn_login": "Login",
        "btn_logado": "✓ Logado",
        "btn_login_abrindo": "Login...",
        "btn_atualizar": "Atualizar yt-dlp",
        "btn_atualizando": "Atualizando...",
        "btn_historico": "Histórico",
        "btn_alterar_pasta": "Alterar pasta",
        "btn_abrir_pasta": "Abrir pasta",
        "lbl_url_titulo": "URL do vídeo, playlist ou foto",
        "lbl_plataforma_aguardando": "Plataforma: aguardando URL",
        "btn_colar": "Colar",
        "btn_limpar": "Limpar",
        "lbl_referer": "Referer (opcional):",
        "lbl_referer_dica": "Ex.: página onde o Vimeo está incorporado (resolve 403)",
        "lbl_modo": "Modo:",
        "modo_1": "Vídeo sem áudio",
        "modo_2": "Somente áudio",
        "modo_3": "Vídeo + áudio (MP4/MKV)",
        "modo_4": "Cortar trecho do vídeo",
        "modo_5": "Foto PNG (After Effects)",
        "lbl_video": "Vídeo:",
        "lbl_audio": "Áudio:",
        "btn_adicionar_fila": "Adicionar à fila",
        "chk_clipboard": "Monitorar Ctrl+C",
        "chk_cookies": "Cookies",
        "chk_todos_formatos": "Todos os formatos",
        "chk_prores": "Converter ProRes 422 HQ (AE)",
        "chk_log": "Mostrar log",
        "lbl_origem_cookies": "Origem dos cookies:",
        "lbl_fallback_cookies": "Fallback automático se falhar",
        "lbl_dica_tabela": "Duplo clique seleciona · Verde: áudio",
        "lbl_formato_audio": "Formato do áudio:",
        "chk_legendas": "Legendas (.srt)",
        "chk_capa": "Capa embutida",
        "lbl_atalhos": "Atalhos: F5 recarrega · Ctrl+Enter adiciona · Del remove",
        "col_codigo": "Código",
        "col_ext": "Ext",
        "col_resolucao": "Resolução",
        "col_fps": "FPS",
        "col_tamanho": "Tamanho",
        "col_video": "Vídeo",
        "col_audio": "Áudio",
        "col_idioma": "Idioma / faixa",
        "lbl_fila_titulo": "Fila de downloads ({n} {itens})",
        "lbl_item_sing": "item",
        "lbl_item_plur": "itens",
        "btn_importar_txt": "Importar .txt",
        "btn_colar_lista": "Colar lista",
        "btn_configurar_fila": "Configurar fila",
        "btn_tentar_novamente": "Tentar de novo",
        "col_num": "#",
        "col_status": "Status",
        "col_modo": "Modo",
        "col_trecho": "Trecho",
        "col_prog": "Progresso",
        "col_link": "Link",
        "btn_iniciar": "Iniciar fila",
        "btn_retomar": "Retomar fila",
        "btn_pausar": "Pausar",
        "btn_cancelar": "Cancelar",
        "lbl_simultaneos": "Simultâneos:",
        "status_pronto": "Pronto para baixar",
        "status_pasta_alterada": "Pasta de destino: {pasta}",
        "menu_yt_logado": "YouTube: ✓ Logado (abrir)",
        "menu_yt_entrar": "Entrar no YouTube",
        "menu_vm_logado": "Vimeo: ✓ Logado (abrir)",
        "menu_vm_entrar": "Entrar no Vimeo",
        "menu_outro_site": "Outro site...",
        "menu_sair_login": "Sair / limpar login salvo",
        "menu_sem_login": "Nenhum login salvo",
        "boas_vindas_titulo": "Bem-vindo ao Baixador",
        "boas_vindas_msg": (
            "Onde você deseja salvar seus vídeos e áudios baixados?\n\n"
            "Pasta padrão atual:\n{pasta}\n\n"
            "Clique em 'Sim' para escolher outra pasta agora, ou 'Não' para usar a pasta padrão "
            "(você pode mudar quando quiser em 'Alterar pasta')."
        ),
    },
    "en": {
        "app_titulo": "Baixador",
        "pasta_label": "Folder: {pasta}",
        "btn_login": "Sign in",
        "btn_logado": "✓ Signed in",
        "btn_login_abrindo": "Sign in...",
        "btn_atualizar": "Update yt-dlp",
        "btn_atualizando": "Updating...",
        "btn_historico": "History",
        "btn_alterar_pasta": "Change folder",
        "btn_abrir_pasta": "Open folder",
        "lbl_url_titulo": "Video, playlist or photo URL",
        "lbl_plataforma_aguardando": "Platform: waiting for URL",
        "btn_colar": "Paste",
        "btn_limpar": "Clear",
        "lbl_referer": "Referer (optional):",
        "lbl_referer_dica": "E.g.: page where the Vimeo video is embedded (fixes 403)",
        "lbl_modo": "Mode:",
        "modo_1": "Video only (no audio)",
        "modo_2": "Audio only",
        "modo_3": "Video + audio (MP4/MKV)",
        "modo_4": "Trim video section",
        "modo_5": "PNG photo (After Effects)",
        "lbl_video": "Video:",
        "lbl_audio": "Audio:",
        "btn_adicionar_fila": "Add to queue",
        "chk_clipboard": "Watch Ctrl+C",
        "chk_cookies": "Cookies",
        "chk_todos_formatos": "All formats",
        "chk_prores": "Convert ProRes 422 HQ (AE)",
        "chk_log": "Show log",
        "lbl_origem_cookies": "Cookie source:",
        "lbl_fallback_cookies": "Automatic fallback on failure",
        "lbl_dica_tabela": "Double-click selects · Green: audio",
        "lbl_formato_audio": "Audio format:",
        "chk_legendas": "Subtitles (.srt)",
        "chk_capa": "Embed thumbnail",
        "lbl_atalhos": "Shortcuts: F5 refresh · Ctrl+Enter add · Del remove",
        "col_codigo": "Code",
        "col_ext": "Ext",
        "col_resolucao": "Resolution",
        "col_fps": "FPS",
        "col_tamanho": "Size",
        "col_video": "Video",
        "col_audio": "Audio",
        "col_idioma": "Language / track",
        "lbl_fila_titulo": "Download queue ({n} {itens})",
        "lbl_item_sing": "item",
        "lbl_item_plur": "items",
        "btn_importar_txt": "Import .txt",
        "btn_colar_lista": "Paste list",
        "btn_configurar_fila": "Configure queue",
        "btn_tentar_novamente": "Retry failed",
        "col_num": "#",
        "col_status": "Status",
        "col_modo": "Mode",
        "col_trecho": "Section",
        "col_prog": "Progress",
        "col_link": "Link",
        "btn_iniciar": "Start queue",
        "btn_retomar": "Resume queue",
        "btn_pausar": "Pause",
        "btn_cancelar": "Cancel",
        "lbl_simultaneos": "Parallel:",
        "status_pronto": "Ready to download",
        "status_pasta_alterada": "Output folder: {pasta}",
        "menu_yt_logado": "YouTube: ✓ Signed in (open)",
        "menu_yt_entrar": "Sign in to YouTube",
        "menu_vm_logado": "Vimeo: ✓ Signed in (open)",
        "menu_vm_entrar": "Sign in to Vimeo",
        "menu_outro_site": "Other site...",
        "menu_sair_login": "Sign out / clear saved login",
        "menu_sem_login": "No saved login",
        "boas_vindas_titulo": "Welcome to Baixador",
        "boas_vindas_msg": (
            "Where would you like to save your downloaded videos and audio?\n\n"
            "Current default folder:\n{pasta}\n\n"
            "Click 'Yes' to pick another folder now, or 'No' to keep the default folder "
            "(you can change it anytime under 'Change folder')."
        ),
    },
    "es": {
        "app_titulo": "Baixador",
        "pasta_label": "Carpeta: {pasta}",
        "btn_login": "Acceder",
        "btn_logado": "✓ Conectado",
        "btn_login_abrindo": "Accediendo...",
        "btn_atualizar": "Actualizar yt-dlp",
        "btn_atualizando": "Actualizando...",
        "btn_historico": "Historial",
        "btn_alterar_pasta": "Cambiar carpeta",
        "btn_abrir_pasta": "Abrir carpeta",
        "lbl_url_titulo": "URL del video, playlist o foto",
        "lbl_plataforma_aguardando": "Plataforma: esperando URL",
        "btn_colar": "Pegar",
        "btn_limpar": "Limpiar",
        "lbl_referer": "Referer (opcional):",
        "lbl_referer_dica": "Ej.: página donde está insertado Vimeo (corrige 403)",
        "lbl_modo": "Modo:",
        "modo_1": "Video sin audio",
        "modo_2": "Solo audio",
        "modo_3": "Video + audio (MP4/MKV)",
        "modo_4": "Recortar sección",
        "modo_5": "Foto PNG (After Effects)",
        "lbl_video": "Video:",
        "lbl_audio": "Audio:",
        "btn_adicionar_fila": "Añadir a la cola",
        "chk_clipboard": "Vigilar Ctrl+C",
        "chk_cookies": "Cookies",
        "chk_todos_formatos": "Todos los formatos",
        "chk_prores": "Convertir ProRes 422 HQ (AE)",
        "chk_log": "Mostrar registro",
        "lbl_origem_cookies": "Origen de cookies:",
        "lbl_fallback_cookies": "Alternativa automática si falla",
        "lbl_dica_tabela": "Doble clic selecciona · Verde: audio",
        "lbl_formato_audio": "Formato de audio:",
        "chk_legendas": "Subtítulos (.srt)",
        "chk_capa": "Portada incrustada",
        "lbl_atalhos": "Atajos: F5 recarga · Ctrl+Enter añade · Supr elimina",
        "col_codigo": "Código",
        "col_ext": "Ext",
        "col_resolucao": "Resolución",
        "col_fps": "FPS",
        "col_tamanho": "Tamaño",
        "col_video": "Video",
        "col_audio": "Audio",
        "col_idioma": "Idioma / pista",
        "lbl_fila_titulo": "Cola de descargas ({n} {itens})",
        "lbl_item_sing": "elemento",
        "lbl_item_plur": "elementos",
        "btn_importar_txt": "Importar .txt",
        "btn_colar_lista": "Pegar lista",
        "btn_configurar_fila": "Configurar cola",
        "btn_tentar_novamente": "Reintentar",
        "col_num": "#",
        "col_status": "Estado",
        "col_modo": "Modo",
        "col_trecho": "Tramo",
        "col_prog": "Progreso",
        "col_link": "Enlace",
        "btn_iniciar": "Iniciar cola",
        "btn_retomar": "Reanudar cola",
        "btn_pausar": "Pausar",
        "btn_cancelar": "Cancelar",
        "lbl_simultaneos": "Simultáneos:",
        "status_pronto": "Listo para descargar",
        "status_pasta_alterada": "Carpeta de destino: {pasta}",
        "menu_yt_logado": "YouTube: ✓ Conectado (abrir)",
        "menu_yt_entrar": "Iniciar sesión en YouTube",
        "menu_vm_logado": "Vimeo: ✓ Conectado (abrir)",
        "menu_vm_entrar": "Iniciar sesión en Vimeo",
        "menu_outro_site": "Otro sitio...",
        "menu_sair_login": "Cerrar sesión / borrar acceso",
        "menu_sem_login": "Sin sesión guardada",
        "boas_vindas_titulo": "Bienvenido a Baixador",
        "boas_vindas_msg": (
            "¿Dónde deseas guardar tus videos y audios descargados?\n\n"
            "Carpeta predeterminada actual:\n{pasta}\n\n"
            "Pulsa 'Sí' para elegir otra carpeta ahora, o 'No' para usar la predeterminada "
            "(puedes cambiarla cuando quieras en 'Cambiar carpeta')."
        ),
    },
    "fr": {
        "app_titulo": "Baixador",
        "pasta_label": "Dossier : {pasta}",
        "btn_login": "Connexion",
        "btn_logado": "✓ Connecté",
        "btn_login_abrindo": "Connexion...",
        "btn_atualizar": "Mettre à jour yt-dlp",
        "btn_atualizando": "Mise à jour...",
        "btn_historico": "Historique",
        "btn_alterar_pasta": "Changer dossier",
        "btn_abrir_pasta": "Ouvrir dossier",
        "lbl_url_titulo": "URL de la vidéo, playlist ou photo",
        "lbl_plataforma_aguardando": "Plateforme : en attente d'URL",
        "btn_colar": "Coller",
        "btn_limpar": "Effacer",
        "lbl_referer": "Referer (optionnel) :",
        "lbl_referer_dica": "Ex. : page intégrant la vidéo Vimeo (corrige 403)",
        "lbl_modo": "Mode :",
        "modo_1": "Vidéo sans audio",
        "modo_2": "Audio uniquement",
        "modo_3": "Vidéo + audio (MP4/MKV)",
        "modo_4": "Couper un extrait",
        "modo_5": "Photo PNG (After Effects)",
        "lbl_video": "Vidéo :",
        "lbl_audio": "Audio :",
        "btn_adicionar_fila": "Ajouter à la file",
        "chk_clipboard": "Surveiller Ctrl+C",
        "chk_cookies": "Cookies",
        "chk_todos_formatos": "Tous les formats",
        "chk_prores": "Convertir ProRes 422 HQ (AE)",
        "chk_log": "Afficher le journal",
        "lbl_origem_cookies": "Source des cookies :",
        "lbl_fallback_cookies": "Secours automatique en cas d'échec",
        "lbl_dica_tabela": "Double-clic sélectionne · Vert : audio",
        "lbl_formato_audio": "Format audio :",
        "chk_legendas": "Sous-titres (.srt)",
        "chk_capa": "Pochette intégrée",
        "lbl_atalhos": "Raccourcis : F5 actualise · Ctrl+Entrée ajoute · Suppr retire",
        "col_codigo": "Code",
        "col_ext": "Ext",
        "col_resolucao": "Résolution",
        "col_fps": "IPS",
        "col_tamanho": "Taille",
        "col_video": "Vidéo",
        "col_audio": "Audio",
        "col_idioma": "Langue / piste",
        "lbl_fila_titulo": "File d'attente ({n} {itens})",
        "lbl_item_sing": "élément",
        "lbl_item_plur": "éléments",
        "btn_importar_txt": "Importer .txt",
        "btn_colar_lista": "Coller liste",
        "btn_configurar_fila": "Configurer file",
        "btn_tentar_novamente": "Réessayer",
        "col_num": "#",
        "col_status": "Statut",
        "col_modo": "Mode",
        "col_trecho": "Extrait",
        "col_prog": "Progrès",
        "col_link": "Lien",
        "btn_iniciar": "Démarrer",
        "btn_retomar": "Reprendre",
        "btn_pausar": "Pause",
        "btn_cancelar": "Annuler",
        "lbl_simultaneos": "Parallèles :",
        "status_pronto": "Prêt à télécharger",
        "status_pasta_alterada": "Dossier de destination : {pasta}",
        "menu_yt_logado": "YouTube : ✓ Connecté (ouvrir)",
        "menu_yt_entrar": "Se connecter à YouTube",
        "menu_vm_logado": "Vimeo : ✓ Connecté (ouvrir)",
        "menu_vm_entrar": "Se connecter à Vimeo",
        "menu_outro_site": "Autre site...",
        "menu_sair_login": "Déconnexion / effacer la session",
        "menu_sem_login": "Aucune session enregistrée",
        "boas_vindas_titulo": "Bienvenue dans Baixador",
        "boas_vindas_msg": (
            "Où souhaitez-vous enregistrer vos vidéos et fichiers audio ?\n\n"
            "Dossier par défaut actuel :\n{pasta}\n\n"
            "Cliquez sur 'Oui' pour choisir un autre dossier, ou sur 'Non' pour garder le dossier par défaut "
            "(modifiable à tout moment via 'Changer dossier')."
        ),
    },
    "de": {
        "app_titulo": "Baixador",
        "pasta_label": "Ordner: {pasta}",
        "btn_login": "Anmelden",
        "btn_logado": "✓ Angemeldet",
        "btn_login_abrindo": "Anmelden...",
        "btn_atualizar": "yt-dlp aktualisieren",
        "btn_atualizando": "Aktualisiere...",
        "btn_historico": "Verlauf",
        "btn_alterar_pasta": "Ordner ändern",
        "btn_abrir_pasta": "Ordner öffnen",
        "lbl_url_titulo": "Video-, Playlist- oder Foto-URL",
        "lbl_plataforma_aguardando": "Plattform: warte auf URL",
        "btn_colar": "Einfügen",
        "btn_limpar": "Leeren",
        "lbl_referer": "Referer (optional):",
        "lbl_referer_dica": "Z. B.: Seite mit eingebettetem Vimeo-Video (behebt 403)",
        "lbl_modo": "Modus:",
        "modo_1": "Video ohne Ton",
        "modo_2": "Nur Audio",
        "modo_3": "Video + Audio (MP4/MKV)",
        "modo_4": "Abschnitt schneiden",
        "modo_5": "PNG-Bild (After Effects)",
        "lbl_video": "Video:",
        "lbl_audio": "Audio:",
        "btn_adicionar_fila": "Zur Warteschlange",
        "chk_clipboard": "Strg+C überwachen",
        "chk_cookies": "Cookies",
        "chk_todos_formatos": "Alle Formate",
        "chk_prores": "ProRes 422 HQ konvertieren (AE)",
        "chk_log": "Protokoll zeigen",
        "lbl_origem_cookies": "Cookie-Quelle:",
        "lbl_fallback_cookies": "Automatischer Fallback bei Fehler",
        "lbl_dica_tabela": "Doppelklick wählt · Grün: Audio",
        "lbl_formato_audio": "Audioformat:",
        "chk_legendas": "Untertitel (.srt)",
        "chk_capa": "Cover einbetten",
        "lbl_atalhos": "Kürzel: F5 aktualisiert · Strg+Enter fügt hinzu · Entf entfernt",
        "col_codigo": "Code",
        "col_ext": "Ext",
        "col_resolucao": "Auflösung",
        "col_fps": "FPS",
        "col_tamanho": "Größe",
        "col_video": "Video",
        "col_audio": "Audio",
        "col_idioma": "Sprache / Spur",
        "lbl_fila_titulo": "Warteschlange ({n} {itens})",
        "lbl_item_sing": "Eintrag",
        "lbl_item_plur": "Einträge",
        "btn_importar_txt": ".txt importieren",
        "btn_colar_lista": "Liste einfügen",
        "btn_configurar_fila": "Liste anpassen",
        "btn_tentar_novamente": "Erneut versuchen",
        "col_num": "#",
        "col_status": "Status",
        "col_modo": "Modus",
        "col_trecho": "Abschnitt",
        "col_prog": "Fortschritt",
        "col_link": "Link",
        "btn_iniciar": "Starten",
        "btn_retomar": "Fortsetzen",
        "btn_pausar": "Pause",
        "btn_cancelar": "Abbrechen",
        "lbl_simultaneos": "Parallel:",
        "status_pronto": "Bereit zum Herunterladen",
        "status_pasta_alterada": "Zielordner: {pasta}",
        "menu_yt_logado": "YouTube: ✓ Angemeldet (öffnen)",
        "menu_yt_entrar": "Bei YouTube anmelden",
        "menu_vm_logado": "Vimeo: ✓ Angemeldet (öffnen)",
        "menu_vm_entrar": "Bei Vimeo anmelden",
        "menu_outro_site": "Andere Seite...",
        "menu_sair_login": "Abmelden / Login löschen",
        "menu_sem_login": "Kein gespeicherter Login",
        "boas_vindas_titulo": "Willkommen bei Baixador",
        "boas_vindas_msg": (
            "Wo möchten Sie heruntergeladene Videos und Audios speichern?\n\n"
            "Aktueller Standardordner:\n{pasta}\n\n"
            "Klicken Sie auf 'Ja', um jetzt einen anderen Ordner zu wählen, oder auf 'Nein' für den Standardordner "
            "(jederzeit änderbar unter 'Ordner ändern')."
        ),
    },
}


def normalizar_idioma(codigo):
    bruto = str(codigo or "").strip()
    if bruto in _CODIGOS_VALIDOS:
        return bruto
    baixo = bruto.lower().replace("_", "-")
    for prefixo, canonico in (
        ("pt", "pt-BR"),
        ("en", "en"),
        ("es", "es"),
        ("fr", "fr"),
        ("de", "de"),
    ):
        if baixo == prefixo or baixo.startswith(prefixo + "-"):
            return canonico
    return "pt-BR"


def definir_idioma(codigo):
    global _IDIOMA_ATUAL
    norm = normalizar_idioma(codigo)
    with _LOCK:
        _IDIOMA_ATUAL = norm
    return norm


def obter_idioma():
    with _LOCK:
        return _IDIOMA_ATUAL


def rotulo_idioma(codigo=None):
    alvo = normalizar_idioma(codigo if codigo is not None else obter_idioma())
    for cod, rot in IDIOMAS:
        if cod == alvo:
            return rot
    return "Português"


def codigo_por_rotulo(rotulo):
    limpo = str(rotulo or "").strip()
    for cod, rot in IDIOMAS:
        if rot == limpo:
            return cod
    return "pt-BR"


def t(chave, idioma=None, **kwargs):
    cod = normalizar_idioma(idioma if idioma is not None else obter_idioma())
    mapa = TRADUCOES.get(cod) or TRADUCOES["pt-BR"]
    texto = mapa.get(chave)
    if texto is None:
        texto = TRADUCOES["pt-BR"].get(chave, chave)
    if kwargs:
        try:
            return texto.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            return texto
    return texto
