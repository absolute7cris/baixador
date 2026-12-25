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
        "menu_config_titulo": "Configurações",
        "menu_idioma": "Idioma",
        "menu_login": "Login",
        "menu_site_logado": "{site}: ✓ Logado (abrir)",
        "menu_site_entrar": "Entrar no {site}",
        "menu_como_mexer": "Como mexer",
        "btn_fechar": "Fechar",
        "cookie_auto": "Automático (recomendado)",
        "cookie_arquivo": "cookies.txt",
        "plataforma_fmt": "Plataforma: {plataforma}",
        "status_consultando": "Consultando informações e formatos...",
        "status_pronto_curto": "Pronto",
        "status_atualizando_ytdlp": "Atualizando yt-dlp...",
        "status_ytdlp_ok": "yt-dlp verificado/atualizado",
        "status_ytdlp_erro": "Erro ao atualizar yt-dlp",
        "status_login_aberto": "Janela de login aberta (feche ao concluir)...",
        "status_login_salvo": "Login salvo e ativo (cookies.txt atualizado)!",
        "status_login_sem_sessao": "Janela de login fechada (sem sessão ativa detectada)",
        "status_login_fechado": "Login fechado sem novos cookies",
        "status_login_erro": "Falha ao abrir login embutido",
        "status_login_removido": "Login salvo removido",
        "status_fila_limpa": "Fila limpa",
        "st_aguardando": "Aguardando",
        "st_baixando": "Baixando...",
        "st_concluido": "Concluído",
        "st_concluido_aviso": "Concluído (aviso)",
        "st_erro": "Erro",
        "st_pausado": "Pausado",
        "st_cancelado": "Cancelado",
        "guia_titulo": "Como mexer no Baixador",
        "guia_subtitulo": "Atalhos, formatos, login e dicas rápidas",
        "guia_secao_atalhos": "Atalhos de teclado e mouse",
        "guia_atalhos_texto": (
            "• Duplo clique (tabela de formatos): seleciona o código de vídeo ou áudio.\n"
            "• Duplo clique (fila): tenta novamente um item com erro ou cancelado.\n"
            "• F5: recarrega as informações e formatos do link atual.\n"
            "• Ctrl+Enter: adiciona o link à fila (ou inicia a fila se a URL estiver vazia).\n"
            "• Delete: remove o item selecionado da fila."
        ),
        "guia_secao_tabela": "Tabela de formatos e cores",
        "guia_tabela_texto": (
            "• Linhas verdes indicam faixas somente de áudio.\n"
            "• Linhas brancas indicam faixas de vídeo (ou vídeo + áudio).\n"
            "• Marque 'Todos os formatos' se quiser listar todas as variações disponíveis.\n"
            "• Sem selecionar códigos, o yt-dlp escolhe automaticamente a melhor qualidade."
        ),
        "guia_secao_login": "Login embutido e Cookies",
        "guia_login_texto": (
            "• Abra a engrenagem > Login para entrar em YouTube, Vimeo, TikTok, Instagram, "
            "X/Twitter ou outro site. Feche a janela ao concluir para salvar os cookies.\n"
            "• Em 'Origem dos cookies', o modo Automático tenta os navegadores detectados "
            "e o cookies.txt com fallback automático se houver erro.\n"
            "• Quando há login salvo, aparece um ponto verde no ícone de engrenagem."
        ),
        "guia_secao_referer": "Campo Referer (Vimeo 403)",
        "guia_referer_texto": (
            "• Opcional: só preencha quando um vídeo incorporado (comum no Vimeo) retornar "
            "erro 403 Forbidden mesmo logado.\n"
            "• Cole o endereço da página/site onde o vídeo está incorporado."
        ),
        "guia_secao_dicas": "Edição e Fila",
        "guia_dicas_texto": (
            "• Ative 'Converter ProRes 422 HQ (AE)' para gerar MOV pronto para After Effects "
            "(10-bit 4:2:2 + áudio PCM 24-bit).\n"
            "• Use 'Importar .txt' ou 'Colar lista' para adicionar vários links de uma vez.\n"
            "• Itens pendentes são salvos automaticamente ao fechar o programa.\n"
            "• Ajuste 'Simultâneos' (1 a 8) para baixar mais de um arquivo ao mesmo tempo."
        ),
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
        "menu_config_titulo": "Settings",
        "menu_idioma": "Language",
        "menu_login": "Sign in",
        "menu_site_logado": "{site}: ✓ Signed in (open)",
        "menu_site_entrar": "Sign in to {site}",
        "menu_como_mexer": "How to use",
        "btn_fechar": "Close",
        "cookie_auto": "Automatic (recommended)",
        "cookie_arquivo": "cookies.txt",
        "plataforma_fmt": "Platform: {plataforma}",
        "status_consultando": "Fetching info and formats...",
        "status_pronto_curto": "Ready",
        "status_atualizando_ytdlp": "Updating yt-dlp...",
        "status_ytdlp_ok": "yt-dlp checked/updated",
        "status_ytdlp_erro": "Error updating yt-dlp",
        "status_login_aberto": "Sign-in window open (close when done)...",
        "status_login_salvo": "Sign-in saved and active (cookies.txt updated)!",
        "status_login_sem_sessao": "Sign-in window closed (no active session detected)",
        "status_login_fechado": "Sign-in closed with no new cookies",
        "status_login_erro": "Failed to open embedded sign-in",
        "status_login_removido": "Saved sign-in removed",
        "status_fila_limpa": "Queue cleared",
        "st_aguardando": "Queued",
        "st_baixando": "Downloading...",
        "st_concluido": "Done",
        "st_concluido_aviso": "Done (warning)",
        "st_erro": "Error",
        "st_pausado": "Paused",
        "st_cancelado": "Canceled",
        "guia_titulo": "How to use Baixador",
        "guia_subtitulo": "Shortcuts, formats, sign-in and quick tips",
        "guia_secao_atalhos": "Keyboard and mouse shortcuts",
        "guia_atalhos_texto": (
            "• Double-click (formats table): selects the video or audio code.\n"
            "• Double-click (queue): retries a failed or canceled item.\n"
            "• F5: refreshes info and formats for the current link.\n"
            "• Ctrl+Enter: adds the link to the queue (or starts the queue if URL is empty).\n"
            "• Delete: removes the selected item from the queue."
        ),
        "guia_secao_tabela": "Formats table and colors",
        "guia_tabela_texto": (
            "• Green rows indicate audio-only tracks.\n"
            "• White rows indicate video (or video + audio) tracks.\n"
            "• Check 'All formats' to list every available stream.\n"
            "• Leave codes blank to let yt-dlp automatically pick the best quality."
        ),
        "guia_secao_login": "Embedded sign-in and Cookies",
        "guia_login_texto": (
            "• Open Gear > Sign in to log into YouTube, Vimeo, TikTok, Instagram, X/Twitter "
            "or any other site. Close the window when done to save cookies.\n"
            "• Under 'Cookie source', Automatic tries detected browsers and cookies.txt "
            "with automatic fallback on failure.\n"
            "• A small green dot on the gear icon shows when a login is saved."
        ),
        "guia_secao_referer": "Referer field (Vimeo 403)",
        "guia_referer_texto": (
            "• Optional: only fill this when an embedded video (common on Vimeo) returns "
            "HTTP 403 Forbidden even when signed in.\n"
            "• Paste the address of the page/site where the video is embedded."
        ),
        "guia_secao_dicas": "Editing and Queue",
        "guia_dicas_texto": (
            "• Enable 'Convert ProRes 422 HQ (AE)' to create After Effects-ready MOV files "
            "(10-bit 4:2:2 + 24-bit PCM audio).\n"
            "• Use 'Import .txt' or 'Paste list' to queue multiple links at once.\n"
            "• Pending items are saved automatically when you close the app.\n"
            "• Adjust 'Parallel' (1 to 8) to download multiple files simultaneously."
        ),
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
        "menu_config_titulo": "Configuración",
        "menu_idioma": "Idioma",
        "menu_login": "Iniciar sesión",
        "menu_site_logado": "{site}: ✓ Conectado (abrir)",
        "menu_site_entrar": "Iniciar sesión en {site}",
        "menu_como_mexer": "Cómo usar",
        "btn_fechar": "Cerrar",
        "cookie_auto": "Automático (recomendado)",
        "cookie_arquivo": "cookies.txt",
        "plataforma_fmt": "Plataforma: {plataforma}",
        "status_consultando": "Consultando información y formatos...",
        "status_pronto_curto": "Listo",
        "status_atualizando_ytdlp": "Actualizando yt-dlp...",
        "status_ytdlp_ok": "yt-dlp verificado/actualizado",
        "status_ytdlp_erro": "Error al actualizar yt-dlp",
        "status_login_aberto": "Ventana de inicio de sesión abierta (cierra al terminar)...",
        "status_login_salvo": "¡Sesión guardada y activa (cookies.txt actualizado)!",
        "status_login_sem_sessao": "Ventana cerrada (no se detectó sesión activa)",
        "status_login_fechado": "Inicio de sesión cerrado sin nuevas cookies",
        "status_login_erro": "No se pudo abrir el inicio de sesión",
        "status_login_removido": "Sesión guardada eliminada",
        "status_fila_limpa": "Cola vacía",
        "st_aguardando": "En espera",
        "st_baixando": "Descargando...",
        "st_concluido": "Listo",
        "st_concluido_aviso": "Listo (aviso)",
        "st_erro": "Error",
        "st_pausado": "Pausado",
        "st_cancelado": "Cancelado",
        "guia_titulo": "Cómo usar Baixador",
        "guia_subtitulo": "Atajos, formatos, inicio de sesión y consejos",
        "guia_secao_atalhos": "Atajos de teclado y ratón",
        "guia_atalhos_texto": (
            "• Doble clic (tabla de formatos): selecciona el código de video o audio.\n"
            "• Doble clic (cola): reintenta un elemento con error o cancelado.\n"
            "• F5: recarga la información y formatos del enlace actual.\n"
            "• Ctrl+Enter: añade el enlace a la cola (o la inicia si la URL está vacía).\n"
            "• Supr: elimina el elemento seleccionado de la cola."
        ),
        "guia_secao_tabela": "Tabla de formatos y colores",
        "guia_tabela_texto": (
            "• Las filas verdes indican pistas solo de audio.\n"
            "• Las filas blancas indican pistas de video (o video + audio).\n"
            "• Marca 'Todos los formatos' para ver todas las opciones disponibles.\n"
            "• Si dejas los códigos vacíos, yt-dlp elige la mejor calidad."
        ),
        "guia_secao_login": "Inicio de sesión y Cookies",
        "guia_login_texto": (
            "• Abre el engranaje > Iniciar sesión para entrar en YouTube, Vimeo, TikTok, "
            "Instagram, X/Twitter u otro sitio. Cierra la ventana al terminar para guardar.\n"
            "• En 'Origen de cookies', Automático prueba navegadores y cookies.txt.\n"
            "• Un punto verde en el engranaje indica que hay una sesión guardada."
        ),
        "guia_secao_referer": "Campo Referer (Vimeo 403)",
        "guia_referer_texto": (
            "• Opcional: rellénalo solo si un video incrustado (común en Vimeo) devuelve "
            "error 403 Forbidden aunque hayas iniciado sesión.\n"
            "• Pega la dirección de la página donde está insertado el video."
        ),
        "guia_secao_dicas": "Edición y Cola",
        "guia_dicas_texto": (
            "• Activa 'Convertir ProRes 422 HQ (AE)' para crear MOV listo para After Effects "
            "(10-bit 4:2:2 + audio PCM 24-bit).\n"
            "• Usa 'Importar .txt' o 'Pegar lista' para añadir varios enlaces.\n"
            "• Los elementos pendientes se guardan automáticamente al cerrar.\n"
            "• Ajusta 'Simultáneos' (1 a 8) para descargar varios archivos a la vez."
        ),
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
        "menu_config_titulo": "Paramètres",
        "menu_idioma": "Langue",
        "menu_login": "Connexion",
        "menu_site_logado": "{site} : ✓ Connecté (ouvrir)",
        "menu_site_entrar": "Se connecter à {site}",
        "menu_como_mexer": "Comment utiliser",
        "btn_fechar": "Fermer",
        "cookie_auto": "Automatique (recommandé)",
        "cookie_arquivo": "cookies.txt",
        "plataforma_fmt": "Plateforme : {plataforma}",
        "status_consultando": "Récupération des infos et formats...",
        "status_pronto_curto": "Prêt",
        "status_atualizando_ytdlp": "Mise à jour de yt-dlp...",
        "status_ytdlp_ok": "yt-dlp vérifié/mis à jour",
        "status_ytdlp_erro": "Erreur lors de la mise à jour",
        "status_login_aberto": "Fenêtre de connexion ouverte (fermez une fois terminé)...",
        "status_login_salvo": "Session enregistrée et active (cookies.txt mis à jour) !",
        "status_login_sem_sessao": "Fenêtre fermée (aucune session active détectée)",
        "status_login_fechado": "Fenêtre fermée sans nouveaux cookies",
        "status_login_erro": "Échec d'ouverture de la connexion",
        "status_login_removido": "Session enregistrée supprimée",
        "status_fila_limpa": "File vidée",
        "st_aguardando": "En attente",
        "st_baixando": "Téléchargement...",
        "st_concluido": "Terminé",
        "st_concluido_aviso": "Terminé (avert.)",
        "st_erro": "Erreur",
        "st_pausado": "En pause",
        "st_cancelado": "Annulé",
        "guia_titulo": "Comment utiliser Baixador",
        "guia_subtitulo": "Raccourcis, formats, connexion et astuces",
        "guia_secao_atalhos": "Raccourcis clavier et souris",
        "guia_atalhos_texto": (
            "• Double-clic (formats) : sélectionne le code vidéo ou audio.\n"
            "• Double-clic (file) : réessaie un élément en erreur ou annulé.\n"
            "• F5 : actualise les informations et formats du lien.\n"
            "• Ctrl+Entrée : ajoute le lien à la file (ou démarre si l'URL est vide).\n"
            "• Suppr : retire l'élément sélectionné de la file."
        ),
        "guia_secao_tabela": "Tableau des formats et couleurs",
        "guia_tabela_texto": (
            "• Les lignes vertes indiquent les pistes audio uniquement.\n"
            "• Les lignes blanches indiquent la vidéo (ou vidéo + audio).\n"
            "• Cochez 'Tous les formats' pour afficher tous les flux.\n"
            "• Sans code sélectionné, yt-dlp choisit la meilleure qualité."
        ),
        "guia_secao_login": "Connexion intégrée et Cookies",
        "guia_login_texto": (
            "• Ouvrez Engrenage > Connexion pour YouTube, Vimeo, TikTok, Instagram, "
            "X/Twitter ou un autre site. Fermez la fenêtre pour enregistrer.\n"
            "• En mode Automatique, les navigateurs détectés et cookies.txt sont essayés.\n"
            "• Un point vert sur l'engrenage indique qu'une session est enregistrée."
        ),
        "guia_secao_referer": "Champ Referer (Vimeo 403)",
        "guia_referer_texto": (
            "• Optionnel : à remplir seulement si une vidéo intégrée (Vimeo) renvoie "
            "une erreur 403 Forbidden même connecté.\n"
            "• Collez l'adresse de la page intégrant la vidéo."
        ),
        "guia_secao_dicas": "Montage et File",
        "guia_dicas_texto": (
            "• Activez 'Convertir ProRes 422 HQ (AE)' pour créer des fichiers MOV "
            "prêts pour After Effects (10-bit 4:2:2 + PCM 24-bit).\n"
            "• Utilisez 'Importer .txt' ou 'Coller liste' pour plusieurs liens.\n"
            "• Les éléments en attente sont sauvegardés automatiquement.\n"
            "• Réglez 'Parallèles' (1 à 8) pour télécharger en simultané."
        ),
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
        "menu_config_titulo": "Einstellungen",
        "menu_idioma": "Sprache",
        "menu_login": "Anmelden",
        "menu_site_logado": "{site}: ✓ Angemeldet (öffnen)",
        "menu_site_entrar": "Bei {site} anmelden",
        "menu_como_mexer": "Anleitung",
        "btn_fechar": "Schließen",
        "cookie_auto": "Automatisch (empfohlen)",
        "cookie_arquivo": "cookies.txt",
        "plataforma_fmt": "Plattform: {plataforma}",
        "status_consultando": "Infos und Formate werden abgerufen...",
        "status_pronto_curto": "Bereit",
        "status_atualizando_ytdlp": "yt-dlp wird aktualisiert...",
        "status_ytdlp_ok": "yt-dlp geprüft/aktualisiert",
        "status_ytdlp_erro": "Fehler beim Aktualisieren",
        "status_login_aberto": "Login-Fenster geöffnet (danach schließen)...",
        "status_login_salvo": "Login gespeichert und aktiv (cookies.txt aktualisiert)!",
        "status_login_sem_sessao": "Fenster geschlossen (keine aktive Sitzung erkannt)",
        "status_login_fechado": "Login ohne neue Cookies geschlossen",
        "status_login_erro": "Login-Fenster konnte nicht geöffnet werden",
        "status_login_removido": "Gespeicherter Login entfernt",
        "status_fila_limpa": "Warteschlange geleert",
        "st_aguardando": "Wartend",
        "st_baixando": "Lädt...",
        "st_concluido": "Fertig",
        "st_concluido_aviso": "Fertig (Hinweis)",
        "st_erro": "Fehler",
        "st_pausado": "Pausiert",
        "st_cancelado": "Abgebrochen",
        "guia_titulo": "Anleitung für Baixador",
        "guia_subtitulo": "Kürzel, Formate, Login und schnelle Tipps",
        "guia_secao_atalhos": "Tastatur- und Mauskürzel",
        "guia_atalhos_texto": (
            "• Doppelklick (Formate): wählt den Video- oder Audiocode.\n"
            "• Doppelklick (Warteschlange): startet fehlerhafte Einträge neu.\n"
            "• F5: lädt Infos und Formate des Links neu.\n"
            "• Strg+Enter: fügt hinzu (oder startet, wenn das URL-Feld leer ist).\n"
            "• Entf: entfernt den ausgewählten Eintrag."
        ),
        "guia_secao_tabela": "Format-Tabelle und Farben",
        "guia_tabela_texto": (
            "• Grüne Zeilen sind reine Audiospuren.\n"
            "• Weiße Zeilen sind Videospuren (oder Video + Audio).\n"
            "• Aktiviere 'Alle Formate', um alle Streams zu sehen.\n"
            "• Ohne Codewahl nutzt yt-dlp automatisch die beste Qualität."
        ),
        "guia_secao_login": "Integrierter Login & Cookies",
        "guia_login_texto": (
            "• Über Zahnrad > Anmelden kannst du dich bei YouTube, Vimeo, TikTok, "
            "Instagram, X/Twitter oder einer anderen Seite anmelden.\n"
            "• Unter 'Cookie-Quelle' nutzt Automatisch erkannte Browser und cookies.txt.\n"
            "• Ein grüner Punkt am Zahnrad zeigt einen gespeicherten Login."
        ),
        "guia_secao_referer": "Referer-Feld (Vimeo 403)",
        "guia_referer_texto": (
            "• Optional: nur nötig, wenn ein eingebettetes Video (z. B. Vimeo) trotz "
            "Login HTTP 403 Forbidden meldet.\n"
            "• Füge die Adresse der Seite ein, auf der das Video eingebettet ist."
        ),
        "guia_secao_dicas": "Bearbeitung & Warteschlange",
        "guia_dicas_texto": (
            "• Aktiviere 'ProRes 422 HQ konvertieren (AE)' für After-Effects-MOV "
            "(10-Bit 4:2:2 + 24-Bit PCM-Audio).\n"
            "• Nutze '.txt importieren' oder 'Liste einfügen' für mehrere Links.\n"
            "• Offene Einträge werden beim Schließen automatisch gespeichert.\n"
            "• Mit 'Parallel' (1–8) lädst du mehrere Dateien gleichzeitig."
        ),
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
