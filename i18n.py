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
        "chk_prores": "Converter ProRes 422 LT (AE)",
        "chk_log": "Mostrar log",
        "lbl_origem_cookies": "Origem dos cookies:",
        "lbl_fallback_cookies": "Fallback automático se falhar",
        "lbl_dica_tabela": "Duplo clique seleciona · Verde: áudio",
        "lbl_formato_audio": "Formato do áudio:",
        "chk_legendas": "Legendas (.srt)",
        "chk_capa": "Capa embutida",
        "chk_capa_sem_wav": "Capa embutida (indisponível em WAV)",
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
        "guia_subtitulo": "Passo a passo simples, atalhos e dicas rápidas",
        "guia_secao_passos": "Passo a passo rápido",
        "guia_passos_texto": (
            "1. Cole o link do vídeo, playlist ou foto no campo de URL.\n"
            "2. Escolha o modo (só vídeo, só áudio, vídeo + áudio, corte ou foto PNG).\n"
            "3. (Opcional) Dê duplo clique em uma linha da tabela para escolher a qualidade.\n"
            "4. Clique em 'Adicionar à fila' e depois em 'Iniciar fila'."
        ),
        "guia_secao_atalhos": "Atalhos de teclado e mouse",
        "guia_atalhos_texto": (
            "• Duplo clique (tabela de formatos): seleciona o vídeo ou áudio.\n"
            "• Duplo clique (fila): tenta de novo um item com erro ou cancelado.\n"
            "• F5: recarrega os formatos do link atual.\n"
            "• Ctrl+Enter: adiciona à fila (ou inicia a fila se o link estiver vazio).\n"
            "• Delete: remove o item selecionado da fila."
        ),
        "guia_secao_tabela": "Cores da tabela",
        "guia_tabela_texto": (
            "• Verde: faixa somente de áudio.\n"
            "• Branco: faixa de vídeo (ou vídeo + áudio).\n"
            "• Se você não escolher nenhum código, o app pega a melhor qualidade sozinho."
        ),
        "guia_secao_login": "Login e Cookies",
        "guia_login_texto": (
            "• Clique na engrenagem > Login para entrar em YouTube, Vimeo, TikTok, Instagram, "
            "X / Twitter ou outro site. Quando terminar de entrar, feche a janela para salvar.\n"
            "• Na 'Origem dos cookies', deixe em Automático para o app tentar sozinho se um site pedir login."
        ),
        "guia_secao_referer": "Campo Referer (só para Vimeo 403)",
        "guia_referer_texto": (
            "• Pode deixar em branco na maioria dos casos.\n"
            "• Só preencha se um vídeo incorporado (comum no Vimeo) der erro 403 mesmo logado — "
            "cole o link da página onde o vídeo está colocado."
        ),
        "guia_secao_dicas": "Dicas úteis",
        "guia_dicas_texto": (
            "• Marque 'Converter ProRes 422 LT (AE)' para editar direto no After Effects.\n"
            "• Use 'Importar .txt' ou 'Colar lista' para baixar vários links de uma vez.\n"
            "• A fila pendente fica salva sozinha quando você fecha o programa.\n"
            "• Em 'Simultâneos', escolha de 1 a 8 downloads ao mesmo tempo."
        ),
        "menu_tema_claro": "Tema claro",
        "menu_tema_escuro": "Tema escuro",
        "aviso_ytdlp_desatualizado": "yt-dlp desatualizado ({local} → {remota}). Atualize para evitar erros nos sites.",
        "aviso_app_desatualizado": "Nova versão do Baixador disponível: v{remota} (atual: v{local}).",
        "btn_baixar_atualizacao": "Baixar atualização",
        "btn_baixando_atualizacao": "Baixando... {pct}%",
        "update_app_pronto_titulo": "Atualização pronta",
        "update_app_pronto_msg": "O instalador da versão v{versao} foi baixado com segurança.\n\nDeseja fechar o Baixador e iniciar a instalação agora?",
        "update_app_erro_titulo": "Falha ao baixar atualização",
        "update_app_erro_msg": "Não foi possível baixar o instalador automaticamente:\n{erro}\n\nDeseja abrir a página de Releases no navegador?",
        "btn_ignorar": "Agora não",
        "erro_subtitulo": "Você pode copiar o texto completo abaixo para enviar ou analisar o erro:",
        "erro_dica_ytdlp": "Esse erro costuma acontecer quando o site muda. Atualizar o yt-dlp geralmente resolve.",
        "erro_copiar": "Copiar erro",
        "erro_copiado": "✓ Copiado!",
        "guia_aba_uso": "Guia de uso",
        "guia_aba_erros": "Erros comuns",
        "guia_secao_urls": "URLs e playlists",
        "guia_urls_texto": (
            "Cole o link no campo de URL (ou arraste/solte na janela).\n"
            "Exemplo: https://www.youtube.com/watch?v=dQw4w9WgXcQ\n"
            "Playlists são detectadas automaticamente e podem ser adicionadas inteiras à fila."
        ),
        "guia_secao_modos": "Modos de download",
        "guia_modos_texto": (
            "• Vídeo sem áudio / Vídeo + áudio (MP4/MKV): escolhe a melhor qualidade ou o código da tabela.\n"
            "• Somente áudio: salva em WAV, MP3, M4A ou FLAC (com capa e legendas .srt opcionais).\n"
            "• Cortar trecho: informe início e fim (ex.: 00:30 até 01:15) para baixar só a parte desejada.\n"
            "• Foto PNG: baixa e converte uma imagem HTTP/HTTPS para PNG (ideal para After Effects)."
        ),
        "guia_secao_fila_txt": "Fila e importação .txt",
        "guia_fila_txt_texto": (
            "Use 'Importar .txt' ou 'Colar lista' para vários links de uma vez.\n"
            "Linhas que começam com # são ignoradas. Exemplo:\n"
            "  # Meus clipes\n"
            "  https://youtu.be/VIDEO_1\n"
            "  https://vimeo.com/123456789\n"
            "A fila pendente é salva automaticamente ao fechar o app."
        ),
        "guia_secao_prores": "Conversão para ProRes 422 LT (After Effects)",
        "guia_prores_texto": (
            "Marque 'Converter ProRes 422 LT (AE)' para gerar .mov ProRes 422 LT (10-bit 4:2:2) "
            "com áudio PCM 24-bit sem perdas.\n"
            "Requer ffmpeg/ffprobe. Se a conversão falhar, o arquivo original é mantido."
        ),
        "guia_erro_403_tit": "Erro 403 Forbidden (Vimeo / vídeos incorporados)",
        "guia_erro_403_txt": (
            "Causa: o servidor bloqueou o acesso direto.\n"
            "O que fazer: cole o link da página onde o vídeo está incorporado no campo 'Referer (opcional)' "
            "(ex.: https://site-do-curso.com). Se for privado, ative 'Cookies'."
        ),
        "guia_erro_bot_tit": "Sign in to confirm you're not a bot (YouTube)",
        "guia_erro_bot_txt": (
            "Causa: verificação anti-robô do YouTube.\n"
            "O que fazer: clique em 'Atualizar yt-dlp', desligue VPN se houver, ou faça login na engrenagem > Login "
            "(também funciona com cookies.txt ou Firefox)."
        ),
        "guia_erro_dpapi_tit": "DPAPI / Failed to decrypt cookies",
        "guia_erro_dpapi_txt": (
            "Causa: o Windows bloqueia a leitura de cookies do Chrome, Brave e Edge.\n"
            "O que fazer: para vídeos públicos, desmarque 'Cookies'. Para privados, use o login embutido, "
            "Firefox ou um arquivo cookies.txt."
        ),
        "guia_erro_formato_tit": "Requested format is not available / erro de extração",
        "guia_erro_formato_txt": (
            "Causa: o site mudou ou o código selecionado não existe mais.\n"
            "O que fazer: clique em 'Atualizar yt-dlp' e recarregue os formatos com F5."
        ),
        "guia_erro_ffmpeg_tit": "ffmpeg ou ffprobe não encontrado",
        "guia_erro_ffmpeg_txt": (
            "Causa: cortes, mesclagem de vídeo + áudio, conversão de áudio e ProRes dependem do ffmpeg.\n"
            "O que fazer: use o instalador oficial Baixador_Setup.exe ou instale com: winget install Gyan.FFmpeg."
        ),
        "guia_erro_rede_tit": "Timeout / erro de conexão",
        "guia_erro_rede_txt": (
            "Causa: instabilidade na internet ou bloqueio temporário do servidor.\n"
            "O que fazer: verifique sua conexão, aguarde alguns segundos e dê duplo clique no item da fila para tentar de novo."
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
        "chk_prores": "Convert ProRes 422 LT (AE)",
        "chk_log": "Show log",
        "lbl_origem_cookies": "Cookie source:",
        "lbl_fallback_cookies": "Automatic fallback on failure",
        "lbl_dica_tabela": "Double-click selects · Green: audio",
        "lbl_formato_audio": "Audio format:",
        "chk_legendas": "Subtitles (.srt)",
        "chk_capa": "Embed thumbnail",
        "chk_capa_sem_wav": "Embed thumbnail (unavailable for WAV)",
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
        "guia_subtitulo": "Simple step-by-step guide, shortcuts and quick tips",
        "guia_secao_passos": "Quick start",
        "guia_passos_texto": (
            "1. Paste the video, playlist or photo link in the URL box.\n"
            "2. Pick a mode (video only, audio only, video + audio, trim or PNG photo).\n"
            "3. (Optional) Double-click a row in the table to pick a specific quality.\n"
            "4. Click 'Add to queue' and then 'Start queue'."
        ),
        "guia_secao_atalhos": "Keyboard and mouse shortcuts",
        "guia_atalhos_texto": (
            "• Double-click (formats table): selects the video or audio track.\n"
            "• Double-click (queue): retries a failed or canceled item.\n"
            "• F5: refreshes formats for the current link.\n"
            "• Ctrl+Enter: adds to queue (or starts queue if URL is empty).\n"
            "• Delete: removes the selected item from the queue."
        ),
        "guia_secao_tabela": "Table colors",
        "guia_tabela_texto": (
            "• Green: audio-only track.\n"
            "• White: video (or video + audio) track.\n"
            "• If you leave the codes blank, the app automatically picks the best quality."
        ),
        "guia_secao_login": "Sign in and Cookies",
        "guia_login_texto": (
            "• Click Gear > Sign in to log into YouTube, Vimeo, TikTok, Instagram, "
            "X / Twitter or another site. Close the window when done to save.\n"
            "• Under 'Cookie source', leave it on Automatic so the app retries automatically if needed."
        ),
        "guia_secao_referer": "Referer field (only for Vimeo 403)",
        "guia_referer_texto": (
            "• You can leave this blank most of the time.\n"
            "• Only fill it in if an embedded video (common on Vimeo) gives error 403 even when signed in — "
            "paste the link of the page where the video is embedded."
        ),
        "guia_secao_dicas": "Useful tips",
        "guia_dicas_texto": (
            "• Check 'Convert ProRes 422 LT (AE)' to edit directly in After Effects.\n"
            "• Use 'Import .txt' or 'Paste list' to download multiple links at once.\n"
            "• Pending queue items are saved automatically when you close the app.\n"
            "• Adjust 'Parallel' (1 to 8) to download multiple files at the same time."
        ),
        "menu_tema_claro": "Light theme",
        "menu_tema_escuro": "Dark theme",
        "aviso_ytdlp_desatualizado": "yt-dlp is outdated ({local} → {remota}). Update to avoid site errors.",
        "aviso_app_desatualizado": "New Baixador version available: v{remota} (current: v{local}).",
        "btn_baixar_atualizacao": "Download update",
        "btn_baixando_atualizacao": "Downloading... {pct}%",
        "update_app_pronto_titulo": "Update ready",
        "update_app_pronto_msg": "The installer for v{versao} has been downloaded safely.\n\nClose Baixador and run the installer now?",
        "update_app_erro_titulo": "Update download failed",
        "update_app_erro_msg": "Could not download the installer automatically:\n{erro}\n\nOpen the Releases page in your browser?",
        "btn_ignorar": "Not now",
        "erro_subtitulo": "You can copy the full text below to share or diagnose the error:",
        "erro_dica_ytdlp": "This error often happens when a site changes. Updating yt-dlp usually fixes it.",
        "erro_copiar": "Copy error",
        "erro_copiado": "✓ Copied!",
        "guia_aba_uso": "Usage guide",
        "guia_aba_erros": "Common errors",
        "guia_secao_urls": "URLs and playlists",
        "guia_urls_texto": (
            "Paste the link into the URL box (or drag and drop onto the window).\n"
            "Example: https://www.youtube.com/watch?v=dQw4w9WgXcQ\n"
            "Playlists are detected automatically and can be added to the queue in bulk."
        ),
        "guia_secao_modos": "Download modes",
        "guia_modos_texto": (
            "• Video only / Video + audio (MP4/MKV): picks best quality or the selected table code.\n"
            "• Audio only: saves WAV, MP3, M4A or FLAC (optional cover art and .srt subtitles).\n"
            "• Trim section: enter start and end times (e.g. 00:30 to 01:15) to download just that clip.\n"
            "• PNG photo: downloads and converts an HTTP/HTTPS image to PNG (ready for After Effects)."
        ),
        "guia_secao_fila_txt": "Queue and .txt import",
        "guia_fila_txt_texto": (
            "Use 'Import .txt' or 'Paste list' to add multiple links at once.\n"
            "Lines starting with # are ignored. Example:\n"
            "  # My clips\n"
            "  https://youtu.be/VIDEO_1\n"
            "  https://vimeo.com/123456789\n"
            "Pending items are automatically saved when you close the app."
        ),
        "guia_secao_prores": "ProRes 422 LT conversion (After Effects)",
        "guia_prores_texto": (
            "Check 'Convert ProRes 422 LT (AE)' to output .mov ProRes 422 LT (10-bit 4:2:2) "
            "with lossless 24-bit PCM audio.\n"
            "Requires ffmpeg/ffprobe. If conversion fails, the original file is kept."
        ),
        "guia_erro_403_tit": "Error 403 Forbidden (Vimeo / embedded videos)",
        "guia_erro_403_txt": (
            "Cause: the server blocked direct access.\n"
            "What to do: paste the page URL where the video is embedded into 'Referer (optional)' "
            "(e.g. https://course-site.com). Enable 'Cookies' if private."
        ),
        "guia_erro_bot_tit": "Sign in to confirm you're not a bot (YouTube)",
        "guia_erro_bot_txt": (
            "Cause: YouTube anti-bot check.\n"
            "What to do: click 'Update yt-dlp', disable VPN if active, or sign in via Gear > Sign in "
            "(cookies.txt or Firefox also work)."
        ),
        "guia_erro_dpapi_tit": "DPAPI / Failed to decrypt cookies",
        "guia_erro_dpapi_txt": (
            "Cause: Windows blocks reading Chrome, Brave and Edge cookies.\n"
            "What to do: uncheck 'Cookies' for public videos. For private ones, use embedded sign-in, "
            "Firefox or a cookies.txt file."
        ),
        "guia_erro_formato_tit": "Requested format is not available / extractor error",
        "guia_erro_formato_txt": (
            "Cause: the site changed or the chosen format code is gone.\n"
            "What to do: click 'Update yt-dlp' and refresh formats with F5."
        ),
        "guia_erro_ffmpeg_tit": "ffmpeg or ffprobe not found",
        "guia_erro_ffmpeg_txt": (
            "Cause: trimming, merging video + audio, audio conversion and ProRes require ffmpeg.\n"
            "What to do: use the official Baixador_Setup.exe installer or run: winget install Gyan.FFmpeg."
        ),
        "guia_erro_rede_tit": "Timeout / connection error",
        "guia_erro_rede_txt": (
            "Cause: unstable internet or temporary server block.\n"
            "What to do: check your connection, wait a few seconds, and double-click the queue item to retry."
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
        "chk_prores": "Convertir ProRes 422 LT (AE)",
        "chk_log": "Mostrar registro",
        "lbl_origem_cookies": "Origen de cookies:",
        "lbl_fallback_cookies": "Alternativa automática si falla",
        "lbl_dica_tabela": "Doble clic selecciona · Verde: audio",
        "lbl_formato_audio": "Formato de audio:",
        "chk_legendas": "Subtítulos (.srt)",
        "chk_capa": "Portada incrustada",
        "chk_capa_sem_wav": "Portada incrustada (no disponible en WAV)",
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
        "guia_subtitulo": "Paso a paso simple, atajos y consejos",
        "guia_secao_passos": "Paso a paso rápido",
        "guia_passos_texto": (
            "1. Pega el enlace del video, playlist o foto en el campo de URL.\n"
            "2. Elige el modo (solo video, solo audio, video + audio, recorte o foto PNG).\n"
            "3. (Opcional) Haz doble clic en la tabla para elegir una calidad específica.\n"
            "4. Pulsa 'Añadir a la cola' y luego 'Iniciar cola'."
        ),
        "guia_secao_atalhos": "Atajos de teclado y ratón",
        "guia_atalhos_texto": (
            "• Doble clic (formatos): selecciona video o audio.\n"
            "• Doble clic (cola): reintenta un elemento con error o cancelado.\n"
            "• F5: recarga los formatos del enlace actual.\n"
            "• Ctrl+Enter: añade a la cola (o la inicia si la URL está vacía).\n"
            "• Supr: elimina el elemento seleccionado."
        ),
        "guia_secao_tabela": "Colores de la tabla",
        "guia_tabela_texto": (
            "• Verde: pista solo de audio.\n"
            "• Blanco: pista de video (o video + audio).\n"
            "• Si no eliges códigos, la app descarga la mejor calidad automáticamente."
        ),
        "guia_secao_login": "Inicio de sesión y Cookies",
        "guia_login_texto": (
            "• Abre el engranaje > Iniciar sesión para YouTube, Vimeo, TikTok, Instagram, "
            "X / Twitter u otro sitio. Cierra la ventana al terminar para guardar.\n"
            "• En 'Origen de cookies', deja Automático para que la app intente sola si hace falta."
        ),
        "guia_secao_referer": "Campo Referer (solo para Vimeo 403)",
        "guia_referer_texto": (
            "• Puedes dejarlo vacío casi siempre.\n"
            "• Rellénalo solo si un video incrustado (Vimeo) da error 403 aun con sesión iniciada."
        ),
        "guia_secao_dicas": "Consejos útiles",
        "guia_dicas_texto": (
            "• Activa 'Convertir ProRes 422 LT (AE)' para editar en After Effects.\n"
            "• Usa 'Importar .txt' o 'Pegar lista' para varios enlaces a la vez.\n"
            "• La cola pendiente se guarda automáticamente al cerrar.\n"
            "• Ajusta 'Simultáneos' (1 a 8) para descargar varios archivos."
        ),
        "menu_tema_claro": "Tema claro",
        "menu_tema_escuro": "Tema oscuro",
        "aviso_ytdlp_desatualizado": "yt-dlp desactualizado ({local} → {remota}). Actualiza para evitar errores.",
        "aviso_app_desatualizado": "Nueva versión de Baixador disponible: v{remota} (actual: v{local}).",
        "btn_baixar_atualizacao": "Descargar actualización",
        "btn_baixando_atualizacao": "Descargando... {pct}%",
        "update_app_pronto_titulo": "Actualización lista",
        "update_app_pronto_msg": "El instalador de v{versao} se descargó correctamente.\n\n¿Cerrar Baixador e iniciar la instalación ahora?",
        "update_app_erro_titulo": "Error al descargar",
        "update_app_erro_msg": "No se pudo descargar el instalador automáticamente:\n{erro}\n\n¿Abrir la página de Releases en el navegador?",
        "btn_ignorar": "Ahora no",
        "erro_subtitulo": "Puedes copiar el texto completo abajo para compartir o analizar el error:",
        "erro_dica_ytdlp": "Este error suele ocurrir cuando un sitio cambia. Actualizar yt-dlp suele resolverlo.",
        "erro_copiar": "Copiar error",
        "erro_copiado": "✓ ¡Copiado!",
        "guia_aba_uso": "Guía de uso",
        "guia_aba_erros": "Errores comunes",
        "guia_secao_urls": "URLs y playlists",
        "guia_urls_texto": (
            "Pega el enlace en el campo de URL (o arrástralo a la ventana).\n"
            "Ejemplo: https://www.youtube.com/watch?v=dQw4w9WgXcQ\n"
            "Las playlists se detectan solas y se añaden enteras a la cola."
        ),
        "guia_secao_modos": "Modos de descarga",
        "guia_modos_texto": (
            "• Video sin audio / Video + audio (MP4/MKV): mejor calidad o código de la tabla.\n"
            "• Solo audio: guarda WAV, MP3, M4A o FLAC (portada y subtítulos .srt opcionales).\n"
            "• Recortar sección: indica inicio y fin (ej.: 00:30 a 01:15) para bajar solo ese fragmento.\n"
            "• Foto PNG: descarga y convierte imágenes HTTP/HTTPS a PNG (ideal para After Effects)."
        ),
        "guia_secao_fila_txt": "Cola e importación .txt",
        "guia_fila_txt_texto": (
            "Usa 'Importar .txt' o 'Pegar lista' para varios enlaces a la vez.\n"
            "Las líneas que empiezan con # se ignoran. Ejemplo:\n"
            "  # Mis clips\n"
            "  https://youtu.be/VIDEO_1\n"
            "  https://vimeo.com/123456789\n"
            "La cola pendiente se guarda automáticamente al cerrar."
        ),
        "guia_secao_prores": "Conversión a ProRes 422 LT (After Effects)",
        "guia_prores_texto": (
            "Marca 'Convertir ProRes 422 LT (AE)' para generar .mov ProRes 422 LT (10-bit 4:2:2) "
            "con audio PCM 24-bit sin pérdidas.\n"
            "Requiere ffmpeg/ffprobe. Si falla, se conserva el archivo original."
        ),
        "guia_erro_403_tit": "Error 403 Forbidden (Vimeo / videos incrustados)",
        "guia_erro_403_txt": (
            "Causa: el servidor bloqueó el acceso directo.\n"
            "Qué hacer: pega la página donde está incrustado el video en 'Referer (opcional)' "
            "(ej.: https://sitio-curso.com). Activa 'Cookies' si es privado."
        ),
        "guia_erro_bot_tit": "Sign in to confirm you're not a bot (YouTube)",
        "guia_erro_bot_txt": (
            "Causa: verificación anti-bot de YouTube.\n"
            "Qué hacer: pulsa 'Actualizar yt-dlp', apaga la VPN o inicia sesión en Engranaje > Iniciar sesión."
        ),
        "guia_erro_dpapi_tit": "DPAPI / Failed to decrypt cookies",
        "guia_erro_dpapi_txt": (
            "Causa: Windows bloquea las cookies de Chrome, Brave y Edge.\n"
            "Qué hacer: desmarca 'Cookies' en videos públicos. En privados, usa inicio integrado, Firefox o cookies.txt."
        ),
        "guia_erro_formato_tit": "Requested format is not available / error de extracción",
        "guia_erro_formato_txt": (
            "Causa: el sitio cambió o el código elegido ya no existe.\n"
            "Qué hacer: pulsa 'Actualizar yt-dlp' y recarga formatos con F5."
        ),
        "guia_erro_ffmpeg_tit": "ffmpeg o ffprobe no encontrado",
        "guia_erro_ffmpeg_txt": (
            "Causa: recortes, unión, conversión de audio y ProRes necesitan ffmpeg.\n"
            "Qué hacer: usa Baixador_Setup.exe o ejecuta: winget install Gyan.FFmpeg."
        ),
        "guia_erro_rede_tit": "Timeout / error de conexión",
        "guia_erro_rede_txt": (
            "Causa: internet inestable o bloqueo temporal.\n"
            "Qué hacer: revisa tu conexión y haz doble clic en el elemento para reintentar."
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
        "chk_prores": "Convertir ProRes 422 LT (AE)",
        "chk_log": "Afficher le journal",
        "lbl_origem_cookies": "Source des cookies :",
        "lbl_fallback_cookies": "Secours automatique en cas d'échec",
        "lbl_dica_tabela": "Double-clic sélectionne · Vert : audio",
        "lbl_formato_audio": "Format audio :",
        "chk_legendas": "Sous-titres (.srt)",
        "chk_capa": "Pochette intégrée",
        "chk_capa_sem_wav": "Pochette intégrée (indisponible en WAV)",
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
        "guia_subtitulo": "Guide simple, raccourcis et astuces",
        "guia_secao_passos": "Guide rapide",
        "guia_passos_texto": (
            "1. Collez le lien de la vidéo, playlist ou photo dans le champ URL.\n"
            "2. Choisissez le mode (vidéo seule, audio seul, vidéo + audio, extrait ou PNG).\n"
            "3. (Optionnel) Double-cliquez sur une ligne pour choisir la qualité.\n"
            "4. Cliquez sur 'Ajouter à la file' puis 'Démarrer'."
        ),
        "guia_secao_atalhos": "Raccourcis clavier et souris",
        "guia_atalhos_texto": (
            "• Double-clic (formats) : sélectionne la vidéo ou l'audio.\n"
            "• Double-clic (file) : réessaie un élément en erreur ou annulé.\n"
            "• F5 : actualise les formats du lien actuel.\n"
            "• Ctrl+Entrée : ajoute à la file (ou démarre si l'URL est vide).\n"
            "• Suppr : retire l'élément sélectionné."
        ),
        "guia_secao_tabela": "Couleurs du tableau",
        "guia_tabela_texto": (
            "• Vert : piste audio uniquement.\n"
            "• Blanc : piste vidéo (ou vidéo + audio).\n"
            "• Sans code choisi, l'application sélectionne la meilleure qualité."
        ),
        "guia_secao_login": "Connexion et Cookies",
        "guia_login_texto": (
            "• Ouvrez Engrenage > Connexion pour YouTube, Vimeo, TikTok, Instagram, "
            "X / Twitter ou un autre site. Fermez la fenêtre pour enregistrer.\n"
            "• Laissez 'Source des cookies' sur Automatique pour un essai automatique."
        ),
        "guia_secao_referer": "Champ Referer (Vimeo 403 uniquement)",
        "guia_referer_texto": (
            "• Laissez vide dans la plupart des cas.\n"
            "• À remplir seulement si une vidéo intégrée (Vimeo) renvoie une erreur 403 même connecté."
        ),
        "guia_secao_dicas": "Astuces utiles",
        "guia_dicas_texto": (
            "• Activez 'Convertir ProRes 422 LT (AE)' pour monter dans After Effects.\n"
            "• Utilisez 'Importer .txt' ou 'Coller liste' pour plusieurs liens.\n"
            "• La file d'attente est sauvegardée automatiquement.\n"
            "• Réglez 'Parallèles' (1 à 8) pour plusieurs téléchargements simultanés."
        ),
        "menu_tema_claro": "Thème clair",
        "menu_tema_escuro": "Thème sombre",
        "aviso_ytdlp_desatualizado": "yt-dlp obsolète ({local} → {remota}). Mettez à jour pour éviter les erreurs.",
        "aviso_app_desatualizado": "Nouvelle version de Baixador disponible : v{remota} (actuelle : v{local}).",
        "btn_baixar_atualizacao": "Télécharger la mise à jour",
        "btn_baixando_atualizacao": "Téléchargement... {pct}%",
        "update_app_pronto_titulo": "Mise à jour prête",
        "update_app_pronto_msg": "L'installateur v{versao} a été téléchargé en toute sécurité.\n\nFermer Baixador et lancer l'installation maintenant ?",
        "update_app_erro_titulo": "Échec du téléchargement",
        "update_app_erro_msg": "Impossible de télécharger l'installateur automatiquement :\n{erro}\n\nOuvrir la page Releases dans le navigateur ?",
        "btn_ignorar": "Plus tard",
        "erro_subtitulo": "Vous pouvez copier le texte complet ci-dessous pour partager ou analyser l'erreur :",
        "erro_dica_ytdlp": "Cette erreur arrive souvent lorsqu'un site change. Mettre à jour yt-dlp la corrige généralement.",
        "erro_copiar": "Copier l'erreur",
        "erro_copiado": "✓ Copié !",
        "guia_aba_uso": "Guide d'utilisation",
        "guia_aba_erros": "Erreurs fréquentes",
        "guia_secao_urls": "URL et playlists",
        "guia_urls_texto": (
            "Collez le lien dans le champ URL (ou glissez-déposez dans la fenêtre).\n"
            "Exemple : https://www.youtube.com/watch?v=dQw4w9WgXcQ\n"
            "Les playlists sont détectées automatiquement et ajoutables en entier."
        ),
        "guia_secao_modos": "Modes de téléchargement",
        "guia_modos_texto": (
            "• Vidéo seule / Vidéo + audio (MP4/MKV) : meilleure qualité ou code du tableau.\n"
            "• Audio seul : enregistre WAV, MP3, M4A ou FLAC (pochette et .srt optionnels).\n"
            "• Couper un extrait : indiquez début et fin (ex. 00:30 à 01:15).\n"
            "• Photo PNG : convertit une image HTTP/HTTPS en PNG (pour After Effects)."
        ),
        "guia_secao_fila_txt": "File et import .txt",
        "guia_fila_txt_texto": (
            "Utilisez 'Importer .txt' ou 'Coller liste' pour plusieurs liens.\n"
            "Les lignes commençant par # sont ignorées. Exemple :\n"
            "  # Mes clips\n"
            "  https://youtu.be/VIDEO_1\n"
            "  https://vimeo.com/123456789\n"
            "La file en attente est sauvegardée automatiquement."
        ),
        "guia_secao_prores": "Conversion ProRes 422 LT (After Effects)",
        "guia_prores_texto": (
            "Cochez 'Convertir ProRes 422 LT (AE)' pour exporter en .mov ProRes 422 LT (10-bit 4:2:2) "
            "avec audio PCM 24-bit sans perte.\n"
            "Nécessite ffmpeg/ffprobe. En cas d'échec, le fichier original est conservé."
        ),
        "guia_erro_403_tit": "Erreur 403 Forbidden (Vimeo / vidéos intégrées)",
        "guia_erro_403_txt": (
            "Cause : accès direct bloqué par le serveur.\n"
            "Solution : collez la page intégrant la vidéo dans 'Referer (optionnel)' "
            "(ex. https://site-cours.com). Activez 'Cookies' si privée."
        ),
        "guia_erro_bot_tit": "Sign in to confirm you're not a bot (YouTube)",
        "guia_erro_bot_txt": (
            "Cause : vérification anti-robot de YouTube.\n"
            "Solution : cliquez sur 'Mettre à jour yt-dlp', coupez le VPN ou connectez-vous via Engrenage > Connexion."
        ),
        "guia_erro_dpapi_tit": "DPAPI / Failed to decrypt cookies",
        "guia_erro_dpapi_txt": (
            "Cause : Windows bloque les cookies Chrome, Brave et Edge.\n"
            "Solution : décochez 'Cookies' pour les vidéos publiques. Pour les privées, utilisez la connexion intégrée, Firefox ou cookies.txt."
        ),
        "guia_erro_formato_tit": "Requested format is not available / erreur d'extracteur",
        "guia_erro_formato_txt": (
            "Cause : le site a changé ou le code n'existe plus.\n"
            "Solution : cliquez sur 'Mettre à jour yt-dlp' puis rechargez avec F5."
        ),
        "guia_erro_ffmpeg_tit": "ffmpeg ou ffprobe introuvable",
        "guia_erro_ffmpeg_txt": (
            "Cause : découpe, fusion, conversion audio et ProRes nécessitent ffmpeg.\n"
            "Solution : utilisez Baixador_Setup.exe ou exécutez : winget install Gyan.FFmpeg."
        ),
        "guia_erro_rede_tit": "Délai dépassé / erreur de connexion",
        "guia_erro_rede_txt": (
            "Cause : réseau instable ou blocage temporaire.\n"
            "Solution : vérifiez votre connexion et double-cliquez sur l'élément pour réessayer."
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
        "chk_prores": "ProRes 422 LT konvertieren (AE)",
        "chk_log": "Protokoll zeigen",
        "lbl_origem_cookies": "Cookie-Quelle:",
        "lbl_fallback_cookies": "Automatischer Fallback bei Fehler",
        "lbl_dica_tabela": "Doppelklick wählt · Grün: Audio",
        "lbl_formato_audio": "Audioformat:",
        "chk_legendas": "Untertitel (.srt)",
        "chk_capa": "Cover einbetten",
        "chk_capa_sem_wav": "Cover einbetten (für WAV nicht verfügbar)",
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
        "guia_subtitulo": "Einfache Schritt-für-Schritt-Anleitung & Kürzel",
        "guia_secao_passos": "Schnellstart",
        "guia_passos_texto": (
            "1. Füge den Link zum Video, zur Playlist oder zum Foto ein.\n"
            "2. Wähle den Modus (nur Video, nur Audio, Video + Audio, Schnitt oder PNG).\n"
            "3. (Optional) Doppelklicke auf eine Zeile, um eine Qualität zu wählen.\n"
            "4. Klicke auf 'Zur Warteschlange' und dann auf 'Starten'."
        ),
        "guia_secao_atalhos": "Tastatur- und Mauskürzel",
        "guia_atalhos_texto": (
            "• Doppelklick (Formate): wählt Video oder Audio.\n"
            "• Doppelklick (Warteschlange): startet fehlerhafte Einträge neu.\n"
            "• F5: lädt Formate des aktuellen Links neu.\n"
            "• Strg+Enter: fügt hinzu (oder startet bei leerem URL-Feld).\n"
            "• Entf: entfernt den ausgewählten Eintrag."
        ),
        "guia_secao_tabela": "Tabellenfarben",
        "guia_tabela_texto": (
            "• Grün: reine Audiospur.\n"
            "• Weiß: Videospur (oder Video + Audio).\n"
            "• Ohne Auswahl nutzt die App automatisch die beste Qualität."
        ),
        "guia_secao_login": "Login & Cookies",
        "guia_login_texto": (
            "• Über Zahnrad > Anmelden kannst du dich bei YouTube, Vimeo, TikTok, "
            "Instagram, X / Twitter oder einer anderen Seite anmelden. Fenster danach schließen.\n"
            "• Lasse 'Cookie-Quelle' auf Automatisch für automatischen Fallback."
        ),
        "guia_secao_referer": "Referer-Feld (nur für Vimeo 403)",
        "guia_referer_texto": (
            "• Meistens einfach leer lassen.\n"
            "• Nur ausfüllen, wenn ein eingebettetes Vimeo-Video trotz Login Fehler 403 meldet."
        ),
        "guia_secao_dicas": "Nützliche Tipps",
        "guia_dicas_texto": (
            "• Aktiviere 'ProRes 422 LT konvertieren (AE)' für After Effects.\n"
            "• Nutze '.txt importieren' oder 'Liste einfügen' für mehrere Links.\n"
            "• Offene Einträge werden beim Schließen automatisch gespeichert.\n"
            "• Mit 'Parallel' (1–8) lädst du mehrere Dateien gleichzeitig."
        ),
        "menu_tema_claro": "Helles Design",
        "menu_tema_escuro": "Dunkles Design",
        "aviso_ytdlp_desatualizado": "yt-dlp ist veraltet ({local} → {remota}). Bitte aktualisieren, um Fehler zu vermeiden.",
        "aviso_app_desatualizado": "Neue Baixador-Version verfügbar: v{remota} (aktuell: v{local}).",
        "btn_baixar_atualizacao": "Update herunterladen",
        "btn_baixando_atualizacao": "Herunterladen... {pct}%",
        "update_app_pronto_titulo": "Update bereit",
        "update_app_pronto_msg": "Der Installer für v{versao} wurde sicher heruntergeladen.\n\nBaixador schließen und Installation jetzt starten?",
        "update_app_erro_titulo": "Download fehlgeschlagen",
        "update_app_erro_msg": "Der Installer konnte nicht automatisch heruntergeladen werden:\n{erro}\n\nReleases-Seite im Browser öffnen?",
        "btn_ignorar": "Später",
        "erro_subtitulo": "Du kannst den vollständigen Text unten kopieren, um den Fehler zu teilen oder zu prüfen:",
        "erro_dica_ytdlp": "Dieser Fehler tritt oft nach Seitenänderungen auf. Ein yt-dlp-Update behebt ihn meist.",
        "erro_copiar": "Fehler kopieren",
        "erro_copiado": "✓ Kopiert!",
        "guia_aba_uso": "Anleitung",
        "guia_aba_erros": "Häufige Fehler",
        "guia_secao_urls": "URLs & Playlists",
        "guia_urls_texto": (
            "Füge den Link in das URL-Feld ein (oder ziehe ihn ins Fenster).\n"
            "Beispiel: https://www.youtube.com/watch?v=dQw4w9WgXcQ\n"
            "Playlists werden automatisch erkannt und lassen sich komplett hinzufügen."
        ),
        "guia_secao_modos": "Download-Modi",
        "guia_modos_texto": (
            "• Nur Video / Video + Audio (MP4/MKV): beste Qualität oder Code aus der Tabelle.\n"
            "• Nur Audio: WAV, MP3, M4A oder FLAC (Cover und .srt-Untertitel optional).\n"
            "• Abschnitt schneiden: Start und Ende angeben (z. B. 00:30 bis 01:15).\n"
            "• PNG-Bild: lädt HTTP/HTTPS-Bilder als PNG (für After Effects)."
        ),
        "guia_secao_fila_txt": "Warteschlange & .txt-Import",
        "guia_fila_txt_texto": (
            "Nutze '.txt importieren' oder 'Liste einfügen' für mehrere Links.\n"
            "Zeilen mit # werden ignoriert. Beispiel:\n"
            "  # Meine Clips\n"
            "  https://youtu.be/VIDEO_1\n"
            "  https://vimeo.com/123456789\n"
            "Offene Einträge bleiben beim Schließen automatisch erhalten."
        ),
        "guia_secao_prores": "ProRes 422 LT-Konvertierung (After Effects)",
        "guia_prores_texto": (
            "Aktiviere 'ProRes 422 LT konvertieren (AE)' für .mov ProRes 422 LT (10-Bit 4:2:2) "
            "mit verlustfreiem 24-Bit-PCM-Audio.\n"
            "Erfordert ffmpeg/ffprobe. Bei Fehlern bleibt das Original erhalten."
        ),
        "guia_erro_403_tit": "Fehler 403 Forbidden (Vimeo / eingebettete Videos)",
        "guia_erro_403_txt": (
            "Ursache: direkter Zugriff wurde vom Server blockiert.\n"
            "Lösung: Seite mit dem eingebetteten Video in 'Referer (optional)' einfügen "
            "(z. B. https://kurs-seite.de). Bei privaten Videos 'Cookies' aktivieren."
        ),
        "guia_erro_bot_tit": "Sign in to confirm you're not a bot (YouTube)",
        "guia_erro_bot_txt": (
            "Ursache: Anti-Bot-Prüfung von YouTube.\n"
            "Lösung: 'yt-dlp aktualisieren' klicken, VPN deaktivieren oder unter Zahnrad > Anmelden einloggen."
        ),
        "guia_erro_dpapi_tit": "DPAPI / Failed to decrypt cookies",
        "guia_erro_dpapi_txt": (
            "Ursache: Windows blockiert Chrome-, Brave- und Edge-Cookies.\n"
            "Lösung: bei öffentlichen Videos 'Cookies' abwählen. Sonst integrierten Login, Firefox oder cookies.txt nutzen."
        ),
        "guia_erro_formato_tit": "Requested format is not available / Extraktor-Fehler",
        "guia_erro_formato_txt": (
            "Ursache: die Seite wurde geändert oder der Code existiert nicht mehr.\n"
            "Lösung: 'yt-dlp aktualisieren' klicken und Formate mit F5 neu laden."
        ),
        "guia_erro_ffmpeg_tit": "ffmpeg oder ffprobe nicht gefunden",
        "guia_erro_ffmpeg_txt": (
            "Ursache: Schnitt, Zusammenführen, Audiokonvertierung und ProRes benötigen ffmpeg.\n"
            "Lösung: Baixador_Setup.exe verwenden oder ausführen: winget install Gyan.FFmpeg."
        ),
        "guia_erro_rede_tit": "Zeitüberschreitung / Verbindungsfehler",
        "guia_erro_rede_txt": (
            "Ursache: instabile Internetverbindung oder vorübergehende Sperre.\n"
            "Lösung: Verbindung prüfen und den Eintrag per Doppelklick erneut starten."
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
