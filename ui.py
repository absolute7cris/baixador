"""Orquestrador principal da interface gráfica do Baixador."""

import base64
import ctypes
import os
import queue
import re
import subprocess
import sys
import threading
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk

try:
    from tkinterdnd2 import DND_FILES, DND_TEXT
    TEM_TKDND = True
except ImportError:
    DND_FILES = None
    DND_TEXT = None
    TEM_TKDND = False

from auth_browser import (
    SITES_LOGIN,
    TEM_WEBVIEW,
    detectar_status_login_todos,
    limpar_sessao_login,
    remover_cookies_sites,
    tem_sessao_salva,
)
from config import (
    ARQUIVO_COOKIE,
    FORMATOS_AUDIO,
    FORMATO_AUDIO_ORIGINAL,
    FORMATO_VIDEO_AUDIO_ORIGINAL,
    PASTA_SAIDA,
    PASTA_SCRIPT,
    URL_APP_RELEASES_PAGE,
    VERSAO_APP,
    carregar_config,
    localizar_recurso_embutido,
    obter_aria2c,
    obter_argumentos_base,
    resolver_arquivo_cookie,
    salvar_config,
    tem_ffmpeg,
    tem_ffprobe,
)
from downloader import (
    atualizar_componentes_silencioso,
    atualizar_ytdlp_manual,
    baixar_instalador_app,
    limpar_cache_cookie_ok,
    notificar_atualizacao_app_em_segundo_plano,
    notificar_ytdlp_desatualizado_em_segundo_plano,
)
from i18n import (
    IDIOMAS,
    codigo_por_rotulo,
    definir_idioma,
    normalizar_idioma,
    obter_idioma,
    rotulo_idioma,
    t,
)
from ui_dialogos import DialogosMixin
from ui_fila import FilaMixin
from ui_formatos import FormatosMixin
from ui_tema import (
    BotaoAcao,
    BotaoEngrenagem,
    FAMILIA_FONTE,
    FAMILIA_MONO,
    PALETA,
    PIL_DISPONIVEL,
    TemaMixin,
    aplicar_paleta,
    normalizar_tema,
    obter_tema_atual,
)
from utils import (
    OPCOES_ORIGEM_COOKIES,
    abrir_no_sistema,
    analisar_url,
    arquivo_cookie_valido,
    classificar_formato_tabela,
    detectar_navegadores_cookies,
    detectar_plataforma,
    eh_formato_audio_separado,
    extrair_pngs_ico,
    item_requer_ffmpeg,
    mensagem_erro_amigavel,
    normalizar_formato_audio,
    normalizar_referer,
    normalizar_tempo,
    parse_lista_urls,
    rotulo_origem_cookies,
    tempo_para_segundos,
)

__all__ = [
    "BaixadorApp",
    "BotaoAcao",
    "FAMILIA_FONTE",
    "FAMILIA_MONO",
    "PALETA",
    "PIL_DISPONIVEL",
    "TEM_TKDND",
]


class BaixadorApp(TemaMixin, FormatosMixin, FilaMixin, DialogosMixin):
    """Janela principal do Baixador coordenando os módulos de tema, formatos, fila e diálogos."""

    def __init__(self, janela):
        self.janela = janela
        self.janela.title("Baixador")
        largura_tela = max(920, self.janela.winfo_screenwidth())
        altura_tela = max(640, self.janela.winfo_screenheight())
        # Ajusta bem tanto em 1366x768 quanto em 1920x1080 sem cortar a barra inferior
        largura_ini = min(1140, max(920, int(largura_tela * 0.78)))
        altura_ini = min(880, max(690, altura_tela - 56))
        pos_x = max(0, (largura_tela - largura_ini) // 2)
        pos_y = max(0, (altura_tela - altura_ini - 30) // 2)
        self.janela.geometry(f"{largura_ini}x{altura_ini}+{pos_x}+{pos_y}")
        self.janela.minsize(900, 680)
        self._icones_app = []
        self._hicons_win32 = []
        self._caminho_ico = localizar_recurso_embutido("icone.ico")
        self._carregar_icone_app()
        if os.name == "nt" and self._caminho_ico.exists():
            self.janela.after(120, lambda: self._aplicar_icone_windows(self.janela))

        self.config_salvo = carregar_config()
        self._tema_ativo = aplicar_paleta(self.config_salvo.get("tema", "claro"))
        idioma_inicial = normalizar_idioma(self.config_salvo.get("idioma", "pt-BR"))
        definir_idioma(idioma_inicial)
        self.idioma_var = tk.StringVar(value=rotulo_idioma(idioma_inicial))
        self._primeira_execucao_concluida = bool(
            self.config_salvo.get("primeira_execucao_concluida", False)
            or self.config_salvo.get("pasta_saida")
        )
        self._cards_secao = []
        self._frames_borda = []
        self._labels_tema = []

        self.itens = []
        self._fila_lock = threading.Lock()
        self._historico_lock = threading.Lock()
        self.processos = []
        self.lock_processo = threading.Lock()
        self.pausado = False
        self.cancelado = False
        self.fila_ativa = False
        self._pausa_contador = 0
        self._fila_evento = threading.Event()
        self._fila_evento.set()
        self.atualizacao_ativa = False
        self._app_update_info = None
        self._baixando_app_update = False
        self._fechando = False
        self._interromper_atualizacao = False
        self._iniciar_apos_atualizacao = False
        self.formatos = []
        pasta_cfg = str(self.config_salvo.get("pasta_saida") or "").strip()
        self.pasta_saida = Path(pasta_cfg) if pasta_cfg else PASTA_SAIDA
        self.consulta_agendada = None
        self.link_formatos = ""
        self._ultima_url_consultada = ""

        try:
            concorrencia_salva = int(self.config_salvo.get("concorrencia", 2))
        except (TypeError, ValueError):
            concorrencia_salva = 2
        self.concorrencia = max(1, min(8, concorrencia_salva))

        self.progresso_item = {}
        self._foto_destinos_reservados = set()
        self._ae_destinos_reservados = set()
        self.ultimo_baixado = None
        self.titulos_por_link = {}

        self.erros_pendentes = []
        self.dialogo_erros_agendado = None

        self._imagem_original = None
        self._fundo_pre_render = None
        self._foto_fundo = None
        self._foto_capa = None
        self._dados_capa_png = None
        self._item_fundo = None
        self._item_capa = None
        self._item_titulo = None
        self._item_detalhes = None
        self._item_sombra = None
        self._item_borda = None
        self._item_miolo = None
        self._resize_agendado = None

        self.mensagens = queue.Queue()

        self.url_preenchido_auto = ""
        self.lista_texto_ativa = None
        self.links_pendentes = []
        self.ignorar_clipboard_uma_vez = False

        self.monitorar_clipboard = tk.BooleanVar(
            value=self.config_salvo.get("monitorar_clipboard", False)
        )
        self.cookies = tk.BooleanVar(value=self.config_salvo.get("cookies", False))
        codigos_cookies_validos = {cod for cod, _ in OPCOES_ORIGEM_COOKIES}
        origem_salva = str(
            self.config_salvo.get("origem_cookies", "auto") or "auto"
        ).strip().lower()
        if origem_salva not in codigos_cookies_validos:
            origem_salva = "auto"
        self.origem_cookies = tk.StringVar(value=origem_salva)
        self._origem_cookies_ativa = origem_salva
        self._cookies_auto_por_link = {}
        self._navegadores_detectados = detectar_navegadores_cookies()
        self.registro_visivel = tk.BooleanVar(
            value=self.config_salvo.get("registro_visivel", False)
        )
        self._usar_archive_ativo = False
        self.mostrar_todos_formatos = tk.BooleanVar(
            value=self.config_salvo.get("mostrar_todos_formatos", False)
        )
        self.converter_para_ae_var = tk.BooleanVar(
            value=self.config_salvo.get("converter_para_ae", False)
        )
        self.audio_formato_var = tk.StringVar(
            value=normalizar_formato_audio(
                self.config_salvo.get("audio_formato", "wav")
            ).upper()
        )
        self.legendas_var = tk.BooleanVar(
            value=bool(self.config_salvo.get("legendas", False))
        )
        self.embutir_capa_var = tk.BooleanVar(
            value=bool(self.config_salvo.get("embutir_capa", False))
        )
        self.login_ativo = False
        self._proc_login = None
        self.paralelo_var = tk.IntVar(value=self.concorrencia)
        self.progresso = tk.DoubleVar(value=0)
        self.status = tk.StringVar(value=t("status_pronto"))
        self.pasta_label_var = tk.StringVar(
            value=t("pasta_label", pasta=self.pasta_saida)
        )

        self.info_titulo_var = tk.StringVar(value="Nenhum vídeo carregado")
        self.info_detalhes_var = tk.StringVar(
            value="Cole uma URL para ver as informações"
        )

        self.aplicar_tema()
        self.criar_interface()
        self.aplicar_idioma_ui()
        self.atualizar_botao_login()
        self.atualizar_estado_modo()
        self.alternar_registro()
        self.ocultar_card_info()
        self.restaurar_fila_salva()
        self.janela.protocol("WM_DELETE_WINDOW", self.ao_fechar)

        threading.Thread(target=obter_argumentos_base, daemon=True).start()
        self.janela.after(100, self.ler_mensagens)
        self.janela.after(1000, self.verificar_clipboard)
        self.janela.after(2200, self.verificar_versao_ytdlp_em_segundo_plano)
        self.janela.after(2800, self.verificar_atualizacao_app_em_segundo_plano)
        self.janela.after(3500, self.verificar_atualizacoes_em_segundo_plano)
        if not self._primeira_execucao_concluida:
            self.janela.after(350, self._boas_vindas_primeira_execucao)

        _, aria2c_ok = obter_aria2c()
        if aria2c_ok:
            self.registrar(
                "Aceleração de download: aria2c ativo (até 16 conexões por arquivo)."
            )
        else:
            self.registrar(
                "Aceleração: aria2c não encontrado; usando múltiplas conexões nativas do yt-dlp."
            )
        if not tem_ffmpeg():
            self.registrar(
                "AVISO: ffmpeg não encontrado. Cortes, merge, WAV e conversão para AE dependem dele."
            )
        elif not tem_ffprobe():
            self.registrar(
                "AVISO: ffprobe não encontrado. A conversão para After Effects não poderá identificar codecs."
            )
        if not PIL_DISPONIVEL:
            self.registrar(
                "AVISO: Pillow não está instalado; miniatura simplificada (sem fundo desfocado) e Foto PNG desativada. Instale com: pip install pillow"
            )
        self.registrar(
            "Arrastar e soltar URLs ativo."
            if TEM_TKDND
            else "Arrastar e soltar desativado (opcional: pip install tkinterdnd2)."
        )

    def _carregar_icone_app(self):
        carregados = []
        if self._caminho_ico.exists():
            for blob_png in extrair_pngs_ico(self._caminho_ico):
                try:
                    foto = tk.PhotoImage(data=base64.b64encode(blob_png).decode("ascii"))
                    carregados.append(foto)
                except tk.TclError:
                    continue
        if carregados:
            self._icones_app = carregados
            self.icone = carregados[0]
            try:
                self.janela.iconphoto(True, *self._icones_app)
            except tk.TclError:
                pass
        else:
            self.icone = self.criar_icone_download()
            self._icones_app = [self.icone]
            try:
                self.janela.iconphoto(True, self.icone)
            except tk.TclError:
                pass
        if os.name == "nt" and self._caminho_ico.exists():
            try:
                self.janela.wm_iconbitmap(str(self._caminho_ico))
            except tk.TclError:
                pass

    def _aplicar_icone_windows(self, janela):
        if os.name != "nt" or not self._caminho_ico.exists():
            return
        try:
            janela.update_idletasks()
            user32 = ctypes.windll.user32
            user32.GetParent.argtypes = [ctypes.c_void_p]
            user32.GetParent.restype = ctypes.c_void_p
            user32.LoadImageW.argtypes = [
                ctypes.c_void_p,
                ctypes.c_wchar_p,
                ctypes.c_uint,
                ctypes.c_int,
                ctypes.c_int,
                ctypes.c_uint,
            ]
            user32.LoadImageW.restype = ctypes.c_void_p
            user32.SendMessageW.argtypes = [
                ctypes.c_void_p,
                ctypes.c_uint,
                ctypes.c_void_p,
                ctypes.c_void_p,
            ]
            user32.SendMessageW.restype = ctypes.c_void_p

            hwnd_cliente = janela.winfo_id()
            hwnd = user32.GetParent(hwnd_cliente) or hwnd_cliente
            if not hwnd:
                return
            caminho_str = str(self._caminho_ico)
            if not self._hicons_win32:
                # IMAGE_ICON=1, LR_LOADFROMFILE=0x0010
                cx_sm = user32.GetSystemMetrics(49) or 16
                cy_sm = user32.GetSystemMetrics(50) or 16
                cx_lg = user32.GetSystemMetrics(11) or 32
                cy_lg = user32.GetSystemMetrics(12) or 32
                h_small = user32.LoadImageW(None, caminho_str, 1, cx_sm, cy_sm, 0x0010)
                h_big = user32.LoadImageW(None, caminho_str, 1, cx_lg, cy_lg, 0x0010)
                self._hicons_win32 = [h_small, h_big]
            h_small, h_big = self._hicons_win32
            # WM_SETICON=0x0080, ICON_SMALL=0, ICON_BIG=1
            if h_small:
                user32.SendMessageW(hwnd, 0x0080, 0, h_small)
            if h_big:
                user32.SendMessageW(hwnd, 0x0080, 1, h_big)
        except Exception:
            pass

    def criar_interface(self):
        # Barra superior fixa estilo aplicativo desktop profissional
        self.barra_topo = tk.Frame(
            self.janela,
            bg=PALETA["card"],
            highlightbackground=PALETA["borda"],
            highlightthickness=0,
        )
        self.barra_topo.pack(side="top", fill="x")
        self.borda_topo = tk.Frame(self.janela, bg=PALETA["borda"], height=1)
        self.borda_topo.pack(side="top", fill="x")
        self._frames_borda.append(self.borda_topo)

        topo_conteudo = ttk.Frame(self.barra_topo, style="Card.TFrame", padding=(18, 10))
        topo_conteudo.pack(fill="x")

        bloco_titulo = ttk.Frame(topo_conteudo, style="Card.TFrame")
        bloco_titulo.pack(side="left")
        self.titulo_topo_label = tk.Label(
            bloco_titulo,
            text="Baixador",
            font=(FAMILIA_FONTE, 13, "bold"),
            bg=PALETA["card"],
            fg=PALETA["texto"],
        )
        self.titulo_topo_label.pack(anchor="w")
        self._labels_tema.append(self.titulo_topo_label)
        ttk.Label(
            bloco_titulo,
            textvariable=self.pasta_label_var,
            style="SubTitle.TLabel",
        ).pack(anchor="w")

        acoes_topo = ttk.Frame(topo_conteudo, style="Card.TFrame")
        acoes_topo.pack(side="right")
        self._botoes_topo = {}
        for idx_btn, (chave, cmd, ico_nome) in enumerate(
            (
                ("btn_historico", self.abrir_historico, "history"),
                ("btn_alterar_pasta", self.escolher_pasta, "folder"),
                ("btn_abrir_pasta", self.abrir_pasta_downloads, "folder-open"),
            )
        ):
            btn = BotaoAcao(
                acoes_topo,
                text=t(chave),
                command=cmd,
                fg_color=PALETA["btn_sec"],
                hover_color=PALETA["btn_sec_hover"],
                active_color=PALETA["btn_sec_active"],
                text_color=PALETA["texto"],
                border_color=PALETA["borda_campo"],
                border_hover_color=PALETA["borda_campo_hover"],
                cor_fundo=PALETA["card"],
                font=(FAMILIA_FONTE, 9),
                height=32,
                radius=6,
                padding_x=20,
                min_width=80,
                icon_name=ico_nome,
                icon_size=15,
            )
            btn.pack(side="left", padx=(0 if idx_btn == 0 else 8, 0))
            self._botoes_topo[chave] = btn
        self.btn_config = BotaoEngrenagem(
            acoes_topo,
            command=self.abrir_menu_config,
            fg_color=PALETA["btn_sec"],
            hover_color=PALETA["btn_sec_hover"],
            active_color=PALETA["btn_sec_active"],
            icon_color=PALETA["texto"],
            icon_hover_color=PALETA["texto"],
            border_color=PALETA["borda_campo"],
            border_hover_color=PALETA["borda_campo_hover"],
            cor_fundo=PALETA["card"],
            size=32,
            radius=6,
            icon_size=16,
            tooltip=t("menu_config_titulo"),
            animar_rotacao=False,
        )
        self.btn_config.pack(side="left", padx=(8, 0))

        # Banner discreto exibido apenas quando o yt-dlp estiver desatualizado
        self.banner_ytdlp = tk.Frame(
            self.janela,
            bg=PALETA["banner_warn_bg"],
            highlightbackground=PALETA["banner_warn_borda"],
            highlightthickness=1,
            padx=14,
            pady=6,
        )
        self._ytdlp_versoes_aviso = ("", "")
        self.lbl_banner_ytdlp = tk.Label(
            self.banner_ytdlp,
            text="",
            font=(FAMILIA_FONTE, 9),
            bg=PALETA["banner_warn_bg"],
            fg=PALETA["banner_warn_fg"],
            anchor="w",
        )
        self.lbl_banner_ytdlp.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.btn_banner_atualizar = BotaoAcao(
            self.banner_ytdlp,
            text=t("btn_atualizar"),
            command=self._atualizar_pelo_banner,
            fg_color=PALETA["primario"],
            hover_color=PALETA["primario_hover"],
            active_color=PALETA["primario_active"],
            cor_fundo=PALETA["banner_warn_bg"],
            font=(FAMILIA_FONTE, 8, "bold"),
            height=28,
            radius=6,
            padding_x=16,
            min_width=105,
            icon_name="refresh-cw",
            icon_size=14,
        )
        self.btn_banner_atualizar.pack(side="left", padx=(0, 6))
        self.btn_banner_fechar = tk.Button(
            self.banner_ytdlp,
            text="✕",
            command=self.banner_ytdlp.pack_forget,
            bg=PALETA["banner_warn_bg"],
            fg=PALETA["banner_warn_fg"],
            activebackground=PALETA["banner_warn_bg"],
            activeforeground=PALETA["banner_warn_fg"],
            bd=0,
            highlightthickness=0,
            cursor="hand2",
            font=(FAMILIA_FONTE, 9, "bold"),
            padx=4,
        )
        self.btn_banner_fechar.pack(side="left")

        # Banner discreto exibido quando há uma nova versão do próprio Baixador
        self.banner_app_update = tk.Frame(
            self.janela,
            bg=PALETA["banner_info_bg"],
            highlightbackground=PALETA["banner_info_borda"],
            highlightthickness=1,
            padx=14,
            pady=6,
        )
        self.lbl_banner_app_update = tk.Label(
            self.banner_app_update,
            text="",
            font=(FAMILIA_FONTE, 9),
            bg=PALETA["banner_info_bg"],
            fg=PALETA["banner_info_fg"],
            anchor="w",
        )
        self.lbl_banner_app_update.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.btn_banner_app_baixar = BotaoAcao(
            self.banner_app_update,
            text=t("btn_baixar_atualizacao"),
            command=self._baixar_app_update_pelo_banner,
            fg_color=PALETA["foco"],
            hover_color=PALETA["foco"],
            active_color=PALETA["foco"],
            cor_fundo=PALETA["banner_info_bg"],
            font=(FAMILIA_FONTE, 8, "bold"),
            height=28,
            radius=6,
            padding_x=16,
            min_width=130,
            icon_name="download",
            icon_size=14,
        )
        self.btn_banner_app_baixar.pack(side="left", padx=(0, 6))
        self.btn_banner_app_fechar = tk.Button(
            self.banner_app_update,
            text="✕",
            command=self.banner_app_update.pack_forget,
            bg=PALETA["banner_info_bg"],
            fg=PALETA["banner_info_fg"],
            activebackground=PALETA["banner_info_bg"],
            activeforeground=PALETA["banner_info_fg"],
            bd=0,
            highlightthickness=0,
            cursor="hand2",
            font=(FAMILIA_FONTE, 9, "bold"),
            padx=4,
        )
        self.btn_banner_app_fechar.pack(side="left")

        # Área principal
        principal = ttk.Frame(self.janela, padding=(16, 10, 16, 12))
        principal.pack(fill="both", expand=True)
        self._frame_principal = principal
        principal.columnconfigure(0, weight=1)
        principal.rowconfigure(1, weight=3, minsize=185)
        principal.rowconfigure(2, weight=2, minsize=145)

        # BLOCO 1: URL + Pré-visualização
        card_url, sec_url = self._criar_secao_card(principal, padx=14, pady=10)
        card_url.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        sec_url.columnconfigure(0, weight=1)

        cab_url = ttk.Frame(sec_url, style="Card.TFrame")
        cab_url.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        self.lbl_url_titulo = ttk.Label(
            cab_url, text=t("lbl_url_titulo"), style="Header.TLabel"
        )
        self.lbl_url_titulo.pack(side="left")
        self.plataforma = ttk.Label(
            cab_url, text=t("lbl_plataforma_aguardando"), style="Info.TLabel"
        )
        self.plataforma.pack(side="right")

        linha_url = ttk.Frame(sec_url, style="Card.TFrame")
        linha_url.grid(row=1, column=0, sticky="ew")
        linha_url.columnconfigure(0, weight=1)

        self.url = ttk.Entry(linha_url)
        self.url.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.url.bind("<Return>", lambda _evento: self.adicionar_fila())
        self.url.bind("<KeyRelease>", self.agendar_formatos)
        self.url.bind(
            "<FocusIn>",
            lambda _e: card_url.configure(highlightbackground=PALETA["primario"]),
        )
        self.url.bind(
            "<FocusOut>",
            lambda _e: card_url.configure(highlightbackground=PALETA["borda"]),
        )

        self.btn_colar_url = BotaoAcao(
            linha_url,
            text=t("btn_colar"),
            command=self.colar_url_campo,
            fg_color=PALETA["btn_sec"],
            hover_color=PALETA["btn_sec_hover"],
            active_color=PALETA["btn_sec_active"],
            text_color=PALETA["texto"],
            border_color=PALETA["borda_campo"],
            border_hover_color=PALETA["borda_campo_hover"],
            cor_fundo=PALETA["card"],
            font=(FAMILIA_FONTE, 9),
            height=32,
            radius=6,
            padding_x=18,
            min_width=68,
            icon_name="clipboard",
            icon_size=15,
        )
        self.btn_colar_url.grid(row=0, column=1, padx=(0, 6))
        self.btn_limpar_url = BotaoAcao(
            linha_url,
            text=t("btn_limpar"),
            command=self.limpar_campo_url,
            fg_color=PALETA["btn_sec"],
            hover_color=PALETA["btn_sec_hover"],
            active_color=PALETA["btn_sec_active"],
            text_color=PALETA["texto"],
            border_color=PALETA["borda_campo"],
            border_hover_color=PALETA["borda_campo_hover"],
            cor_fundo=PALETA["card"],
            font=(FAMILIA_FONTE, 9),
            height=32,
            radius=6,
            padding_x=18,
            min_width=68,
            icon_name="x",
            icon_size=15,
        )
        self.btn_limpar_url.grid(row=0, column=2)

        linha_referer = ttk.Frame(sec_url, style="Card.TFrame")
        linha_referer.grid(row=2, column=0, sticky="ew", pady=(6, 0))
        linha_referer.columnconfigure(1, weight=1)
        self.lbl_referer = ttk.Label(
            linha_referer,
            text=t("lbl_referer"),
            style="SubTitle.TLabel",
        )
        self.lbl_referer.grid(row=0, column=0, padx=(0, 8))
        self.referer_entry = ttk.Entry(linha_referer)
        self.referer_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        self.referer_entry.bind("<Return>", lambda _e: self.carregar_formatos())
        self.lbl_referer_dica = ttk.Label(
            linha_referer,
            text=t("lbl_referer_dica"),
            style="SubTitle.TLabel",
        )
        self.lbl_referer_dica.grid(row=0, column=2)

        self.card_info = tk.Frame(sec_url, bg=PALETA["card"], bd=0)
        self.card_info.columnconfigure(0, weight=1)
        self.card_info.rowconfigure(0, weight=1)
        self.card_conteudo = tk.Canvas(
            self.card_info,
            bg=PALETA["card"],
            bd=0,
            highlightthickness=0,
            height=134,
        )
        self.card_conteudo.grid(row=0, column=0, sticky="nsew", pady=(8, 0))
        self.card_conteudo.bind("<Configure>", self._ao_redimensionar_card)

        # BLOCO 2: Modo, códigos e formatos
        card_fmt, sec_fmt = self._criar_secao_card(principal, padx=14, pady=10)
        card_fmt.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        sec_fmt.columnconfigure(0, weight=1)
        sec_fmt.rowconfigure(4, weight=1)

        linha_modo = ttk.Frame(sec_fmt, style="Card.TFrame")
        linha_modo.grid(row=0, column=0, sticky="ew", pady=(0, 8))

        self.lbl_modo = ttk.Label(linha_modo, text=t("lbl_modo"), style="Header.TLabel")
        self.lbl_modo.pack(side="left", padx=(0, 8))
        self.opcao = ttk.Combobox(
            linha_modo,
            state="readonly",
            values=(t("modo_1"), t("modo_2"), t("modo_3"), t("modo_4"), t("modo_5")),
            width=26,
        )
        self.opcao.current(0)
        self.opcao.pack(side="left", padx=(0, 14))
        self.opcao.bind("<<ComboboxSelected>>", lambda _e: self.atualizar_estado_modo())

        self.label_codigo_video = ttk.Label(
            linha_modo, text=t("lbl_video"), style="Info.TLabel"
        )
        self.label_codigo_video.pack(side="left", padx=(0, 4))
        self.codigo_video = ttk.Entry(linha_modo, width=13)
        self.codigo_video.pack(side="left", padx=(0, 12))

        self.label_codigo_audio = ttk.Label(
            linha_modo, text=t("lbl_audio"), style="Info.TLabel"
        )
        self.label_codigo_audio.pack(side="left", padx=(0, 4))
        self.codigo_audio = ttk.Entry(linha_modo, width=13)
        self.codigo_audio.pack(side="left", padx=(0, 12))

        self.btn_add_fila = BotaoAcao(
            linha_modo,
            text=t("btn_adicionar_fila"),
            command=self.adicionar_fila,
            fg_color=PALETA["primario"],
            hover_color=PALETA["primario_hover"],
            active_color=PALETA["primario_active"],
            cor_fundo=PALETA["card"],
            height=32,
            radius=6,
            padding_x=20,
            min_width=128,
            icon_name="plus",
            icon_size=15,
        )
        self.btn_add_fila.pack(side="right")

        linha_checks = ttk.Frame(sec_fmt, style="Card.TFrame")
        linha_checks.grid(row=1, column=0, sticky="ew", pady=(0, 6))

        self._checks_ui = {}
        checks = (
            ("chk_clipboard", self.monitorar_clipboard, self.salvar_config),
            ("chk_cookies", self.cookies, self.salvar_config),
            (
                "chk_todos_formatos",
                self.mostrar_todos_formatos,
                lambda: (self.mostrar_formatos(), self.salvar_config()),
            ),
            (
                "chk_prores",
                self.converter_para_ae_var,
                self.salvar_config,
            ),
            (
                "chk_log",
                self.registro_visivel,
                lambda: (self.alternar_registro(), self.salvar_config()),
            ),
        )
        for chave, var, cmd in checks:
            chk = ttk.Checkbutton(
                linha_checks,
                text=t(chave),
                variable=var,
                command=cmd,
                style="Card.TCheckbutton",
            )
            chk.pack(side="left", padx=(0, 14))
            self._checks_ui[chave] = chk

        linha_cookie_cfg = ttk.Frame(sec_fmt, style="Card.TFrame")
        linha_cookie_cfg.grid(row=2, column=0, sticky="ew", pady=(0, 6))
        linha_cookie_esq = ttk.Frame(linha_cookie_cfg, style="Card.TFrame")
        linha_cookie_esq.pack(side="left", fill="x", expand=True)
        self.lbl_origem_cookies = ttk.Label(
            linha_cookie_esq,
            text=t("lbl_origem_cookies"),
            style="SubTitle.TLabel",
        )
        self.lbl_origem_cookies.pack(side="left", padx=(0, 6))
        self.combo_origem_cookies = ttk.Combobox(
            linha_cookie_esq,
            state="readonly",
            width=26,
            values=self._valores_origem_cookies_i18n(),
        )
        self.combo_origem_cookies.set(
            self._rotulo_origem_cookie_i18n(self._origem_cookies_ativa)
        )
        self.combo_origem_cookies.pack(side="left")
        self.combo_origem_cookies.bind(
            "<<ComboboxSelected>>", lambda _e: self._ao_alterar_origem_cookies()
        )
        self.lbl_fallback_cookies = ttk.Label(
            linha_cookie_esq,
            text=t("lbl_fallback_cookies"),
            style="SubTitle.TLabel",
        )
        self.lbl_fallback_cookies.pack(side="left", padx=(8, 0))

        linha_extras = ttk.Frame(sec_fmt, style="Card.TFrame")
        linha_extras.grid(row=3, column=0, sticky="ew", pady=(0, 6))
        self.lbl_formato_audio = ttk.Label(
            linha_extras,
            text=t("lbl_formato_audio"),
            style="SubTitle.TLabel",
        )
        self.lbl_formato_audio.pack(side="left", padx=(0, 6))
        self.combo_audio_formato = ttk.Combobox(
            linha_extras,
            state="readonly",
            width=6,
            textvariable=self.audio_formato_var,
            values=[fmt.upper() for fmt in FORMATOS_AUDIO],
        )
        self.combo_audio_formato.pack(side="left")
        self.combo_audio_formato.bind(
            "<<ComboboxSelected>>",
            lambda _e: (self.atualizar_estado_capa(), self.salvar_config()),
        )
        self.chk_legendas = ttk.Checkbutton(
            linha_extras,
            text=t("chk_legendas"),
            variable=self.legendas_var,
            command=self.salvar_config,
            style="Card.TCheckbutton",
        )
        self.chk_legendas.pack(side="left", padx=(14, 0))
        self.chk_capa = ttk.Checkbutton(
            linha_extras,
            text=t("chk_capa"),
            variable=self.embutir_capa_var,
            command=self.salvar_config,
            style="Card.TCheckbutton",
        )
        self.chk_capa.pack(side="left", padx=(14, 0))

        tabela_frame = ttk.Frame(sec_fmt, style="Card.TFrame")
        tabela_frame.grid(row=4, column=0, sticky="nsew")

        colunas = (
            "codigo",
            "ext",
            "resolucao",
            "fps",
            "tamanho",
            "video",
            "audio",
            "idioma",
        )
        self.tabela = ttk.Treeview(
            tabela_frame,
            columns=colunas,
            show="headings",
            height=6,
        )
        for coluna, titulo in zip(
            colunas,
            (
                "Código",
                "Ext",
                "Resolução",
                "FPS",
                "Tamanho",
                "Vídeo",
                "Áudio",
                "Idioma / faixa",
            ),
        ):
            self.tabela.heading(coluna, text=titulo)
            largura = (
                155
                if coluna == "idioma"
                else 95
                if coluna == "codigo"
                else 80
            )
            self.tabela.column(coluna, width=largura, anchor="center", stretch=True)

        self.tabela_scroll = ttk.Scrollbar(
            tabela_frame, orient="vertical", command=self.tabela.yview
        )
        self.tabela.configure(yscrollcommand=self.tabela_scroll.set)
        self.tabela.pack(side="left", fill="both", expand=True)
        self.tabela_scroll.pack(side="right", fill="y")
        self.tabela.bind("<Double-1>", self.selecionar_formato)

        # BLOCO 3: Fila de downloads
        card_fila, sec_fila = self._criar_secao_card(principal, padx=14, pady=10)
        card_fila.grid(row=2, column=0, sticky="nsew")
        sec_fila.columnconfigure(0, weight=1)
        sec_fila.rowconfigure(1, weight=1)

        cab_fila = ttk.Frame(sec_fila, style="Card.TFrame")
        cab_fila.grid(row=0, column=0, sticky="ew", pady=(0, 6))

        self.label_fila = ttk.Label(
            cab_fila, text="Fila de downloads (0 itens)", style="Header.TLabel"
        )
        self.label_fila.pack(side="left")

        acoes_fila = ttk.Frame(cab_fila, style="Card.TFrame")
        acoes_fila.pack(side="right")
        self._botoes_fila = {}
        for chave, cmd, ico_nome in (
            ("btn_importar_txt", self.importar_lista_txt, "file-text"),
            ("btn_colar_lista", self.colar_lista_urls, "list-plus"),
            (
                "btn_configurar_fila",
                lambda: self.configurar_itens_lista(list(range(len(self.itens)))),
                "sliders-horizontal",
            ),
            ("btn_tentar_novamente", self.tentar_novamente, "rotate-cw"),
            ("btn_limpar", self.limpar_fila, "trash-2"),
        ):
            btn = BotaoAcao(
                acoes_fila,
                text=t(chave),
                command=cmd,
                fg_color=PALETA["btn_sec"],
                hover_color=PALETA["btn_sec_hover"],
                active_color=PALETA["btn_sec_active"],
                text_color=PALETA["texto"],
                border_color=PALETA["borda_campo"],
                border_hover_color=PALETA["borda_campo_hover"],
                cor_fundo=PALETA["card"],
                font=(FAMILIA_FONTE, 9),
                height=32,
                radius=6,
                padding_x=16,
                min_width=68,
                icon_name=ico_nome,
                icon_size=15,
            )
            btn.pack(side="left", padx=(6, 0))
            self._botoes_fila[chave] = btn

        fila_frame = ttk.Frame(sec_fila, style="Card.TFrame")
        fila_frame.grid(row=1, column=0, sticky="nsew")

        colunas_fila = ("num", "status", "modo", "trecho", "prog", "link")
        self.lista = ttk.Treeview(
            fila_frame, columns=colunas_fila, show="headings", height=4
        )
        for coluna, titulo, largura, esticar in (
            ("num", "#", 46, False),
            ("status", "Status", 125, False),
            ("modo", "Modo", 145, False),
            ("trecho", "Trecho", 125, False),
            ("prog", "Progresso", 85, False),
            ("link", "Link", 380, True),
        ):
            self.lista.heading(coluna, text=titulo)
            self.lista.column(
                coluna,
                width=largura,
                anchor="w" if coluna == "link" else "center",
                stretch=esticar,
            )

        self.lista_scroll = ttk.Scrollbar(
            fila_frame, orient="vertical", command=self.lista.yview
        )
        self.lista.configure(yscrollcommand=self.lista_scroll.set)
        self.lista.pack(side="left", fill="both", expand=True)
        self.lista_scroll.pack(side="right", fill="y")
        self.lista.bind("<Double-Button-1>", self.reenfileirar_item)
        self.lista.bind("<Delete>", self.remover_item_fila)
        self.janela.bind("<F5>", lambda _e: self.carregar_formatos())
        self.janela.bind("<Control-Return>", self._atalho_ctrl_enter)

        # Barra de controle inferior da fila
        barra_exec = ttk.Frame(sec_fila, style="Card.TFrame", padding=(0, 8, 0, 0))
        barra_exec.grid(row=2, column=0, sticky="ew")

        self.iniciar = BotaoAcao(
            barra_exec,
            text="Iniciar fila",
            command=self.iniciar_fila,
            fg_color=PALETA["primario"],
            hover_color=PALETA["primario_hover"],
            active_color=PALETA["primario_active"],
            cor_fundo=PALETA["card"],
            height=32,
            radius=6,
            padding_x=20,
            min_width=102,
            icon_name="play",
            icon_size=15,
        )
        self.iniciar.pack(side="left", padx=(0, 8))

        self.pausar = BotaoAcao(
            barra_exec,
            text="Pausar",
            command=self.pausar_fila,
            state="disabled",
            fg_color=PALETA["escuro"],
            hover_color=PALETA["escuro_hover"],
            active_color=PALETA["escuro_hover"],
            cor_fundo=PALETA["card"],
            height=32,
            radius=6,
            padding_x=20,
            min_width=88,
            icon_name="pause",
            icon_size=15,
        )
        self.pausar.pack(side="left", padx=(0, 8))

        self.cancelar = BotaoAcao(
            barra_exec,
            text="Cancelar",
            command=self.cancelar_fila,
            state="disabled",
            fg_color=PALETA["perigo"],
            hover_color=PALETA["perigo_hover"],
            active_color=PALETA["perigo_hover"],
            cor_fundo=PALETA["card"],
            height=32,
            radius=6,
            padding_x=20,
            min_width=94,
            icon_name="square",
            icon_size=14,
        )
        self.cancelar.pack(side="left", padx=(0, 14))

        self.lbl_simultaneos = ttk.Label(
            barra_exec, text=t("lbl_simultaneos"), style="Info.TLabel"
        )
        self.lbl_simultaneos.pack(side="left")
        self.spin_paralelo = ttk.Spinbox(
            barra_exec,
            from_=1,
            to=8,
            width=3,
            textvariable=self.paralelo_var,
            command=self.atualizar_paralelo,
        )
        self.spin_paralelo.pack(side="left", padx=(6, 12))
        self.spin_paralelo.bind(
            "<FocusOut>", lambda _evento: self.atualizar_paralelo()
        )

        # Barra de status, progresso e log escuro retrátil
        rodape = ttk.Frame(principal, padding=(0, 8, 0, 0))
        rodape.grid(row=3, column=0, sticky="ew")
        rodape.columnconfigure(0, weight=1)

        self.status_label = ttk.Label(
            rodape, textvariable=self.status, style="Status.TLabel"
        )
        self.status_label.grid(row=0, column=0, sticky="ew")

        ttk.Progressbar(
            rodape,
            variable=self.progresso,
            maximum=100,
            style="Horizontal.TProgressbar",
        ).grid(row=1, column=0, sticky="ew", pady=(6, 0))

        self.log = tk.Text(
            principal,
            height=5,
            state="disabled",
            wrap="word",
            font=(FAMILIA_MONO, 8),
            background=PALETA["console_bg"],
            foreground=PALETA["console_fg"],
            insertbackground=PALETA["console_fg"],
            highlightbackground=PALETA["borda"],
            highlightthickness=1,
            relief="flat",
            bd=0,
            padx=10,
            pady=8,
        )
        self._atualizar_cores_visuais()

        if TEM_TKDND:
            try:
                for alvo in (self.janela, self.url):
                    alvo.drop_target_register(DND_FILES, DND_TEXT)
                    alvo.dnd_bind("<<Drop>>", self.ao_dropar)
            except Exception as erro:
                self.registrar(f"Aviso: drag-and-drop indisponível: {erro}")

    @staticmethod
    def _rotulo_origem_cookie_i18n(codigo):
        if codigo == "auto":
            return t("cookie_auto")
        if codigo == "arquivo":
            return t("cookie_arquivo")
        return rotulo_origem_cookies(codigo)

    def _valores_origem_cookies_i18n(self):
        return [self._rotulo_origem_cookie_i18n(cod) for cod, _ in OPCOES_ORIGEM_COOKIES]

    def _ao_alterar_origem_cookies(self):
        rotulo_sel = self.combo_origem_cookies.get()
        codigo = next(
            (
                cod
                for cod, _ in OPCOES_ORIGEM_COOKIES
                if self._rotulo_origem_cookie_i18n(cod) == rotulo_sel
            ),
            None,
        )
        if codigo is None:
            codigo = next(
                (cod for cod, rot in OPCOES_ORIGEM_COOKIES if rot == rotulo_sel),
                "auto",
            )
        self.origem_cookies.set(codigo)
        self._origem_cookies_ativa = codigo
        limpar_cache_cookie_ok()
        self._cookies_auto_por_link.clear()
        self.salvar_config()
        self.atualizar_botao_login()
        self.registrar(
            f"Origem dos cookies definida para: {self._rotulo_origem_cookie_i18n(codigo)}."
        )

    @staticmethod
    def _definir_entry(entry, valor):
        estado_anterior = str(entry.cget("state"))
        if estado_anterior != "normal":
            entry.configure(state="normal")
        entry.delete(0, "end")
        if valor:
            entry.insert(0, valor)
        if estado_anterior != "normal":
            entry.configure(state=estado_anterior)

    def atualizar_estado_modo(self):
        if not hasattr(self, "opcao"):
            return
        opcao = self.opcao.current() + 1
        usa_video = opcao in (1, 3, 4)
        usa_audio = opcao in (2, 3, 4)
        self.codigo_video.configure(state="normal" if usa_video else "disabled")
        self.codigo_audio.configure(state="normal" if usa_audio else "disabled")
        if hasattr(self, "label_codigo_video"):
            self.label_codigo_video.configure(
                foreground=PALETA["texto_sec"] if usa_video else PALETA["texto_suave"]
            )
        if hasattr(self, "label_codigo_audio"):
            self.label_codigo_audio.configure(
                foreground=PALETA["texto_sec"] if usa_audio else PALETA["texto_suave"]
            )
        if getattr(self, "formatos", None) and hasattr(self, "tabela"):
            self.mostrar_formatos()
        else:
            if not usa_video and hasattr(self, "codigo_video"):
                self._definir_entry(self.codigo_video, "")
            if not usa_audio and hasattr(self, "codigo_audio"):
                self._definir_entry(self.codigo_audio, "")
        self.atualizar_estado_capa()

    def atualizar_estado_capa(self):
        if not hasattr(self, "chk_capa") or not hasattr(self, "audio_formato_var"):
            return
        opcao = self.opcao.current() + 1 if hasattr(self, "opcao") else 1
        audio_fmt = normalizar_formato_audio(self.audio_formato_var.get())
        sem_suporte_wav = opcao == 2 and audio_fmt == "wav"
        self.chk_capa.configure(
            state="disabled" if sem_suporte_wav else "normal",
            text=t("chk_capa_sem_wav") if sem_suporte_wav else t("chk_capa"),
        )

    def alternar_registro(self):
        if self.registro_visivel.get():
            self.log.grid(row=4, column=0, sticky="nsew", pady=(8, 0))
            self.log.master.rowconfigure(4, weight=1)
        else:
            self.log.grid_remove()
            self.log.master.rowconfigure(4, weight=0)

    def colar_url_campo(self):
        try:
            texto = self.janela.clipboard_get().strip()
        except tk.TclError:
            self.status.set("Área de transferência vazia ou sem texto.")
            return
        if texto:
            self.url.delete(0, "end")
            self.url.insert(0, texto)
            self._ultima_url_consultada = ""
            self.agendar_formatos()

    def limpar_campo_url(self):
        self.url.delete(0, "end")
        if hasattr(self, "referer_entry"):
            self.referer_entry.delete(0, "end")
        self._ultima_url_consultada = ""
        self.ocultar_card_info()
        self.limpar_formatos()

    def registrar(self, texto):
        self.mensagens.put(("log", texto))

    def verificar_ffmpeg_preventivo(self, itens_novos, parent=None):
        if tem_ffmpeg():
            return
        precisam = [item for item in itens_novos if item_requer_ffmpeg(item)]
        if not precisam:
            return
        self.registrar(
            "AVISO: ffmpeg não encontrado; itens com áudio/merge/corte/AE falharão até o ffmpeg estar disponível."
        )
        messagebox.showwarning(
            "ffmpeg não encontrado",
            "Um ou mais itens adicionados precisam do ffmpeg (corte, WAV, vídeo+áudio ou conversão para After Effects), "
            "mas o ffmpeg não foi localizado no sistema nem na pasta do aplicativo.\n\n"
            "Coloque ffmpeg.exe ao lado do programa ou instale-o no PATH antes de iniciar a fila.",
            parent=parent or self.janela,
        )

    def verificar_clipboard(self):
        if self.monitorar_clipboard.get():
            try:
                conteudo = self.janela.clipboard_get().strip()
                if self.lista_texto_ativa is not None and self.lista_texto_ativa.winfo_exists():
                    self.janela.after(1000, self.verificar_clipboard)
                    return
                if self.ignorar_clipboard_uma_vez:
                    self.ignorar_clipboard_uma_vez = False
                    self.janela.after(1000, self.verificar_clipboard)
                    return
                if self.links_pendentes:
                    self.janela.after(1000, self.verificar_clipboard)
                    return
                atual = self.url.get().strip()
                if (
                    conteudo.startswith(("http://", "https://"))
                    and conteudo != self.url_preenchido_auto
                    and (atual == "" or atual == self.url_preenchido_auto)
                ):
                    self.url_preenchido_auto = conteudo
                    self.url.delete(0, "end")
                    self.url.insert(0, conteudo)
                    self.agendar_formatos()
            except tk.TclError:
                pass
        self.janela.after(1000, self.verificar_clipboard)

    def adicionar_fila(self):
        link = self.url.get().strip()
        if not link:
            messagebox.showwarning("URL ausente", "Informe uma URL.")
            return
        if (
            self.cookies.get()
            and self._origem_cookies_ativa == "arquivo"
            and not arquivo_cookie_valido(resolver_arquivo_cookie())
        ):
            messagebox.showwarning(
                "Cookie inválido",
                "cookies.txt não existe ou está vazio. Troque 'Origem dos cookies' para Automático ou um navegador.",
            )
            return

        opcao = self.opcao.current() + 1
        url_analisada = analisar_url(link)
        if (
            url_analisada is None
            or url_analisada.scheme not in ("http", "https")
            or not url_analisada.netloc
        ):
            messagebox.showwarning(
                "URL inválida",
                "Informe uma URL válida iniciada por http:// ou https://.",
                parent=self.janela,
            )
            return

        referer_bruto = (
            self.referer_entry.get().strip() if hasattr(self, "referer_entry") else ""
        )
        referer_limpo = normalizar_referer(referer_bruto)
        if referer_bruto and not referer_limpo:
            messagebox.showwarning(
                "Referer inválido",
                "Informe um Referer válido iniciado por http:// ou https:// (ou deixe em branco).",
                parent=self.janela,
            )
            return

        if opcao == 5:
            if not PIL_DISPONIVEL:
                messagebox.showwarning(
                    "Pillow ausente",
                    "Instale Pillow para converter fotos para PNG.",
                    parent=self.janela,
                )
                return
            item = {
                "link": link,
                "opcao": 5,
                "foto": True,
                "cookies": False,
                "capitulos": False,
                "trecho": None,
                "video": "",
                "audio": "",
                "sobrescrever": False,
                "converter_ae": self.converter_para_ae_var.get(),
                "status": "aguardando",
            }
            with self._fila_lock:
                self.itens.append(item)
            self.atualizar_lista()
            self.salvar_fila_disco()
            self.url.delete(0, "end")
            self.url_preenchido_auto = link
            self._ultima_url_consultada = ""
            self.limpar_formatos()
            self.ocultar_card_info()
            self.registrar(f"Foto adicionada à fila: {link}")
            self.carregar_proximo_link_lista()
            return

        codigo_video = self.codigo_video.get().strip()
        codigo_audio = self.codigo_audio.get().strip()
        formatos_por_codigo = {
            str(formato.get("format_id")): formato for formato in self.formatos
        }
        formato_video = formatos_por_codigo.get(codigo_video, {})
        formato_audio = formatos_por_codigo.get(codigo_audio, {})

        conteudo = None
        if opcao == 4:
            if codigo_video and codigo_audio:
                conteudo = "ambos"
            elif codigo_video:
                acodec_vid = (formato_video.get("acodec") or "none").lower()
                conteudo = "ambos" if acodec_vid not in ("", "none") else "video"
            elif codigo_audio:
                conteudo = "audio"
            else:
                conteudo = self.perguntar_conteudo_corte()
                if conteudo is None:
                    return

        if opcao == 1 or (opcao == 4 and conteudo == "video"):
            codigo_audio = ""
        elif opcao == 2 or (opcao == 4 and conteudo == "audio"):
            codigo_video = ""

        video_combinado = (
            bool(formato_video)
            and (formato_video.get("vcodec") or "none") != "none"
            and (formato_video.get("acodec") or "none") != "none"
        )
        tem_video_na_tabela = any(
            self.tabela.set(iid, "video") not in ("-", "none")
            for iid in self.tabela.get_children()
        )
        modo_automatico = (
            (not self.tabela.get_children() or not tem_video_na_tabela)
            and not codigo_video
            and not codigo_audio
        )

        if self.formatos:
            video_ok = (
                bool(formato_video)
                and (formato_video.get("vcodec") or "none") != "none"
                and (
                    (formato_video.get("acodec") or "none") == "none"
                    or (opcao in (3, 4) and not codigo_audio)
                )
            )
            audio_ok = bool(formato_audio) and eh_formato_audio_separado(formato_audio)
        else:
            video_ok = bool(codigo_video)
            audio_ok = bool(codigo_audio)

        if not modo_automatico and opcao in (1, 3) and not codigo_video:
            messagebox.showwarning(
                "Código ausente", "Selecione um código de vídeo na tabela, como 137."
            )
            return
        tem_audio_na_tabela = any(
            classificar_formato_tabela(
                self.tabela.set(iid, "codigo"),
                self.tabela.set(iid, "video"),
                self.tabela.set(iid, "audio"),
                self.tabela.set(iid, "resolucao"),
            )
            == "audio"
            for iid in self.tabela.get_children()
        )
        if (
            not modo_automatico
            and opcao == 3
            and not codigo_audio
            and not video_combinado
            and tem_audio_na_tabela
        ):
            messagebox.showwarning(
                "Código ausente", "Selecione um código de áudio na tabela, como 140."
            )
            return
        if (
            not modo_automatico
            and opcao == 4
            and conteudo == "video"
            and not codigo_video
        ):
            messagebox.showwarning(
                "Código ausente", "Selecione um código de vídeo na tabela."
            )
            return
        if (
            not modo_automatico
            and opcao == 4
            and conteudo == "audio"
            and not codigo_audio
        ):
            if not any(
                classificar_formato_tabela(
                    self.tabela.set(iid, "codigo"),
                    self.tabela.set(iid, "video"),
                    self.tabela.set(iid, "audio"),
                    self.tabela.set(iid, "resolucao"),
                )
                in ("audio", "ambos")
                for iid in self.tabela.get_children()
            ):
                modo_automatico = True
            else:
                messagebox.showwarning(
                    "Código ausente", "Selecione um código de áudio na tabela."
                )
                return
        if (
            not modo_automatico
            and opcao == 4
            and conteudo == "ambos"
            and (not codigo_video or (not codigo_audio and not video_combinado))
        ):
            messagebox.showwarning(
                "Código ausente", "Informe um código de vídeo, áudio ou ambos."
            )
            return
        if codigo_video and not video_ok:
            messagebox.showwarning(
                "Vídeo incompatível",
                "Escolha um formato de vídeo válido listado na tabela.",
            )
            return
        if codigo_audio and not audio_ok:
            messagebox.showwarning(
                "Áudio incompatível",
                "Escolha um formato somente de áudio listado na tabela.",
            )
            return
        vcodec_sel = (formato_video.get("vcodec") or "").lower()
        acodec_sel = (formato_audio.get("acodec") or "").lower()
        if (
            opcao != 2
            and conteudo != "audio"
            and not self.converter_para_ae_var.get()
            and (
                (
                    vcodec_sel not in ("", "none")
                    and not vcodec_sel.startswith(("avc1", "h264"))
                )
                or (
                    acodec_sel not in ("", "none")
                    and not acodec_sel.startswith(("mp4a", "aac"))
                )
            )
        ):
            messagebox.showwarning(
                "Formato pode não abrir no After Effects",
                "O formato escolhido não é H.264/AAC. Ative “Converter ProRes 422 LT (AE)” "
                "para gerar um MOV ProRes 422 LT (áudio PCM 24-bit).",
                parent=self.janela,
            )
            return

        trecho = None
        if opcao == 4:
            inicio = simpledialog.askstring(
                "Corte", "Início (ex: 01:30):", parent=self.janela
            )
            fim = simpledialog.askstring("Corte", "Fim (ex: 02:00):", parent=self.janela)
            if not inicio or not fim:
                return
            inicio = normalizar_tempo(inicio)
            fim = normalizar_tempo(fim)
            if not inicio or not fim:
                messagebox.showwarning(
                    "Corte inválido",
                    "Use o formato M:SS ou H:MM:SS (ex: 1:30, 0:01:30 ou 01:30:00).",
                    parent=self.janela,
                )
                return
            if tempo_para_segundos(fim) <= tempo_para_segundos(inicio):
                messagebox.showwarning(
                    "Corte inválido",
                    "O fim do corte deve ser maior que o início.",
                    parent=self.janela,
                )
                return
            trecho = (inicio, fim)

        if modo_automatico:
            codigo_video = (
                "bestvideo"
                if opcao == 1
                else FORMATO_VIDEO_AUDIO_ORIGINAL
                if opcao == 3
                else "bestvideo"
                if opcao == 4 and conteudo == "video"
                else ""
            )
            codigo_audio = (
                FORMATO_AUDIO_ORIGINAL
                if opcao == 2 or (opcao == 4 and conteudo == "audio")
                else ""
            )
            if opcao == 4 and conteudo == "ambos":
                codigo_video = FORMATO_VIDEO_AUDIO_ORIGINAL

        origem_cookie_link = self._cookies_auto_por_link.get(link, "")
        usar_cookie_item = bool(self.cookies.get()) or bool(origem_cookie_link)
        item = {
            "link": link,
            "opcao": opcao,
            "cookies": usar_cookie_item,
            "cookie_origem": origem_cookie_link or self._origem_cookies_ativa,
            "capitulos": False,
            "trecho": trecho,
            "conteudo": conteudo,
            "video": codigo_video,
            "audio": codigo_audio,
            "video_codec": formato_video.get("vcodec", ""),
            "audio_codec": (
                formato_audio.get("acodec", "")
                or (formato_video.get("acodec", "") if video_combinado else "")
            ),
            "video_combinado": video_combinado,
            "sobrescrever": False,
            "converter_ae": self.converter_para_ae_var.get(),
            "audio_formato": normalizar_formato_audio(self.audio_formato_var.get()),
            "legendas": bool(self.legendas_var.get()),
            "embutir_capa": bool(self.embutir_capa_var.get()),
            "referer": referer_limpo,
            "status": "aguardando",
        }
        self.verificar_ffmpeg_preventivo([item], parent=self.janela)
        with self._fila_lock:
            self.itens.append(item)
        self.atualizar_lista()
        self.salvar_fila_disco()
        self.url.delete(0, "end")
        if hasattr(self, "referer_entry"):
            self.referer_entry.delete(0, "end")
        self.url_preenchido_auto = link
        self._ultima_url_consultada = ""
        self.limpar_formatos()
        self.ocultar_card_info()
        self.registrar(f"Adicionado à fila: {link}")
        if modo_automatico:
            self.registrar(
                "Formato automático: o yt-dlp escolherá os melhores streams disponíveis."
            )
        self.carregar_proximo_link_lista()
        nome_previsto = self.construir_nome_previsto(item)
        if nome_previsto:
            self.registrar(f"Nome previsto: {nome_previsto}")

    def salvar_config(self):
        dados = {
            "idioma": obter_idioma(),
            "tema": obter_tema_atual(),
            "primeira_execucao_concluida": bool(self._primeira_execucao_concluida),
            "monitorar_clipboard": self.monitorar_clipboard.get(),
            "cookies": self.cookies.get(),
            "origem_cookies": self._origem_cookies_ativa,
            "registro_visivel": self.registro_visivel.get(),
            "pasta_saida": str(self.pasta_saida),
            "mostrar_todos_formatos": self.mostrar_todos_formatos.get(),
            "converter_para_ae": self.converter_para_ae_var.get(),
            "audio_formato": normalizar_formato_audio(self.audio_formato_var.get()),
            "legendas": bool(self.legendas_var.get()),
            "embutir_capa": bool(self.embutir_capa_var.get()),
            "concorrencia": self.concorrencia,
        }
        salvar_config(dados)

    def alternar_tema(self, novo_tema=None):
        atual = obter_tema_atual()
        alvo = normalizar_tema(
            novo_tema if novo_tema is not None else ("escuro" if atual == "claro" else "claro")
        )
        self._tema_ativo = aplicar_paleta(alvo)
        self.aplicar_tema()
        self._atualizar_cores_visuais()
        self.atualizar_botao_login()
        self.salvar_config()

    def _atualizar_pelo_banner(self):
        if hasattr(self, "banner_ytdlp"):
            self.banner_ytdlp.pack_forget()
        self.atualizar_ytdlp()

    def _mostrar_banner_ytdlp_desatualizado(self, local, remota):
        self._ytdlp_versoes_aviso = (local, remota)
        if not hasattr(self, "banner_ytdlp"):
            return
        self.lbl_banner_ytdlp.configure(
            text=t("aviso_ytdlp_desatualizado", local=local, remota=remota)
        )
        self.btn_banner_atualizar.configure(text=t("btn_atualizar"))
        if hasattr(self, "_frame_principal") and not self.banner_ytdlp.winfo_ismapped():
            self.banner_ytdlp.pack(
                side="top", fill="x", before=self._frame_principal, padx=16, pady=(8, 0)
            )

    def _mostrar_banner_app_update(self, info):
        self._app_update_info = info
        if not hasattr(self, "banner_app_update"):
            return
        local = str(info.get("local") or VERSAO_APP)
        remota = str(info.get("remota") or "?")
        self.lbl_banner_app_update.configure(
            text=t("aviso_app_desatualizado", local=local, remota=remota)
        )
        self.btn_banner_app_baixar.configure(
            state="normal", text=t("btn_baixar_atualizacao")
        )
        if hasattr(self, "_frame_principal") and not self.banner_app_update.winfo_ismapped():
            self.banner_app_update.pack(
                side="top", fill="x", before=self._frame_principal, padx=16, pady=(8, 0)
            )

    def _abrir_pagina_release_app(self, url_pagina):
        destino = str(url_pagina or URL_APP_RELEASES_PAGE).strip()
        if not destino.startswith("https://github.com/"):
            destino = URL_APP_RELEASES_PAGE
        try:
            webbrowser.open(destino)
        except Exception as erro:
            self.registrar(f"Não foi possível abrir o navegador: {erro}")

    def _baixar_app_update_pelo_banner(self):
        info = self._app_update_info
        if not info or self._baixando_app_update:
            return
        url_pagina = str(info.get("url_pagina") or URL_APP_RELEASES_PAGE).strip()
        if os.name == "nt" and info.get("url_instalador"):
            self._baixando_app_update = True
            self.btn_banner_app_baixar.configure(
                state="disabled", text=t("btn_baixando_atualizacao", pct=0)
            )
            threading.Thread(
                target=baixar_instalador_app, args=(self, info), daemon=True
            ).start()
        else:
            self._abrir_pagina_release_app(url_pagina)

    def _executar_instalador_app(self, caminho_exe, versao):
        confirmar = messagebox.askyesno(
            t("update_app_pronto_titulo"),
            t("update_app_pronto_msg", versao=versao),
            parent=self.janela,
        )
        if not confirmar:
            return
        try:
            if os.name == "nt":
                os.startfile(caminho_exe)
            else:
                self._abrir_pagina_release_app(
                    (self._app_update_info or {}).get("url_pagina")
                )
                return
            self.ao_fechar()
        except Exception as erro:
            self.registrar(f"Erro ao iniciar o instalador: {erro}")
            if messagebox.askyesno(
                t("update_app_erro_titulo"),
                t("update_app_erro_msg", erro=str(erro)),
                parent=self.janela,
            ):
                self._abrir_pagina_release_app(
                    (self._app_update_info or {}).get("url_pagina")
                )

    def _selecionar_idioma_codigo(self, codigo):
        novo = normalizar_idioma(codigo)
        definir_idioma(novo)
        self.idioma_var.set(rotulo_idioma(novo))
        self.aplicar_idioma_ui()
        self.atualizar_botao_login()
        self.salvar_config()

    def _ao_alterar_idioma(self):
        novo = codigo_por_rotulo(self.idioma_var.get())
        self._selecionar_idioma_codigo(novo)

    def aplicar_idioma_ui(self):
        self.janela.title(t("app_titulo"))
        self.pasta_label_var.set(t("pasta_label", pasta=self.pasta_saida))
        if hasattr(self, "btn_atualizar_ytdlp"):
            self.btn_atualizar_ytdlp.configure(
                text=t("btn_atualizando") if self.atualizacao_ativa else t("btn_atualizar")
            )
        for chave, btn in getattr(self, "_botoes_topo", {}).items():
            btn.configure(text=t(chave))
        if hasattr(self, "btn_config"):
            self.btn_config.configure(tooltip=t("menu_config_titulo"))
        if hasattr(self, "lbl_banner_ytdlp") and any(getattr(self, "_ytdlp_versoes_aviso", ())):
            loc, rem = self._ytdlp_versoes_aviso
            self.lbl_banner_ytdlp.configure(
                text=t("aviso_ytdlp_desatualizado", local=loc, remota=rem)
            )
        if hasattr(self, "btn_banner_atualizar"):
            self.btn_banner_atualizar.configure(text=t("btn_atualizar"))
        if hasattr(self, "lbl_banner_app_update") and self._app_update_info:
            loc_app = str(self._app_update_info.get("local") or VERSAO_APP)
            rem_app = str(self._app_update_info.get("remota") or "?")
            self.lbl_banner_app_update.configure(
                text=t("aviso_app_desatualizado", local=loc_app, remota=rem_app)
            )
        if hasattr(self, "btn_banner_app_baixar") and not self._baixando_app_update:
            self.btn_banner_app_baixar.configure(text=t("btn_baixar_atualizacao"))
        if hasattr(self, "lbl_url_titulo"):
            self.lbl_url_titulo.configure(text=t("lbl_url_titulo"))
        if hasattr(self, "plataforma"):
            link_atual = self.url.get().strip() if hasattr(self, "url") else ""
            if link_atual:
                self.plataforma.configure(
                    text=t("plataforma_fmt", plataforma=detectar_plataforma(link_atual))
                )
            else:
                self.plataforma.configure(text=t("lbl_plataforma_aguardando"))
        if hasattr(self, "btn_colar_url"):
            self.btn_colar_url.configure(text=t("btn_colar"))
        if hasattr(self, "btn_limpar_url"):
            self.btn_limpar_url.configure(text=t("btn_limpar"))
        if hasattr(self, "lbl_referer"):
            self.lbl_referer.configure(text=t("lbl_referer"))
        if hasattr(self, "lbl_referer_dica"):
            self.lbl_referer_dica.configure(text=t("lbl_referer_dica"))
        if hasattr(self, "lbl_modo"):
            self.lbl_modo.configure(text=t("lbl_modo"))
        if hasattr(self, "opcao"):
            idx_atual = self.opcao.current()
            self.opcao.configure(
                values=(t("modo_1"), t("modo_2"), t("modo_3"), t("modo_4"), t("modo_5"))
            )
            self.opcao.current(idx_atual if 0 <= idx_atual < 5 else 0)
        if hasattr(self, "label_codigo_video"):
            self.label_codigo_video.configure(text=t("lbl_video"))
        if hasattr(self, "label_codigo_audio"):
            self.label_codigo_audio.configure(text=t("lbl_audio"))
        if hasattr(self, "btn_add_fila"):
            self.btn_add_fila.configure(text=t("btn_adicionar_fila"))
        for chave, chk in getattr(self, "_checks_ui", {}).items():
            chk.configure(text=t(chave))
        if hasattr(self, "lbl_origem_cookies"):
            self.lbl_origem_cookies.configure(text=t("lbl_origem_cookies"))
        if hasattr(self, "combo_origem_cookies"):
            self.combo_origem_cookies.configure(
                values=self._valores_origem_cookies_i18n()
            )
            self.combo_origem_cookies.set(
                self._rotulo_origem_cookie_i18n(self._origem_cookies_ativa)
            )
        if hasattr(self, "lbl_fallback_cookies"):
            self.lbl_fallback_cookies.configure(text=t("lbl_fallback_cookies"))
        if hasattr(self, "lbl_formato_audio"):
            self.lbl_formato_audio.configure(text=t("lbl_formato_audio"))
        if hasattr(self, "chk_legendas"):
            self.chk_legendas.configure(text=t("chk_legendas"))
        if hasattr(self, "chk_capa"):
            self.atualizar_estado_capa()
        if hasattr(self, "tabela"):
            for col, ch in (
                ("codigo", "col_codigo"),
                ("ext", "col_ext"),
                ("resolucao", "col_resolucao"),
                ("fps", "col_fps"),
                ("tamanho", "col_tamanho"),
                ("video", "col_video"),
                ("audio", "col_audio"),
                ("idioma", "col_idioma"),
            ):
                self.tabela.heading(col, text=t(ch))
        if hasattr(self, "label_fila"):
            qtd = len(self.itens)
            self.label_fila.configure(
                text=t(
                    "lbl_fila_titulo",
                    n=qtd,
                    itens=t("lbl_item_sing") if qtd == 1 else t("lbl_item_plur"),
                )
            )
        for chave, btn in getattr(self, "_botoes_fila", {}).items():
            btn.configure(text=t(chave))
        if hasattr(self, "lista"):
            for col, ch in (
                ("num", "col_num"),
                ("status", "col_status"),
                ("modo", "col_modo"),
                ("trecho", "col_trecho"),
                ("prog", "col_prog"),
                ("link", "col_link"),
            ):
                self.lista.heading(col, text=t(ch))
            self.atualizar_lista()
        if hasattr(self, "iniciar"):
            self.iniciar.configure(
                text=t("btn_retomar") if self.pausado else t("btn_iniciar")
            )
        if hasattr(self, "pausar"):
            self.pausar.configure(text=t("btn_pausar"))
        if hasattr(self, "cancelar"):
            self.cancelar.configure(text=t("btn_cancelar"))
        if hasattr(self, "lbl_simultaneos"):
            self.lbl_simultaneos.configure(text=t("lbl_simultaneos"))
        if not self.fila_ativa and not self.atualizacao_ativa:
            self.status.set(t("status_pronto"))

    def _boas_vindas_primeira_execucao(self):
        if self._fechando or self._primeira_execucao_concluida:
            return
        escolher = messagebox.askyesno(
            t("boas_vindas_titulo"),
            t("boas_vindas_msg", pasta=self.pasta_saida),
            parent=self.janela,
        )
        self._primeira_execucao_concluida = True
        if escolher:
            self.escolher_pasta()
        self.salvar_config()

    def ao_fechar(self):
        self._fechando = True
        self._interromper_atualizacao = True
        self.salvar_config()
        self.salvar_fila_disco()
        if self.fila_ativa:
            self.cancelado = True
            self._fila_evento.set()
            self.encerrar_processo()
        self._encerrar_processo_login()
        self.janela.destroy()

    def escolher_pasta(self):
        pasta = filedialog.askdirectory(initialdir=str(self.pasta_saida))
        if pasta:
            self.pasta_saida = Path(pasta)
            self.pasta_label_var.set(t("pasta_label", pasta=self.pasta_saida))
            self.status.set(t("status_pasta_alterada", pasta=self.pasta_saida))
            self.registrar(f"Pasta de saída alterada: {self.pasta_saida}")
            self.salvar_config()

    def abrir_pasta_downloads(self):
        self.pasta_saida.mkdir(parents=True, exist_ok=True)
        if not abrir_no_sistema(self.pasta_saida):
            self._mostrar_dialogo_erro(
                "Erro ao abrir pasta",
                f"Não foi possível abrir a pasta:\n{self.pasta_saida}",
                parent=self.janela,
            )

    def atualizar_paralelo(self):
        try:
            novo = int(self.paralelo_var.get())
        except (ValueError, TypeError, tk.TclError):
            self.paralelo_var.set(self.concorrencia)
            return
        if self.concorrencia == novo:
            return
        self.concorrencia = max(1, min(8, novo))
        self.paralelo_var.set(self.concorrencia)
        self.registrar(f"Downloads simultâneos: {self.concorrencia}")
        self.salvar_config()

    def ao_dropar(self, evento):
        dados = getattr(evento, "data", "") or ""
        urls = re.findall(r"https?://[^\s\"<>]+", dados, flags=re.IGNORECASE)
        if not urls:
            return
        existentes = {item.get("link", "").rstrip("/").lower() for item in self.itens}
        existentes.update(link.rstrip("/").lower() for link in self.links_pendentes)
        adicionadas = []
        for url in urls:
            url = url.rstrip(".,;:!?)]}")
            parsed = analisar_url(url)
            chave = url.rstrip("/").lower()
            if (
                parsed is None
                or parsed.scheme not in ("http", "https")
                or not parsed.netloc
                or chave in existentes
            ):
                continue
            existentes.add(chave)
            adicionadas.append(url)
        novos_itens = [self._criar_item_padrao(u) for u in adicionadas]
        with self._fila_lock:
            self.itens.extend(novos_itens)
        if not adicionadas:
            self.status.set("Nenhuma URL nova encontrada no conteúdo arrastado")
            return
        self.atualizar_lista()
        self.salvar_fila_disco()
        self.verificar_ffmpeg_preventivo(novos_itens, parent=self.janela)
        self.ocultar_card_info()
        self.registrar(f"{len(adicionadas)} URL(s) arrastadas para a fila.")
        self.status.set(f"{len(adicionadas)} URL(s) adicionadas por arrastar/soltar")

    def atualizar_ytdlp(self):
        if self.fila_ativa:
            messagebox.showwarning(
                "Download em andamento",
                "Finalize ou pause a fila antes de atualizar o yt-dlp.",
                parent=self.janela,
            )
            return
        if self.atualizacao_ativa:
            messagebox.showinfo(
                "Atualizando",
                "Uma verificação de atualização já está em andamento. Aguarde alguns segundos.",
                parent=self.janela,
            )
            return
        self.atualizacao_ativa = True
        if hasattr(self, "btn_atualizar_ytdlp"):
            self.btn_atualizar_ytdlp.configure(
                state="disabled", text=t("btn_atualizando")
            )
        self.status.set(t("status_atualizando_ytdlp"))
        threading.Thread(
            target=atualizar_ytdlp_manual, args=(self,), daemon=True
        ).start()

    def _atalho_ctrl_enter(self, _evento=None):
        if self.url.get().strip():
            self.adicionar_fila()
        elif self.itens and not self.fila_ativa:
            self.iniciar_fila()

    def atualizar_botao_login(self):
        status = detectar_status_login_todos()
        algum_logado = any(status.values())
        if hasattr(self, "btn_config"):
            self.btn_config.definir_login_ativo(algum_logado)
        if not hasattr(self, "btn_login"):
            return
        if self.login_ativo:
            self.btn_login.configure(state="disabled", text=t("btn_login_abrindo"))
            return
        if algum_logado:
            self.btn_login.configure(
                state="normal",
                text=t("btn_logado"),
                fg_color=PALETA["badge_ok_bg"],
                hover_color="#bbf7d0",
                text_color=PALETA["badge_ok_fg"],
                border_color="#86efac",
                border_hover_color="#4ade80",
            )
        else:
            self.btn_login.configure(
                state="normal",
                text=t("btn_login"),
                fg_color=PALETA["btn_sec"],
                hover_color=PALETA["btn_sec_hover"],
                text_color=PALETA["texto"],
                border_color=PALETA["borda_campo"],
                border_hover_color="#94a3b8",
            )

    def _encerrar_processo_login(self):
        proc = getattr(self, "_proc_login", None)
        if proc is None:
            return
        try:
            if proc.poll() is not None:
                return
            if os.name == "nt":
                subprocess.run(
                    ["taskkill", "/T", "/F", "/PID", str(proc.pid)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    stdin=subprocess.DEVNULL,
                    check=False,
                    timeout=5,
                )
            else:
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()
        except Exception:
            pass
        finally:
            self._proc_login = None

    def _popular_menu_login(self, menu):
        status = detectar_status_login_todos()
        for chave, (nome_site, _url_site) in SITES_LOGIN.items():
            rotulo = (
                t("menu_site_logado", site=nome_site)
                if status.get(chave)
                else t("menu_site_entrar", site=nome_site)
            )
            menu.add_command(
                label=rotulo,
                command=lambda alvo=chave: self.iniciar_login_embutido(alvo),
            )
        menu.add_command(
            label=t("menu_outro_site"),
            command=self._login_outro_site,
        )
        tem_algo = bool(tem_sessao_salva() or any(status.values()))
        menu.add_separator()
        menu.add_command(
            label=t("menu_sair_login") if tem_algo else t("menu_sem_login"),
            state="normal" if tem_algo else "disabled",
            command=self._limpar_login_salvo,
        )

    def abrir_menu_config(self):
        menu = tk.Menu(self.janela, tearoff=0)

        submenu_login = tk.Menu(menu, tearoff=0)
        self._popular_menu_login(submenu_login)
        menu.add_cascade(label=t("menu_login"), menu=submenu_login)

        submenu_idioma = tk.Menu(menu, tearoff=0)
        idioma_atual = obter_idioma()
        for cod, rot in IDIOMAS:
            prefixo = "● " if cod == idioma_atual else "   "
            submenu_idioma.add_command(
                label=f"{prefixo}{rot}",
                command=lambda c=cod: self._selecionar_idioma_codigo(c),
            )
        menu.add_cascade(label=t("menu_idioma"), menu=submenu_idioma)

        tema_atual = obter_tema_atual()
        menu.add_command(
            label=t("menu_tema_claro") if tema_atual == "escuro" else t("menu_tema_escuro"),
            command=self.alternar_tema,
        )

        menu.add_separator()
        menu.add_command(
            label=t("btn_atualizando") if self.atualizacao_ativa else t("btn_atualizar"),
            state="disabled" if self.atualizacao_ativa else "normal",
            command=self.atualizar_ytdlp,
        )
        menu.add_command(
            label=t("btn_historico"),
            command=self.abrir_historico,
        )
        menu.add_separator()
        menu.add_command(
            label=t("menu_como_mexer"),
            command=self.abrir_como_mexer,
        )

        ancora = self.btn_config if hasattr(self, "btn_config") else self.janela
        try:
            x = ancora.winfo_rootx() + ancora.winfo_width() - 180
            if x < 0:
                x = ancora.winfo_rootx()
            y = ancora.winfo_rooty() + ancora.winfo_height() + 4
            menu.tk_popup(x, y)
        finally:
            menu.grab_release()

    def abrir_menu_login(self):
        menu = tk.Menu(self.janela, tearoff=0)
        self._popular_menu_login(menu)
        ancora = self.btn_login if hasattr(self, "btn_login") else getattr(self, "btn_config", self.janela)
        try:
            x = ancora.winfo_rootx()
            y = ancora.winfo_rooty() + ancora.winfo_height() + 2
            menu.tk_popup(x, y)
        finally:
            menu.grab_release()

    def _login_outro_site(self):
        url_site = simpledialog.askstring(
            "Login embutido",
            "Cole o endereço da página de login (https://...):",
            parent=self.janela,
        )
        if not url_site:
            return
        parsed = analisar_url(url_site.strip())
        if parsed is None or parsed.scheme not in ("http", "https") or not parsed.netloc:
            messagebox.showwarning(
                "URL inválida",
                "Informe um endereço válido iniciado por http:// ou https://.",
                parent=self.janela,
            )
            return
        self.iniciar_login_embutido(url_site.strip())

    def _limpar_login_salvo(self):
        if not messagebox.askyesno(
            "Limpar login salvo",
            "Isso apagará a sessão salva do login embutido (sessao_login) e removerá "
            "os cookies de login do YouTube/Vimeo em cookies.txt (outros sites serão mantidos). Continuar?",
            parent=self.janela,
        ):
            return
        ok_sessao = limpar_sessao_login()
        ok_cookies = remover_cookies_sites()
        limpar_cache_cookie_ok()
        self.atualizar_botao_login()
        if ok_sessao and ok_cookies:
            self.registrar("Sessão do login embutido e cookies de login removidos.")
            self.status.set(t("status_login_removido"))
        else:
            messagebox.showwarning(
                "Aviso",
                "Não foi possível remover todos os dados de login (feche a janela de login antes).",
                parent=self.janela,
            )

    def iniciar_login_embutido(self, alvo):
        if self.login_ativo:
            messagebox.showinfo(
                "Login aberto",
                "A janela de login já está aberta. Conclua e feche-a primeiro.",
                parent=self.janela,
            )
            return
        if not TEM_WEBVIEW:
            messagebox.showwarning(
                "Login embutido indisponível",
                "Para usar o login embutido, instale o pacote pywebview:\n\n"
                "  pip install pywebview\n\n"
                "Ou rode o Gerar_EXE.bat novamente para incluí-lo automaticamente.",
                parent=self.janela,
            )
            return
        url_alvo = SITES_LOGIN[alvo][1] if alvo in SITES_LOGIN else alvo
        self.login_ativo = True
        if hasattr(self, "btn_login"):
            self.btn_login.configure(state="disabled", text=t("btn_login_abrindo"))
        self.status.set(t("status_login_aberto"))
        self.registrar(f"Abrindo login embutido: {url_alvo}")

        def executar():
            if getattr(sys, "frozen", False):
                cmd = [sys.executable, "--login-embutido", url_alvo]
            else:
                cmd = [sys.executable, str(PASTA_SCRIPT / "main.py"), "--login-embutido", url_alvo]
            proc = None
            try:
                proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL)
                self._proc_login = proc
                codigo = proc.wait()
                if not self._fechando:
                    self.mensagens.put(("login_fim", (codigo, url_alvo)))
            except OSError as erro:
                if not self._fechando:
                    self.mensagens.put(("login_fim", (-1, str(erro))))
            finally:
                if self._proc_login is proc:
                    self._proc_login = None

        threading.Thread(target=executar, daemon=True).start()

    def verificar_versao_ytdlp_em_segundo_plano(self):
        if self._fechando or self.atualizacao_ativa:
            return
        threading.Thread(
            target=notificar_ytdlp_desatualizado_em_segundo_plano,
            args=(self,),
            daemon=True,
        ).start()

    def verificar_atualizacao_app_em_segundo_plano(self):
        if self._fechando:
            return
        threading.Thread(
            target=notificar_atualizacao_app_em_segundo_plano,
            args=(self,),
            daemon=True,
        ).start()

    def verificar_atualizacoes_em_segundo_plano(self):
        if self.fila_ativa or self.atualizacao_ativa or self._fechando:
            return
        self._interromper_atualizacao = False
        threading.Thread(
            target=atualizar_componentes_silencioso, args=(self,), daemon=True
        ).start()

    def ler_mensagens(self):
        try:
            for _ in range(200):
                tipo, valor = self.mensagens.get_nowait()
                if tipo == "log":
                    self.log.configure(state="normal")
                    self.log.insert("end", valor + "\n")
                    total_linhas = int(self.log.index("end-1c").split(".")[0])
                    if total_linhas > 2000:
                        self.log.delete("1.0", f"{total_linhas - 2000}.0")
                    self.log.see("end")
                    self.log.configure(state="disabled")
                elif tipo == "lista":
                    self.atualizar_progresso_fila()
                    self.atualizar_lista()
                elif tipo == "info_video":
                    link, titulo, detalhes, thumbnail_url = valor
                    self.titulos_por_link[link] = titulo
                    if link == self.url.get().strip() and link == self.link_formatos:
                        self.mostrar_card_info(
                            titulo, detalhes, thumbnail_url=thumbnail_url, link=link
                        )
                elif tipo == "ocultar_card":
                    if valor is None or (
                        valor == self.link_formatos == self.url.get().strip()
                    ):
                        self.ocultar_card_info()
                elif tipo == "dialogo_info":
                    titulo_dlg, msg_dlg = valor
                    self.janela.after(
                        0,
                        lambda t=titulo_dlg, m=msg_dlg: messagebox.showinfo(
                            t, m, parent=self.janela
                        ),
                    )
                elif tipo == "dialogo_erro":
                    titulo_dlg, msg_dlg = valor
                    self.janela.after(
                        0,
                        lambda t=titulo_dlg, m=msg_dlg: self._mostrar_dialogo_erro(
                            t, m, parent=self.janela
                        ),
                    )
                elif tipo == "thumbnail":
                    imagem, link = valor
                    self.aplicar_imagem_card(imagem, link)
                elif tipo == "atualizacao_inicio":
                    self.atualizacao_ativa = True
                elif tipo == "atualizacao_fim":
                    self.atualizacao_ativa = False
                    self._interromper_atualizacao = False
                    if self._iniciar_apos_atualizacao and not self._fechando:
                        self._iniciar_apos_atualizacao = False
                        self.janela.after(50, self.iniciar_fila)
                elif tipo == "ytdlp_desatualizado":
                    loc_v, rem_v = valor
                    self._mostrar_banner_ytdlp_desatualizado(loc_v, rem_v)
                elif tipo == "app_update_disponivel":
                    self._mostrar_banner_app_update(valor)
                elif tipo == "app_update_progresso":
                    pct_app = int(valor)
                    if hasattr(self, "btn_banner_app_baixar"):
                        self.btn_banner_app_baixar.configure(
                            state="disabled",
                            text=t("btn_baixando_atualizacao", pct=pct_app),
                        )
                elif tipo == "app_update_pronto":
                    caminho_exe, versao_app = valor
                    self._baixando_app_update = False
                    if hasattr(self, "btn_banner_app_baixar"):
                        self.btn_banner_app_baixar.configure(
                            state="normal", text=t("btn_baixar_atualizacao")
                        )
                    self.janela.after(
                        0,
                        lambda c=caminho_exe, v=versao_app: self._executar_instalador_app(
                            c, v
                        ),
                    )
                elif tipo == "app_update_erro":
                    erro_app, url_pag_app = valor
                    self._baixando_app_update = False
                    if hasattr(self, "btn_banner_app_baixar"):
                        self.btn_banner_app_baixar.configure(
                            state="normal", text=t("btn_baixar_atualizacao")
                        )
                    self.registrar(f"Falha ao baixar atualização do Baixador: {erro_app}")
                    def _perguntar_abrir_release(msg_e=erro_app, u=url_pag_app):
                        if messagebox.askyesno(
                            t("update_app_erro_titulo"),
                            t("update_app_erro_msg", erro=msg_e),
                            parent=self.janela,
                        ):
                            self._abrir_pagina_release_app(u)
                    self.janela.after(0, _perguntar_abrir_release)
                elif tipo == "update_ytdlp_fim":
                    titulo_up, msg_up, eh_erro_up = valor
                    self.atualizacao_ativa = False
                    self._interromper_atualizacao = False
                    if hasattr(self, "btn_atualizar_ytdlp"):
                        self.btn_atualizar_ytdlp.configure(
                            state="normal", text=t("btn_atualizar")
                        )
                    if not eh_erro_up and hasattr(self, "banner_ytdlp"):
                        self.banner_ytdlp.pack_forget()
                        self._ytdlp_versoes_aviso = ("", "")
                    self.status.set(
                        t("status_ytdlp_erro")
                        if eh_erro_up
                        else t("status_ytdlp_ok")
                    )
                    if self._iniciar_apos_atualizacao and not self._fechando:
                        self._iniciar_apos_atualizacao = False
                        self.janela.after(50, self.iniciar_fila)
                    else:
                        if eh_erro_up:
                            self.janela.after(
                                0,
                                lambda t=titulo_up, m=msg_up: self._mostrar_dialogo_erro(
                                    t, m, parent=self.janela
                                ),
                            )
                        else:
                            self.janela.after(
                                0,
                                lambda t=titulo_up, m=msg_up: messagebox.showinfo(
                                    t, m, parent=self.janela
                                ),
                            )
                elif tipo == "cookie_origem_auto":
                    link_ck, cod_ck = valor
                    if link_ck and cod_ck:
                        self._cookies_auto_por_link[link_ck] = cod_ck
                elif tipo == "login_fim":
                    if self._fechando:
                        continue
                    cod_login, info_login = valor
                    self.login_ativo = False
                    self.atualizar_botao_login()
                    if cod_login == 0:
                        limpar_cache_cookie_ok()
                        status_ck = detectar_status_login_todos()
                        if any(status_ck.values()):
                            self.cookies.set(True)
                            self._origem_cookies_ativa = "arquivo"
                            self.origem_cookies.set("arquivo")
                            if hasattr(self, "combo_origem_cookies"):
                                self.combo_origem_cookies.set(
                                    self._rotulo_origem_cookie_i18n("arquivo")
                                )
                            self.salvar_config()
                            self.status.set(t("status_login_salvo"))
                            self.registrar("Login embutido salvo em sessao_login/ e cookies.txt atualizado.")
                            self.janela.after(
                                0,
                                lambda: messagebox.showinfo(
                                    t("menu_login"),
                                    t("status_login_salvo"),
                                    parent=self.janela,
                                ),
                            )
                        else:
                            self.status.set(t("status_login_sem_sessao"))
                            self.registrar(
                                "Janela de login fechada; cookies capturados, mas nenhum login ativo foi identificado."
                            )
                    elif cod_login == 1:
                        self.status.set(t("status_login_fechado"))
                        self.registrar("Janela de login fechada sem novos cookies detectados.")
                    else:
                        self.status.set(t("status_login_erro"))
                        self.registrar(f"Erro no login embutido: {info_login}")
                elif tipo == "playlist":
                    link, titulo_playlist, entries = valor
                    if link != self.link_formatos or link != self.url.get().strip():
                        continue
                    qtd = len(entries)
                    self.mostrar_card_info(
                        f"Playlist: {titulo_playlist}", f"{qtd} vídeos encontrados"
                    )
                    self.perguntar_playlist(link, titulo_playlist, entries)
                elif tipo == "formatos":
                    link, formatos = valor
                    if link != self.link_formatos or link != self.url.get().strip():
                        continue
                    self.formatos = formatos
                    self.mostrar_formatos()
                    self.registrar(f"{len(formatos)} formatos carregados.")
                elif tipo == "status_consulta":
                    link, texto_status = valor
                    if link == self.link_formatos and link == self.url.get().strip():
                        self.status.set(texto_status)
                elif tipo == "erro_consulta":
                    link, mensagem = valor
                    if link == self.link_formatos and link == self.url.get().strip():
                        self.registrar(mensagem)
                        self.agendar_resumo_erros(mensagem_erro_amigavel(mensagem))
                elif tipo == "erro":
                    self.registrar(valor)
                    self.agendar_resumo_erros(mensagem_erro_amigavel(valor))
                elif tipo == "progresso_item_reset":
                    self.progresso_item.pop(int(valor), None)
                elif tipo == "progresso_item":
                    idx_item, pct = valor
                    idx_item = int(idx_item)
                    pct = max(0.0, min(100.0, float(pct)))
                    self.progresso_item[idx_item] = pct
                    self.atualizar_progresso_fila()
                    iid = str(idx_item)
                    if self.lista.exists(iid):
                        self.lista.set(iid, "prog", f"{pct:.0f}%")
                elif tipo == "status":
                    self.status.set(valor)
                elif tipo == "pausado":
                    self.atualizar_lista()
                    self.salvar_fila_disco()
                    if self.pausado:
                        self.iniciar.configure(state="normal", text=t("btn_retomar"))
                        self.pausar.configure(state="disabled")
                        self.cancelar.configure(state="normal")
                elif tipo == "fim":
                    pausado = valor
                    self.fila_ativa = False
                    if not pausado:
                        itens_concluidos = [
                            item
                            for item in self.itens
                            if item["status"] == "concluído"
                        ]
                        concluidos = len(itens_concluidos)
                        avisos = [
                            f"{item['link']}\n{item['aviso']}"
                            for item in itens_concluidos
                            if item.get("aviso")
                        ]
                        if avisos:
                            texto_aviso = (
                                "Alguns itens foram concluídos com avisos. Quando a "
                                "conversão falhou ou foi ignorada, o arquivo original "
                                "foi mantido.\n\n"
                                + "\n\n".join(avisos[:5])
                                + (
                                    f"\n\nMais {len(avisos) - 5} aviso(s); consulte o log."
                                    if len(avisos) > 5
                                    else ""
                                )
                            )
                            self.janela.after(
                                0,
                                lambda msg=texto_aviso: messagebox.showwarning(
                                    "Downloads concluídos com avisos",
                                    msg,
                                    parent=self.janela,
                                ),
                            )
                        self.itens = [
                            item
                            for item in self.itens
                            if item["status"] != "concluído"
                        ]
                        self.progresso_item.clear()
                        self.progresso.set(0)
                        if concluidos > 0:
                            self.status.set(
                                f"Fila concluída ({concluidos} {'download finalizado' if concluidos == 1 else 'downloads finalizados'})"
                            )
                            self.registrar(
                                f"Fila finalizada. {concluidos} download(s) concluído(s) e removido(s) da fila."
                            )
                            self.emitir_notificacao_conclusao()
                        else:
                            self.status.set(t("status_pronto_curto"))
                    self.atualizar_lista()
                    self.salvar_fila_disco()
                    tem_pendentes = any(
                        it["status"] in ("aguardando", "pausado") for it in self.itens
                    )
                    self.iniciar.configure(state="normal")
                    self.iniciar.configure(
                        text=t("btn_retomar")
                        if (pausado and tem_pendentes)
                        else t("btn_iniciar")
                    )
                    self.pausar.configure(state="disabled")
                    self.cancelar.configure(state="disabled")
        except queue.Empty:
            pass
        self.janela.after(100, self.ler_mensagens)

