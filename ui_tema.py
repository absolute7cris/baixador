"""Tema visual, paleta de cores e widget reutilizável BotaoAcao."""

import math
import os
import sys
import tkinter as tk
from tkinter import font as tkfont, ttk

try:
    from PIL import Image, ImageDraw, ImageOps, ImageTk
    PIL_DISPONIVEL = True
    REAMOSTRAGEM_LANCZOS = getattr(
        getattr(Image, "Resampling", Image),
        "LANCZOS",
        getattr(Image, "BICUBIC", 3),
    )
except ImportError:
    Image = None
    ImageDraw = None
    ImageOps = None
    ImageTk = None
    PIL_DISPONIVEL = False
    REAMOSTRAGEM_LANCZOS = None


from config import obter_aria2c, obter_argumentos_base, tem_ffmpeg
from utils import _pontos_retangulo_arredondado, calcular_padding_zoom, interpolar_hover, misturar_cores

FAMILIA_FONTE = (
    "Segoe UI"
    if os.name == "nt"
    else "Helvetica Neue"
    if sys.platform == "darwin"
    else "DejaVu Sans"
)
FAMILIA_MONO = "Consolas" if os.name == "nt" else "DejaVu Sans Mono"

PALETA = {
    "bg": "#f1f5f9",
    "card": "#ffffff",
    "borda": "#dce2eb",
    "borda_campo": "#cbd5e1",
    "texto": "#0f172a",
    "texto_sec": "#475569",
    "texto_suave": "#64748b",
    "primario": "#159447",
    "primario_hover": "#117a3b",
    "escuro": "#1e293b",
    "escuro_hover": "#0f172a",
    "perigo": "#dc2626",
    "perigo_hover": "#b91c1c",
    "neutro": "#e2e8f0",
    "neutro_hover": "#cbd5e1",
    "campo_bg": "#ffffff",
    "campo_desabilitado": "#f1f5f9",
    "btn_sec": "#f8fafc",
    "btn_sec_hover": "#e2e8f0",
    "heading_bg": "#f8fafc",
    "console_bg": "#f8fafc",
    "console_fg": "#1e293b",
    "selecao_bg": "#e0f2fe",
    "selecao_fg": "#0f172a",
    "sombra": "#e2e8f0",
    "tag_video_bg": "#ffffff",
    "tag_video_fg": "#1e293b",
    "tag_audio_bg": "#ecfdf5",
    "tag_audio_fg": "#065f46",
    "tag_conv_bg": "#fffbeb",
    "tag_conv_fg": "#92400e",
    "tag_ok_bg": "#ffffff",
    "tag_ok_fg": "#475569",
    "tag_and_bg": "#ffffff",
    "tag_and_fg": "#0284c7",
    "tag_err_bg": "#fef2f2",
    "tag_err_fg": "#b91c1c",
    "tag_pau_bg": "#fffbeb",
    "tag_pau_fg": "#b45309",
    "badge_ok_bg": "#dcfce7",
    "badge_ok_fg": "#166534",
    "badge_off_bg": "#f1f5f9",
    "badge_off_fg": "#64748b",
    "badge_warn_bg": "#fef3c7",
    "badge_warn_fg": "#92400e",
}



class BotaoAcao(tk.Canvas):
    """Botão arredondado leve com micro-zoom suave ao passar o mouse e toque ao clicar."""

    def __init__(
        self,
        parent,
        text="",
        command=None,
        fg_color="#159447",
        hover_color="#117a3b",
        text_color="#ffffff",
        border_color="",
        border_hover_color="",
        cor_fundo=PALETA["card"],
        state="normal",
        font=None,
        height=36,
        radius=8,
        padding_x=28,
        min_width=92,
        **kwargs,
    ):
        self._font = font or (FAMILIA_FONTE, 9, "bold")
        self._texto = text
        self._comando = command
        self._cor_fg = fg_color
        self._cor_hover = hover_color
        self._cor_texto = text_color
        self._cor_borda = border_color
        self._cor_borda_hover = border_hover_color or border_color
        self._cor_fundo = cor_fundo
        self._estado = state
        self._altura = height
        self._raio = radius
        self._padding_x = padding_x
        self._min_width_base = min_width
        self._em_hover = False
        self._pressionado = False
        self._em_foco = False
        self._progresso_hover = 0.0
        self._anim_id = None
        self._largura_min = self._calcular_largura_minima()
        super().__init__(
            parent,
            height=height,
            width=self._largura_min,
            bg=cor_fundo,
            bd=0,
            highlightthickness=0,
            takefocus=1,
            **kwargs,
        )
        self.bind("<Configure>", lambda _e: self.desenhar())
        self.bind("<Enter>", self._ao_entrar)
        self.bind("<Leave>", self._ao_sair)
        self.bind("<ButtonPress-1>", self._ao_pressionar)
        self.bind("<ButtonRelease-1>", self._ao_clicar)
        self.bind("<FocusIn>", self._ao_focar)
        self.bind("<FocusOut>", self._ao_desfocar)
        self.bind("<Return>", self._ao_ativar_teclado)
        self.bind("<space>", self._ao_ativar_teclado)
        self.bind("<Destroy>", lambda _e: self._cancelar_animacao())
        self.atualizar_cursor()

    def _calcular_largura_minima(self):
        try:
            fonte = tkfont.Font(font=self._font)
            largura_texto = fonte.measure(self._texto)
        except tk.TclError:
            largura_texto = len(self._texto) * 7
        return max(self._min_width_base, largura_texto + self._padding_x)

    def _cancelar_animacao(self):
        if self._anim_id is not None:
            try:
                self.after_cancel(self._anim_id)
            except tk.TclError:
                pass
            self._anim_id = None

    def _agendar_animacao(self):
        if self._anim_id is None:
            self._anim_id = self.after(16, self._passo_animacao)

    def _passo_animacao(self):
        self._anim_id = None
        alvo = 1.0 if (self._em_hover and self._estado == "normal") else 0.0
        novo = interpolar_hover(self._progresso_hover, alvo, passo=0.24)
        self._progresso_hover = novo
        try:
            self.desenhar()
            if novo != alvo:
                self._agendar_animacao()
        except tk.TclError:
            pass

    def atualizar_cursor(self):
        self.configure(cursor="hand2" if self._estado == "normal" else "arrow")

    def _ao_entrar(self, _evento):
        if self._estado != "normal":
            return
        self._em_hover = True
        self._agendar_animacao()

    def _ao_sair(self, _evento):
        self._em_hover = False
        self._pressionado = False
        self._agendar_animacao()

    def _ao_pressionar(self, _evento):
        if self._estado != "normal":
            return
        self._pressionado = True
        self.desenhar()

    def _ao_clicar(self, evento):
        estava_pressionado = self._pressionado
        self._pressionado = False
        if self._estado != "normal" or self._comando is None:
            self.desenhar()
            return
        self.desenhar()
        if (
            estava_pressionado
            and 0 <= evento.x <= self.winfo_width()
            and 0 <= evento.y <= self.winfo_height()
        ):
            self._comando()

    def _ao_focar(self, _evento):
        if self._estado == "normal":
            self._em_foco = True
            self.desenhar()

    def _ao_desfocar(self, _evento):
        self._em_foco = False
        self._pressionado = False
        self.desenhar()

    def _ao_ativar_teclado(self, _evento):
        if self._estado == "normal" and self._comando is not None:
            self._comando()
            return "break"

    def configure(self, **kwargs):
        if "text" in kwargs:
            self._texto = kwargs.pop("text")
            self._largura_min = self._calcular_largura_minima()
            kwargs.setdefault("width", self._largura_min)
        if "state" in kwargs:
            self._estado = kwargs.pop("state")
            if self._estado != "normal":
                self._em_hover = False
                self._pressionado = False
                self._progresso_hover = 0.0
                self._cancelar_animacao()
            self.atualizar_cursor()
        if "cor_fundo" in kwargs:
            self._cor_fundo = kwargs.pop("cor_fundo")
            kwargs["bg"] = self._cor_fundo
        if "fg_color" in kwargs:
            self._cor_fg = kwargs.pop("fg_color")
        if "hover_color" in kwargs:
            self._cor_hover = kwargs.pop("hover_color")
        if "text_color" in kwargs:
            self._cor_texto = kwargs.pop("text_color")
        if "border_color" in kwargs:
            self._cor_borda = kwargs.pop("border_color")
        if "border_hover_color" in kwargs:
            self._cor_borda_hover = kwargs.pop("border_hover_color")
        if kwargs:
            super().configure(**kwargs)
        self.desenhar()

    config = configure

    def desenhar(self):
        largura = self.winfo_width()
        altura = self.winfo_height()
        if largura < 6 or altura < 6:
            largura, altura = self._largura_min, self._altura
        self.delete("all")
        if self._estado == "disabled":
            cor_base = misturar_cores(self._cor_fg, self._cor_fundo, 0.58)
            cor_texto = "#f8fafc"
            cor_borda = (
                misturar_cores(self._cor_borda, self._cor_fundo, 0.55)
                if self._cor_borda
                else ""
            )
            pad = 3.0
        else:
            p = self._progresso_hover
            suave = 1.0 - (1.0 - p) * (1.0 - p)
            cor_base = (
                misturar_cores(self._cor_fg, self._cor_hover, suave)
                if self._cor_hover
                else self._cor_fg
            )
            cor_borda = (
                misturar_cores(self._cor_borda, self._cor_borda_hover, suave)
                if self._cor_borda
                else ""
            )
            cor_texto = self._cor_texto
            pad = calcular_padding_zoom(p, pressionado=self._pressionado)
        x1 = pad
        y1 = pad
        x2 = max(x1 + 4, largura - pad)
        y2 = max(y1 + 4, altura - pad)
        r = min(self._raio, (x2 - x1) / 2, (y2 - y1) / 2)
        pontos = _pontos_retangulo_arredondado(x1, y1, x2, y2, r)
        if self._em_foco and self._estado == "normal":
            cor_borda = "#0284c7"
            larg_borda = 2
        else:
            larg_borda = 1 if cor_borda else 0
        self.create_polygon(
            pontos,
            smooth=True,
            fill=cor_base,
            outline=cor_borda,
            width=larg_borda,
        )
        desloc_y = 0.6 if self._pressionado else 0.0
        self.create_text(
            largura / 2,
            altura / 2 + desloc_y,
            text=self._texto,
            fill=cor_texto,
            font=self._font,
        )



class BotaoEngrenagem(tk.Canvas):
    """Botão de ícone de engrenagem com rotação suave ao passar o mouse."""

    def __init__(
        self,
        parent,
        command=None,
        fg_color=PALETA["btn_sec"],
        hover_color=PALETA["btn_sec_hover"],
        icon_color=PALETA["texto_sec"],
        icon_hover_color=PALETA["texto"],
        border_color=PALETA["borda_campo"],
        border_hover_color="#94a3b8",
        cor_fundo=PALETA["card"],
        size=34,
        radius=8,
        **kwargs,
    ):
        self._comando = command
        self._cor_fg = fg_color
        self._cor_hover = hover_color
        self._cor_icone = icon_color
        self._cor_icone_hover = icon_hover_color
        self._cor_borda = border_color
        self._cor_borda_hover = border_hover_color
        self._cor_fundo = cor_fundo
        self._tamanho = size
        self._raio = radius
        self._em_hover = False
        self._pressionado = False
        self._em_foco = False
        self._ativo_login = False
        self._estado = "normal"
        self._progresso = 0.0
        self._angulo = 0.0
        self._anim_id = None
        self._gear_base_pil = None
        self._gear_frames_cache = {}
        self._gear_photo_ref = None
        super().__init__(
            parent,
            width=size,
            height=size,
            bg=cor_fundo,
            bd=0,
            highlightthickness=0,
            takefocus=1,
            cursor="hand2",
            **kwargs,
        )
        self.bind("<Configure>", lambda _e: self.desenhar())
        self.bind("<Enter>", self._ao_entrar)
        self.bind("<Leave>", self._ao_sair)
        self.bind("<ButtonPress-1>", self._ao_pressionar)
        self.bind("<ButtonRelease-1>", self._ao_clicar)
        self.bind("<FocusIn>", self._ao_focar)
        self.bind("<FocusOut>", self._ao_desfocar)
        self.bind("<Return>", self._ao_ativar_teclado)
        self.bind("<space>", self._ao_ativar_teclado)
        self.bind("<Destroy>", lambda _e: self._cancelar_animacao())
        self.desenhar()

    def _cancelar_animacao(self):
        if self._anim_id is not None:
            try:
                self.after_cancel(self._anim_id)
            except tk.TclError:
                pass
            self._anim_id = None

    def _agendar_animacao(self):
        if self._anim_id is None:
            self._anim_id = self.after(16, self._passo_animacao)

    def _passo_animacao(self):
        self._anim_id = None
        alvo = 1.0 if (self._em_hover and self._estado == "normal") else 0.0
        novo = interpolar_hover(self._progresso, alvo, passo=0.14)
        self._progresso = novo
        suave = 1.0 - (1.0 - novo) * (1.0 - novo)
        self._angulo = 60.0 * suave
        try:
            self.desenhar()
            if novo != alvo:
                self._agendar_animacao()
        except tk.TclError:
            pass

    def _ao_entrar(self, _evento):
        if self._estado != "normal":
            return
        self._em_hover = True
        self._agendar_animacao()

    def _ao_sair(self, _evento):
        self._em_hover = False
        self._pressionado = False
        self._agendar_animacao()

    def _ao_pressionar(self, _evento):
        if self._estado != "normal":
            return
        self._pressionado = True
        self.desenhar()

    def _ao_clicar(self, evento):
        estava_pressionado = self._pressionado
        self._pressionado = False
        if self._estado != "normal" or self._comando is None:
            self.desenhar()
            return
        self.desenhar()
        if (
            estava_pressionado
            and 0 <= evento.x <= self.winfo_width()
            and 0 <= evento.y <= self.winfo_height()
        ):
            self._comando()

    def _ao_focar(self, _evento):
        if self._estado == "normal":
            self._em_foco = True
            self.desenhar()

    def _ao_desfocar(self, _evento):
        self._em_foco = False
        self._pressionado = False
        self.desenhar()

    def _ao_ativar_teclado(self, _evento):
        if self._estado == "normal" and self._comando is not None:
            self._comando()
            return "break"

    def definir_login_ativo(self, ativo):
        novo = bool(ativo)
        if self._ativo_login != novo:
            self._ativo_login = novo
            self.desenhar()

    def configure(self, **kwargs):
        if "cor_fundo" in kwargs:
            self._cor_fundo = kwargs.pop("cor_fundo")
            kwargs["bg"] = self._cor_fundo
        if "fg_color" in kwargs:
            self._cor_fg = kwargs.pop("fg_color")
        if "hover_color" in kwargs:
            self._cor_hover = kwargs.pop("hover_color")
        if "icon_color" in kwargs:
            self._cor_icone = kwargs.pop("icon_color")
            self._gear_frames_cache.clear()
        if "icon_hover_color" in kwargs:
            self._cor_icone_hover = kwargs.pop("icon_hover_color")
            self._gear_frames_cache.clear()
        if "border_color" in kwargs:
            self._cor_borda = kwargs.pop("border_color")
        if "border_hover_color" in kwargs:
            self._cor_borda_hover = kwargs.pop("border_hover_color")
        if "state" in kwargs:
            self._estado = kwargs.pop("state")
            self.configure(cursor="hand2" if self._estado == "normal" else "arrow")
        if kwargs:
            super().configure(**kwargs)
        self.desenhar()

    config = configure

    @staticmethod
    def _pontos_engrenagem(cx, cy, r_ext, r_int, dentes=8, angulo_deg=0.0):
        pontos = []
        base = math.radians(angulo_deg)
        passo = (2.0 * math.pi) / dentes
        for i in range(dentes):
            a0 = base + i * passo
            for frac, raio in (
                (0.00, r_int),
                (0.18, r_int),
                (0.28, r_ext),
                (0.50, r_ext),
                (0.60, r_int),
                (0.78, r_int),
            ):
                ang = a0 + passo * frac
                pontos.append(cx + raio * math.cos(ang))
                pontos.append(cy + raio * math.sin(ang))
        return pontos

    def _obter_imagem_engrenagem(self, cor_hex, angulo_deg, tam_px=18):
        if not PIL_DISPONIVEL or Image is None or ImageDraw is None or ImageTk is None:
            return None
        ang_q = int(round(angulo_deg / 3.0) * 3) % 45
        chave = (cor_hex, ang_q, tam_px)
        if chave in self._gear_frames_cache:
            return self._gear_frames_cache[chave]
        escala = 6
        lado = tam_px * escala
        cx = cy = lado / 2.0
        img = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        pts = self._pontos_engrenagem(
            cx,
            cy,
            r_ext=lado * 0.44,
            r_int=lado * 0.31,
            dentes=8,
            angulo_deg=ang_q,
        )
        pares = [(pts[i], pts[i + 1]) for i in range(0, len(pts), 2)]
        cor_rgb = tuple(int(cor_hex.lstrip("#")[j : j + 2], 16) for j in (0, 2, 4)) + (255,)
        draw.polygon(pares, fill=cor_rgb)
        r_furo = lado * 0.165
        draw.ellipse((cx - r_furo, cy - r_furo, cx + r_furo, cy + r_furo), fill=(0, 0, 0, 0))
        reduzida = img.resize((tam_px, tam_px), REAMOSTRAGEM_LANCZOS)
        foto = ImageTk.PhotoImage(reduzida)
        if len(self._gear_frames_cache) > 64:
            self._gear_frames_cache.clear()
        self._gear_frames_cache[chave] = foto
        return foto

    def desenhar(self):
        largura = self.winfo_width()
        altura = self.winfo_height()
        if largura < 6 or altura < 6:
            largura = altura = self._tamanho
        self.delete("all")
        p = self._progresso
        suave = 1.0 - (1.0 - p) * (1.0 - p)
        cor_base = misturar_cores(self._cor_fg, self._cor_hover, suave)
        cor_borda = misturar_cores(self._cor_borda, self._cor_borda_hover, suave)
        cor_icone = misturar_cores(self._cor_icone, self._cor_icone_hover, suave)
        pad = 2.0 + (0.6 if self._pressionado else -0.4 * suave)
        x1 = max(1.0, pad)
        y1 = max(1.0, pad)
        x2 = max(x1 + 4, largura - x1)
        y2 = max(y1 + 4, altura - y1)
        r = min(self._raio, (x2 - x1) / 2, (y2 - y1) / 2)
        pontos = _pontos_retangulo_arredondado(x1, y1, x2, y2, r)
        if self._em_foco and self._estado == "normal":
            cor_borda = "#0284c7"
            larg_borda = 2
        else:
            larg_borda = 1
        self.create_polygon(
            pontos,
            smooth=True,
            fill=cor_base,
            outline=cor_borda,
            width=larg_borda,
        )
        cx = largura / 2.0
        cy = altura / 2.0 + (0.5 if self._pressionado else 0.0)
        foto = self._obter_imagem_engrenagem(cor_icone, self._angulo, tam_px=18)
        if foto is not None:
            self._gear_photo_ref = foto
            self.create_image(cx, cy, image=foto, anchor="center")
        else:
            pts = self._pontos_engrenagem(
                cx, cy, r_ext=7.6, r_int=5.3, dentes=8, angulo_deg=self._angulo
            )
            self.create_polygon(pts, fill=cor_icone, outline="")
            self.create_oval(
                cx - 2.9, cy - 2.9, cx + 2.9, cy + 2.9, fill=cor_base, outline=""
            )
        if self._ativo_login:
            dx = x2 - 4.0
            dy = y1 + 4.0
            self.create_oval(
                dx - 4.0,
                dy - 4.0,
                dx + 4.0,
                dy + 4.0,
                fill=PALETA["primario"],
                outline=cor_base,
                width=1.5,
            )


class TemaMixin:
    """Estilização ttk, paleta de cores e ícone de ação."""

    def criar_icone_download(self):
        icone = tk.PhotoImage(width=32, height=32)
        icone.put("#159447", to=(4, 4, 27, 27))
        icone.put("#ffffff", to=(14, 7, 17, 20))
        icone.put("#ffffff", to=(10, 16, 21, 19))
        icone.put("#ffffff", to=(7, 19, 24, 22))
        icone.put("#ffffff", to=(7, 23, 24, 25))
        return icone

    def aplicar_tema(self):
        estilo = ttk.Style(self.janela)
        estilo.theme_use("clam")

        estilo.configure(
            ".",
            background=PALETA["bg"],
            foreground=PALETA["texto"],
            font=(FAMILIA_FONTE, 9),
        )
        estilo.configure("TFrame", background=PALETA["bg"])
        estilo.configure("Card.TFrame", background=PALETA["card"], relief="flat")
        estilo.configure(
            "Header.TLabel",
            background=PALETA["card"],
            foreground=PALETA["texto"],
            font=(FAMILIA_FONTE, 10, "bold"),
        )
        estilo.configure(
            "SubTitle.TLabel",
            background=PALETA["card"],
            foreground=PALETA["texto_sec"],
            font=(FAMILIA_FONTE, 8),
        )
        estilo.configure(
            "Info.TLabel",
            background=PALETA["card"],
            foreground=PALETA["texto_sec"],
            font=(FAMILIA_FONTE, 9),
        )
        estilo.configure(
            "BgInfo.TLabel",
            background=PALETA["bg"],
            foreground=PALETA["texto_sec"],
            font=(FAMILIA_FONTE, 9),
        )
        estilo.configure(
            "Status.TLabel",
            background=PALETA["card"],
            foreground=PALETA["texto_sec"],
            padding=(12, 7),
            font=(FAMILIA_FONTE, 9),
        )
        estilo.configure(
            "Primary.TButton",
            background=PALETA["primario"],
            foreground="#ffffff",
            padding=(14, 7),
            relief="flat",
            borderwidth=0,
            font=(FAMILIA_FONTE, 9, "bold"),
        )
        estilo.map(
            "Primary.TButton",
            background=[("active", PALETA["primario_hover"]), ("disabled", "#94a3b8")],
            foreground=[("disabled", "#ffffff")],
        )
        estilo.configure(
            "Secondary.TButton",
            background=PALETA["btn_sec"],
            foreground=PALETA["texto"],
            bordercolor=PALETA["borda_campo"],
            padding=(10, 6),
            relief="solid",
            font=(FAMILIA_FONTE, 9),
        )
        estilo.map(
            "Secondary.TButton",
            background=[
                ("active", PALETA["btn_sec_hover"]),
                ("disabled", PALETA["campo_desabilitado"]),
            ],
            foreground=[("disabled", PALETA["texto_suave"])],
        )
        estilo.configure(
            "Card.TCheckbutton",
            background=PALETA["card"],
            foreground=PALETA["texto"],
            font=(FAMILIA_FONTE, 9),
        )
        estilo.map("Card.TCheckbutton", background=[("active", PALETA["card"])])

        estilo.configure(
            "TEntry",
            fieldbackground=PALETA["campo_bg"],
            foreground=PALETA["texto"],
            bordercolor=PALETA["borda_campo"],
            lightcolor=PALETA["campo_bg"],
            darkcolor=PALETA["campo_bg"],
            insertcolor=PALETA["texto"],
            padding=(8, 6),
        )
        estilo.map(
            "TEntry",
            fieldbackground=[("disabled", PALETA["campo_desabilitado"])],
            foreground=[("disabled", PALETA["texto_suave"])],
        )
        estilo.configure(
            "TCombobox",
            fieldbackground=PALETA["campo_bg"],
            background=PALETA["campo_bg"],
            foreground=PALETA["texto"],
            bordercolor=PALETA["borda_campo"],
            lightcolor=PALETA["campo_bg"],
            darkcolor=PALETA["campo_bg"],
            arrowcolor=PALETA["texto"],
            padding=(8, 6),
        )
        estilo.map(
            "TCombobox",
            fieldbackground=[
                ("readonly", PALETA["campo_bg"]),
                ("active", PALETA["campo_bg"]),
                ("disabled", PALETA["campo_desabilitado"]),
            ],
            background=[
                ("readonly", PALETA["campo_bg"]),
                ("active", PALETA["campo_bg"]),
                ("disabled", PALETA["campo_desabilitado"]),
            ],
            foreground=[
                ("readonly", PALETA["texto"]),
                ("disabled", PALETA["texto_suave"]),
            ],
            selectbackground=[("readonly", PALETA["campo_bg"])],
            selectforeground=[("readonly", PALETA["texto"])],
        )
        estilo.configure(
            "TSpinbox",
            fieldbackground=PALETA["campo_bg"],
            background=PALETA["campo_bg"],
            foreground=PALETA["texto"],
            bordercolor=PALETA["borda_campo"],
            arrowcolor=PALETA["texto"],
            padding=(6, 4),
        )

        estilo.configure(
            "Treeview",
            background=PALETA["card"],
            fieldbackground=PALETA["card"],
            foreground=PALETA["texto"],
            bordercolor=PALETA["borda"],
            rowheight=27,
            font=(FAMILIA_FONTE, 9),
        )
        estilo.configure(
            "Treeview.Heading",
            background=PALETA["heading_bg"],
            foreground=PALETA["texto_sec"],
            relief="flat",
            padding=(8, 6),
            font=(FAMILIA_FONTE, 9, "bold"),
        )
        estilo.map(
            "Treeview",
            background=[("selected", PALETA["selecao_bg"])],
            foreground=[("selected", PALETA["selecao_fg"])],
        )
        estilo.configure(
            "Horizontal.TProgressbar",
            background=PALETA["primario"],
            foreground=PALETA["primario"],
            troughcolor=PALETA["neutro"],
            borderwidth=0,
            thickness=8,
        )

        self.janela.configure(background=PALETA["bg"])
        self.janela.option_add("*TCombobox*Listbox*Background", PALETA["campo_bg"])
        self.janela.option_add("*TCombobox*Listbox*Foreground", PALETA["texto"])
        self.janela.option_add("*TCombobox*Listbox*SelectBackground", PALETA["selecao_bg"])
        self.janela.option_add("*TCombobox*Listbox*SelectForeground", PALETA["selecao_fg"])

    def _criar_secao_card(self, parent, padx=14, pady=12):
        card = tk.Frame(
            parent,
            bg=PALETA["card"],
            highlightbackground=PALETA["borda"],
            highlightthickness=1,
            bd=0,
        )
        interno = ttk.Frame(card, style="Card.TFrame", padding=(padx, pady))
        interno.pack(fill="both", expand=True)
        self._cards_secao.append(card)
        return card, interno

    def _atualizar_cores_visuais(self):
        if hasattr(self, "barra_topo"):
            self.barra_topo.configure(bg=PALETA["card"])
        for frame_borda in self._frames_borda:
            frame_borda.configure(bg=PALETA["borda"])
        for card in self._cards_secao:
            card.configure(bg=PALETA["card"], highlightbackground=PALETA["borda"])
        for lbl in self._labels_tema:
            lbl.configure(bg=PALETA["card"], fg=PALETA["texto"])
        if hasattr(self, "card_info"):
            self.card_info.configure(bg=PALETA["card"])
        if hasattr(self, "card_conteudo"):
            self.card_conteudo.configure(bg=PALETA["card"])
        if hasattr(self, "tabela"):
            self.tabela.tag_configure(
                "video",
                background=PALETA["tag_video_bg"],
                foreground=PALETA["tag_video_fg"],
            )
            self.tabela.tag_configure(
                "audio",
                background=PALETA["tag_audio_bg"],
                foreground=PALETA["tag_audio_fg"],
            )
            self.tabela.tag_configure(
                "converter",
                background=PALETA["tag_conv_bg"],
                foreground=PALETA["tag_conv_fg"],
            )
        if hasattr(self, "lista"):
            self.lista.tag_configure(
                "ok",
                background=PALETA["tag_ok_bg"],
                foreground=PALETA["tag_ok_fg"],
            )
            self.lista.tag_configure(
                "andamento",
                background=PALETA["tag_and_bg"],
                foreground=PALETA["tag_and_fg"],
            )
            self.lista.tag_configure(
                "erro",
                background=PALETA["tag_err_bg"],
                foreground=PALETA["tag_err_fg"],
            )
            self.lista.tag_configure(
                "pausado",
                background=PALETA["tag_pau_bg"],
                foreground=PALETA["tag_pau_fg"],
            )
        if hasattr(self, "iniciar"):
            self.iniciar.configure(
                fg_color=PALETA["primario"],
                hover_color=PALETA["primario_hover"],
                cor_fundo=PALETA["card"],
            )
            self.pausar.configure(
                fg_color=PALETA["escuro"],
                hover_color=PALETA["escuro_hover"],
                cor_fundo=PALETA["card"],
            )
            self.cancelar.configure(
                fg_color=PALETA["perigo"],
                hover_color=PALETA["perigo_hover"],
                cor_fundo=PALETA["card"],
            )
        if hasattr(self, "log"):
            self.log.configure(
                background=PALETA["console_bg"],
                foreground=PALETA["console_fg"],
                insertbackground=PALETA["console_fg"],
            )

