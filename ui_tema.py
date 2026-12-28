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

PALETA_CLARA = {
    "bg": "#f3f5f8",
    "card": "#ffffff",
    "borda": "#d0d7de",
    "borda_campo": "#d0d7de",
    "borda_campo_hover": "#b8c0c8",
    "foco": "#0969da",
    "texto": "#24292f",
    "texto_sec": "#57606a",
    "texto_suave": "#6e7781",
    "primario": "#159447",
    "primario_hover": "#117a3b",
    "primario_active": "#0e6631",
    "escuro": "#24292f",
    "escuro_hover": "#1b1f24",
    "perigo": "#cf222e",
    "perigo_hover": "#a40e26",
    "neutro": "#e2e8f0",
    "neutro_hover": "#cbd5e1",
    "campo_bg": "#ffffff",
    "campo_desabilitado": "#f6f8fa",
    "btn_sec": "#f6f8fa",
    "btn_sec_hover": "#eef1f4",
    "btn_sec_active": "#e6eaee",
    "heading_bg": "#f6f8fa",
    "console_bg": "#f6f8fa",
    "console_fg": "#24292f",
    "selecao_bg": "#ddf4ff",
    "selecao_fg": "#24292f",
    "sombra": "#e2e8f0",
    "tab_bg": "#eaeef2",
    "tab_sel_bg": "#ffffff",
    "tag_video_bg": "#ffffff",
    "tag_video_fg": "#24292f",
    "tag_audio_bg": "#dafbe1",
    "tag_audio_fg": "#116329",
    "tag_conv_bg": "#fff8c5",
    "tag_conv_fg": "#7d4e00",
    "tag_ok_bg": "#ffffff",
    "tag_ok_fg": "#57606a",
    "tag_and_bg": "#ffffff",
    "tag_and_fg": "#0969da",
    "tag_err_bg": "#ffebe9",
    "tag_err_fg": "#a40e26",
    "tag_pau_bg": "#fff8c5",
    "tag_pau_fg": "#7d4e00",
    "badge_ok_bg": "#dafbe1",
    "badge_ok_fg": "#116329",
    "badge_off_bg": "#f6f8fa",
    "badge_off_fg": "#57606a",
    "badge_warn_bg": "#fff8c5",
    "badge_warn_fg": "#7d4e00",
    "banner_warn_bg": "#fff8c5",
    "banner_warn_borda": "#d4a72c",
    "banner_warn_fg": "#4d2d00",
    "banner_info_bg": "#ddf4ff",
    "banner_info_borda": "#54aeff",
    "banner_info_fg": "#0a3069",
    "tooltip_bg": "#ffffff",
    "tooltip_fg": "#24292f",
}

PALETA_ESCURA = {
    "bg": "#0d1117",
    "card": "#161b22",
    "borda": "#30363d",
    "borda_campo": "#30363d",
    "borda_campo_hover": "#8b949e",
    "foco": "#58a6ff",
    "texto": "#e6edf3",
    "texto_sec": "#9198a1",
    "texto_suave": "#7d8590",
    "primario": "#238636",
    "primario_hover": "#2ea043",
    "primario_active": "#1e6f2e",
    "escuro": "#30363d",
    "escuro_hover": "#3c444d",
    "perigo": "#da3633",
    "perigo_hover": "#f85149",
    "neutro": "#21262d",
    "neutro_hover": "#30363d",
    "campo_bg": "#0d1117",
    "campo_desabilitado": "#161b22",
    "btn_sec": "#21262d",
    "btn_sec_hover": "#30363d",
    "btn_sec_active": "#3a424c",
    "heading_bg": "#21262d",
    "console_bg": "#0d1117",
    "console_fg": "#e6edf3",
    "selecao_bg": "#1f3a5f",
    "selecao_fg": "#e6edf3",
    "sombra": "#010409",
    "tab_bg": "#0d1117",
    "tab_sel_bg": "#161b22",
    "tag_video_bg": "#161b22",
    "tag_video_fg": "#e6edf3",
    "tag_audio_bg": "#12261e",
    "tag_audio_fg": "#56d364",
    "tag_conv_bg": "#2e2410",
    "tag_conv_fg": "#e3b341",
    "tag_ok_bg": "#161b22",
    "tag_ok_fg": "#9198a1",
    "tag_and_bg": "#161b22",
    "tag_and_fg": "#58a6ff",
    "tag_err_bg": "#36181a",
    "tag_err_fg": "#ff7b72",
    "tag_pau_bg": "#2e2410",
    "tag_pau_fg": "#e3b341",
    "badge_ok_bg": "#12261e",
    "badge_ok_fg": "#56d364",
    "badge_off_bg": "#21262d",
    "badge_off_fg": "#9198a1",
    "badge_warn_bg": "#2e2410",
    "badge_warn_fg": "#e3b341",
    "banner_warn_bg": "#2e2410",
    "banner_warn_borda": "#9e6a03",
    "banner_warn_fg": "#f0c969",
    "banner_info_bg": "#0c2d6b",
    "banner_info_borda": "#1f6feb",
    "banner_info_fg": "#a5d6ff",
    "tooltip_bg": "#1f242c",
    "tooltip_fg": "#e6edf3",
}

PALETA = dict(PALETA_CLARA)
_TEMA_ATUAL = "claro"


def normalizar_tema(nome):
    valor = str(nome or "").strip().lower()
    return "escuro" if valor in ("escuro", "dark") else "claro"


def obter_tema_atual():
    return _TEMA_ATUAL


def aplicar_paleta(nome):
    """Atualiza PALETA no local para que todos os módulos reflitam modo claro/escuro."""
    global _TEMA_ATUAL
    alvo = normalizar_tema(nome)
    _TEMA_ATUAL = alvo
    fonte = PALETA_ESCURA if alvo == "escuro" else PALETA_CLARA
    PALETA.clear()
    PALETA.update(fonte)
    return alvo


def _deve_reduzir_movimento():
    """Detecta preferência de reduzir movimento do sistema (Windows SPI_GETCLIENTAREAANIMATION)."""
    if os.name != "nt":
        return False
    try:
        import ctypes
        ativo = ctypes.c_int(1)
        # SPI_GETCLIENTAREAANIMATION = 0x1042
        ok = ctypes.windll.user32.SystemParametersInfoW(0x1042, 0, ctypes.byref(ativo), 0)
        if ok:
            return not bool(ativo.value)
    except Exception:
        pass
    return False



class BotaoAcao(tk.Canvas):
    """Botão arredondado leve com micro-zoom suave ao passar o mouse e toque ao clicar."""

    def __init__(
        self,
        parent,
        text="",
        command=None,
        fg_color="#159447",
        hover_color="#117a3b",
        active_color="",
        text_color="#ffffff",
        border_color="",
        border_hover_color="",
        cor_fundo=PALETA["card"],
        state="normal",
        font=None,
        height=32,
        radius=6,
        padding_x=20,
        min_width=76,
        icon_name="",
        icon_size=15,
        **kwargs,
    ):
        self._font = font or (FAMILIA_FONTE, 9, "bold")
        self._texto = text
        self._comando = command
        self._cor_fg = fg_color
        self._cor_hover = hover_color
        self._cor_active = active_color
        self._cor_texto = text_color
        self._cor_borda = border_color
        self._cor_borda_hover = border_hover_color or border_color
        self._cor_fundo = cor_fundo
        self._estado = state
        self._altura = height
        self._raio = radius
        self._padding_x = padding_x
        self._min_width_base = min_width
        self._icon_name = icon_name
        self._icon_size = icon_size
        self._icon_cache = {}
        self._icon_photo_ref = None
        self._box_cache = {}
        self._box_photo_ref = None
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
        extra_icone = (self._icon_size + 6) if self._icon_name else 0
        return max(self._min_width_base, largura_texto + self._padding_x + extra_icone)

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
            self._box_cache.clear()
        if "fg_color" in kwargs:
            self._cor_fg = kwargs.pop("fg_color")
            self._box_cache.clear()
        if "hover_color" in kwargs:
            self._cor_hover = kwargs.pop("hover_color")
            self._box_cache.clear()
        if "active_color" in kwargs:
            self._cor_active = kwargs.pop("active_color")
            self._box_cache.clear()
        if "text_color" in kwargs:
            self._cor_texto = kwargs.pop("text_color")
        if "border_color" in kwargs:
            self._cor_borda = kwargs.pop("border_color")
            self._box_cache.clear()
        if "border_hover_color" in kwargs:
            self._cor_borda_hover = kwargs.pop("border_hover_color")
            self._box_cache.clear()
        if "icon_name" in kwargs:
            self._icon_name = kwargs.pop("icon_name")
            self._icon_cache.clear()
            self._largura_min = self._calcular_largura_minima()
            kwargs.setdefault("width", self._largura_min)
        if kwargs:
            super().configure(**kwargs)
        self.desenhar()

    config = configure

    @staticmethod
    def _hex_rgba(cor_hex, alpha=255):
        h = cor_hex.lstrip("#")
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)

    def _obter_imagem_caixa(self, largura, altura, cor_fill, cor_borda, larg_borda, pad_ext=0.0):
        if not PIL_DISPONIVEL or Image is None or ImageDraw is None or ImageTk is None:
            return None
        pad_q = round(max(0.0, float(pad_ext)), 1)
        chave = (largura, altura, cor_fill, cor_borda, larg_borda, self._raio, self._cor_fundo, pad_q)
        if chave in self._box_cache:
            return self._box_cache[chave]
        escala = 4
        w = largura * escala
        h = altura * escala
        img = Image.new("RGBA", (w, h), self._hex_rgba(self._cor_fundo, 255))
        draw = ImageDraw.Draw(img)
        stroke = max(0, larg_borda * escala)
        margem = int(round(pad_q * escala))
        off_s = stroke // 2 if stroke else 0
        x1 = margem + off_s
        y1 = margem + off_s
        x2 = max(x1 + escala * 4, w - 1 - margem - off_s)
        y2 = max(y1 + escala * 4, h - 1 - margem - off_s)
        raio = min(self._raio * escala, max(0, (x2 - x1) // 2), max(0, (y2 - y1) // 2))
        if stroke > 0 and cor_borda:
            draw.rounded_rectangle(
                (x1, y1, x2, y2),
                radius=raio,
                fill=self._hex_rgba(cor_fill, 255),
                outline=self._hex_rgba(cor_borda, 255),
                width=stroke,
            )
        else:
            draw.rounded_rectangle(
                (x1, y1, x2, y2),
                radius=raio,
                fill=self._hex_rgba(cor_fill, 255),
            )
        reduzida = img.resize((largura, altura), REAMOSTRAGEM_LANCZOS)
        foto = ImageTk.PhotoImage(reduzida)
        if len(self._box_cache) > 96:
            self._box_cache.clear()
        self._box_cache[chave] = foto
        return foto

    def desenhar(self):
        largura = self.winfo_width()
        altura = self.winfo_height()
        if largura < 6 or altura < 6:
            largura, altura = self._largura_min, self._altura
        self.delete("all")
        if self._estado == "disabled":
            cor_base = PALETA["campo_desabilitado"]
            cor_texto = PALETA["texto_suave"]
            cor_borda = PALETA["borda"]
            pad_zoom = 2.0
        else:
            p = self._progresso_hover
            suave = 1.0 - (1.0 - p) * (1.0 - p)
            if self._pressionado and self._cor_active:
                cor_base = self._cor_active
                cor_borda = self._cor_borda_hover or self._cor_borda
            else:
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
            pad_zoom = calcular_padding_zoom(
                p,
                pressionado=self._pressionado,
                pad_repouso=2.0,
                pad_hover=0.0,
                pad_press=1.2,
            )
        if self._em_foco and self._estado == "normal":
            cor_borda = PALETA["foco"]
            larg_borda = 2
        else:
            larg_borda = 1 if cor_borda else 0

        foto_box = self._obter_imagem_caixa(
            largura, altura, cor_base, cor_borda, larg_borda, pad_ext=pad_zoom
        )
        if foto_box is not None:
            self._box_photo_ref = foto_box
            self.create_image(0, 0, image=foto_box, anchor="nw")
        else:
            pad_fb = pad_zoom + (1.0 if larg_borda else 0.0)
            x2 = max(pad_fb + 4, largura - pad_fb)
            y2 = max(pad_fb + 4, altura - pad_fb)
            r = min(self._raio, (x2 - pad_fb) / 2, (y2 - pad_fb) / 2)
            pontos = _pontos_retangulo_arredondado(pad_fb, pad_fb, x2, y2, r)
            self.create_polygon(
                pontos,
                smooth=True,
                fill=cor_base,
                outline=cor_borda,
                width=larg_borda,
            )
        desloc_y = 0.5 if self._pressionado and self._estado == "normal" else 0.0
        if self._icon_name and self._texto:
            try:
                fonte_med = tkfont.Font(font=self._font)
                larg_txt = fonte_med.measure(self._texto)
            except tk.TclError:
                larg_txt = len(self._texto) * 7
            gap = 6
            larg_total = self._icon_size + gap + larg_txt
            x_inicio = (largura - larg_total) / 2.0
            cx_ico = x_inicio + self._icon_size / 2.0
            cy_ico = altura / 2.0 + desloc_y
            foto_ico = _renderizar_icone_lucide_pil(
                self._icon_name, cor_texto, tam_px=self._icon_size, cache=self._icon_cache
            )
            if foto_ico is not None:
                self._icon_photo_ref = foto_ico
                self.create_image(cx_ico, cy_ico, image=foto_ico, anchor="center")
            else:
                _desenhar_icone_lucide_canvas(
                    self, self._icon_name, cx_ico, cy_ico, self._icon_size, cor_texto
                )
            self.create_text(
                x_inicio + self._icon_size + gap + larg_txt / 2.0,
                altura / 2.0 + desloc_y,
                text=self._texto,
                fill=cor_texto,
                font=self._font,
            )
        else:
            self.create_text(
                largura / 2,
                altura / 2 + desloc_y,
                text=self._texto,
                fill=cor_texto,
                font=self._font,
            )



# Caminho SVG exato do ícone Lucide "settings" (viewBox 0 0 24 24, stroke-width 2, sem preenchimento)
_LUCIDE_SETTINGS_PATH = (
    "M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25"
    "a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73"
    "l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09"
    "a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08"
    "a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44"
    "a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08"
    "a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08"
    "a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09"
    "a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08"
    "a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"
)


def _cubic_bezier_ease(t, x1=0.4, y1=0.0, x2=0.2, y2=1.0):
    """Calcula cubic-bezier(x1, y1, x2, y2) equivalente ao transition CSS."""
    t = max(0.0, min(1.0, float(t)))
    if t == 0.0 or t == 1.0:
        return t
    u = t
    for _ in range(8):
        inv = 1.0 - u
        x = 3.0 * inv * inv * u * x1 + 3.0 * inv * u * u * x2 + u * u * u
        dx = (
            3.0 * inv * inv * x1
            + 6.0 * inv * u * (x2 - x1)
            + 3.0 * u * u * (1.0 - x2)
        )
        if abs(dx) < 1e-6:
            break
        u = max(0.0, min(1.0, u - (x - t) / dx))
    inv = 1.0 - u
    return 3.0 * inv * inv * u * y1 + 3.0 * inv * u * u * y2 + u * u * u


def _svg_arc_para_pontos(x1, y1, r, large_arc, sweep, x2, y2, passos=14):
    """Converte um arco circular SVG (rx == ry == r) em pontos intermediários."""
    dx = (x1 - x2) / 2.0
    dy = (y1 - y2) / 2.0
    d2 = dx * dx + dy * dy
    if d2 < 1e-12:
        return [(x2, y2)]
    d = math.sqrt(d2)
    r_ef = max(r, d)
    h = math.sqrt(max(0.0, r_ef * r_ef - d2))
    mx = (x1 + x2) / 2.0
    my = (y1 + y2) / 2.0
    ux = dy / d
    uy = -dx / d
    sinal = -1.0 if (large_arc == sweep) else 1.0
    cx = mx + sinal * h * ux
    cy = my + sinal * h * uy
    a1 = math.atan2(y1 - cy, x1 - cx)
    a2 = math.atan2(y2 - cy, x2 - cx)
    delta = a2 - a1
    if sweep and delta < 0:
        delta += 2.0 * math.pi
    elif not sweep and delta > 0:
        delta -= 2.0 * math.pi
    pts = []
    for i in range(1, passos + 1):
        ang = a1 + delta * (i / float(passos))
        pts.append((cx + r_ef * math.cos(ang), cy + r_ef * math.sin(ang)))
    return pts


def _amostrar_lucide_settings(escala=1.0, desloc_x=0.0, desloc_y=0.0, angulo_deg=0.0):
    """Amostra o contorno externo exato do ícone Lucide 'settings' (viewBox 0 0 24 24)."""
    import re as _re

    tokens = _re.findall(r"[MmHhVvLlAaZz]|-?(?:\d+\.\d+|\d+|\.\d+)", _LUCIDE_SETTINGS_PATH)
    pts = []
    idx = 0
    cmd = ""
    x = y = x0 = y0 = 0.0
    while idx < len(tokens):
        tok = tokens[idx]
        if tok.isalpha():
            cmd = tok
            idx += 1
            if cmd in ("z", "Z"):
                pts.append((x0, y0))
                x, y = x0, y0
            continue
        if cmd == "M":
            x, y = float(tokens[idx]), float(tokens[idx + 1])
            x0, y0 = x, y
            pts.append((x, y))
            idx += 2
            cmd = "L"
        elif cmd == "h":
            x += float(tokens[idx])
            pts.append((x, y))
            idx += 1
        elif cmd == "v":
            y += float(tokens[idx])
            pts.append((x, y))
            idx += 1
        elif cmd == "V":
            y = float(tokens[idx])
            pts.append((x, y))
            idx += 1
        elif cmd == "l":
            x += float(tokens[idx])
            y += float(tokens[idx + 1])
            pts.append((x, y))
            idx += 2
        elif cmd == "L":
            x, y = float(tokens[idx]), float(tokens[idx + 1])
            pts.append((x, y))
            idx += 2
        elif cmd == "a":
            rx = float(tokens[idx])
            large = int(float(tokens[idx + 3]))
            sweep = int(float(tokens[idx + 4]))
            nx = x + float(tokens[idx + 5])
            ny = y + float(tokens[idx + 6])
            pts.extend(_svg_arc_para_pontos(x, y, rx, large, sweep, nx, ny))
            x, y = nx, ny
            idx += 7
        else:
            idx += 1

    rad = math.radians(angulo_deg)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)
    saida = []
    for px, py in pts:
        rx = px - 12.0
        ry = py - 12.0
        gx = rx * cos_a - ry * sin_a + 12.0
        gy = rx * sin_a + ry * cos_a + 12.0
        saida.append((gx * escala + desloc_x, gy * escala + desloc_y))
    return saida


# Caminhos vetoriais unificados do conjunto Lucide (viewBox 0 0 24 24, stroke-width 2, sem preenchimento)
_LUCIDE_ICONES = {
    "history": (
        "M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8",
        "M3 3v5h5",
        "M12 7v5l4 2",
    ),
    "folder": (
        "M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z",
    ),
    "folder-open": (
        "M6 14l1.5-2.9A2 2 0 0 1 9.24 10H20a2 2 0 0 1 1.94 2.5l-1.54 6a2 2 0 0 1-1.95 1.5H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h3.9a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H18a2 2 0 0 1 2 2v2",
    ),
    "clipboard": (
        "M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2",
        "M9 2h6a1 1 0 0 1 1 1v2a1 1 0 0 1-1 1H9a1 1 0 0 1-1-1V3a1 1 0 0 1 1-1z",
    ),
    "x": (
        "M18 6 6 18",
        "m6 6 12 12",
    ),
    "plus": (
        "M5 12h14",
        "M12 5v14",
    ),
    "file-text": (
        "M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z",
        "M14 2v4a2 2 0 0 0 2 2h4",
        "M10 9H8",
        "M16 13H8",
        "M16 17H8",
    ),
    "list-plus": (
        "M11 12H3",
        "M16 6H3",
        "M16 18H3",
        "M18 9v6",
        "M21 12h-6",
    ),
    "sliders-horizontal": (
        "M21 4h-7",
        "M10 4H3",
        "M21 12h-9",
        "M8 12H3",
        "M21 20h-5",
        "M12 20H3",
        "M14 2v4",
        "M8 10v4",
        "M16 18v4",
    ),
    "rotate-cw": (
        "M21 12a9 9 0 1 1-2.64-6.36L21 8",
        "M21 3v5h-5",
    ),
    "trash-2": (
        "M3 6h18",
        "M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6",
        "M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2",
        "M10 11v6",
        "M14 11v6",
    ),
    "play": (
        "M6 4l14 8-14 8V4Z",
    ),
    "pause": (
        "M6 4h4v16H6z",
        "M14 4h4v16h-4z",
    ),
    "square": (
        "M6 4h12a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z",
    ),
    "refresh-cw": (
        "M3 12a9 9 0 0 1 15.36-6.36L21 8",
        "M21 3v5h-5",
        "M21 12a9 9 0 0 1-15.36 6.36L3 16",
        "M3 21v-5h5",
    ),
    "download": (
        "M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4",
        "M7 10l5 5 5-5",
        "M12 15V3",
    ),
}


def _amostrar_subpath_svg(path_str):
    """Converte um path SVG simples (M/m, H/h, V/v, L/l, A/a, z/Z) em lista de pontos."""
    import re as _re

    tokens = _re.findall(r"[MmHhVvLlAaZz]|-?(?:\d+\.\d+|\d+|\.\d+)", path_str)
    pts = []
    idx = 0
    cmd = ""
    x = y = x0 = y0 = 0.0
    while idx < len(tokens):
        tok = tokens[idx]
        if tok.isalpha():
            cmd = tok
            idx += 1
            if cmd in ("z", "Z"):
                pts.append((x0, y0))
                x, y = x0, y0
            continue
        if cmd == "M":
            x, y = float(tokens[idx]), float(tokens[idx + 1])
            x0, y0 = x, y
            pts.append((x, y))
            idx += 2
            cmd = "L"
        elif cmd == "m":
            x += float(tokens[idx])
            y += float(tokens[idx + 1])
            x0, y0 = x, y
            pts.append((x, y))
            idx += 2
            cmd = "l"
        elif cmd == "H":
            x = float(tokens[idx])
            pts.append((x, y))
            idx += 1
        elif cmd == "h":
            x += float(tokens[idx])
            pts.append((x, y))
            idx += 1
        elif cmd == "v":
            y += float(tokens[idx])
            pts.append((x, y))
            idx += 1
        elif cmd == "V":
            y = float(tokens[idx])
            pts.append((x, y))
            idx += 1
        elif cmd == "l":
            x += float(tokens[idx])
            y += float(tokens[idx + 1])
            pts.append((x, y))
            idx += 2
        elif cmd == "L":
            x, y = float(tokens[idx]), float(tokens[idx + 1])
            pts.append((x, y))
            idx += 2
        elif cmd == "a":
            rx = float(tokens[idx])
            large = int(float(tokens[idx + 3]))
            sweep = int(float(tokens[idx + 4]))
            nx = x + float(tokens[idx + 5])
            ny = y + float(tokens[idx + 6])
            pts.extend(_svg_arc_para_pontos(x, y, rx, large, sweep, nx, ny))
            x, y = nx, ny
            idx += 7
        elif cmd == "A":
            rx = float(tokens[idx])
            large = int(float(tokens[idx + 3]))
            sweep = int(float(tokens[idx + 4]))
            nx = float(tokens[idx + 5])
            ny = float(tokens[idx + 6])
            pts.extend(_svg_arc_para_pontos(x, y, rx, large, sweep, nx, ny))
            x, y = nx, ny
            idx += 7
        else:
            idx += 1
    return pts


def _renderizar_icone_lucide_pil(nome, cor_hex, tam_px=16, cache=None):
    """Renderiza qualquer ícone Lucide do conjunto unificado com supersampling 12x."""
    if not PIL_DISPONIVEL or Image is None or ImageDraw is None or ImageTk is None:
        return None
    subpaths = _LUCIDE_ICONES.get(nome)
    if not subpaths:
        return None
    chave = (nome, cor_hex, tam_px)
    if cache is not None and chave in cache:
        return cache[chave]
    escala = 12
    lado = tam_px * escala
    fator = lado / 24.0
    stroke_w = max(2, int(round(2.0 * fator)))
    r_cap = stroke_w / 2.0
    img = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    h = cor_hex.lstrip("#")
    cor_rgba = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
    for sp in subpaths:
        pts = [(px * fator, py * fator) for px, py in _amostrar_subpath_svg(sp)]
        if len(pts) >= 2:
            draw.line(pts, fill=cor_rgba, width=stroke_w)
            for gx, gy in pts:
                draw.ellipse((gx - r_cap, gy - r_cap, gx + r_cap, gy + r_cap), fill=cor_rgba)
    reduzida = img.resize((tam_px, tam_px), REAMOSTRAGEM_LANCZOS)
    foto = ImageTk.PhotoImage(reduzida)
    if cache is not None:
        if len(cache) > 64:
            cache.clear()
        cache[chave] = foto
    return foto


def _desenhar_icone_lucide_canvas(canvas, nome, cx, cy, tam_px, cor_hex):
    """Fallback vetorial direto no tk.Canvas caso Pillow não esteja instalado."""
    subpaths = _LUCIDE_ICONES.get(nome)
    if not subpaths:
        return
    fator = tam_px / 24.0
    dx = cx - tam_px / 2.0
    dy = cy - tam_px / 2.0
    for sp in subpaths:
        pts = _amostrar_subpath_svg(sp)
        flat = [v for px, py in pts for v in (px * fator + dx, py * fator + dy)]
        if len(flat) >= 4:
            canvas.create_line(
                *flat,
                fill=cor_hex,
                width=max(1.2, 2.0 * fator),
                capstyle="round",
                joinstyle="round",
            )


class BotaoEngrenagem(tk.Canvas):
    """Botão de ícone Lucide 'settings' (contorno), estático por padrão e acessível."""

    def __init__(
        self,
        parent,
        command=None,
        fg_color="#f6f8fa",
        hover_color="#eef1f4",
        active_color="#e6eaee",
        icon_color="#24292f",
        icon_hover_color="#24292f",
        border_color="#d0d7de",
        border_hover_color="#b8c0c8",
        cor_fundo=PALETA["card"],
        size=32,
        radius=6,
        icon_size=16,
        tooltip="Configurações",
        animar_rotacao=False,
        **kwargs,
    ):
        self._comando = command
        self._cor_fg = fg_color
        self._cor_hover = hover_color
        self._cor_active = active_color
        self._cor_icone = icon_color
        self._cor_icone_hover = icon_hover_color
        self._cor_borda = border_color
        self._cor_borda_hover = border_hover_color
        self._cor_fundo = cor_fundo
        self._tamanho = size
        self._raio = radius
        self._icon_size = icon_size
        self._tooltip_texto = tooltip
        self._animar_rotacao = bool(animar_rotacao) and not _deve_reduzir_movimento()
        self._tooltip_id = None
        self._tooltip_win = None
        self._em_hover = False
        self._pressionado = False
        self._em_foco = False
        self._ativo_login = False
        self._estado = "normal"
        self._progresso_rot = 0.0
        self._progresso_cor = 0.0
        self._angulo = 0.0
        self._anim_id = None
        self._ultimo_tick = None
        self._gear_frames_cache = {}
        self._box_cache = {}
        self._gear_photo_ref = None
        self._box_photo_ref = None
        self._contorno_base = _amostrar_lucide_settings(escala=1.0, angulo_deg=0.0)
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
        self.bind("<Destroy>", self._ao_destruir)
        self.desenhar()

    def _ao_destruir(self, _evento=None):
        self._cancelar_animacao()
        self._esconder_tooltip()

    def _cancelar_animacao(self):
        if self._anim_id is not None:
            try:
                self.after_cancel(self._anim_id)
            except tk.TclError:
                pass
            self._anim_id = None
        self._ultimo_tick = None

    def _agendar_animacao(self):
        if self._anim_id is None:
            import time as _time
            self._ultimo_tick = _time.monotonic()
            self._anim_id = self.after(16, self._passo_animacao)

    def _passo_animacao(self):
        import time as _time
        self._anim_id = None
        agora = _time.monotonic()
        dt = min(0.05, max(0.008, agora - (self._ultimo_tick or agora)))
        self._ultimo_tick = agora

        alvo = 1.0 if (self._em_hover and self._estado == "normal") else 0.0
        if self._animar_rotacao:
            passo_rot = dt / 0.5
            if self._progresso_rot < alvo:
                self._progresso_rot = min(alvo, self._progresso_rot + passo_rot)
            elif self._progresso_rot > alvo:
                self._progresso_rot = max(alvo, self._progresso_rot - passo_rot)
            ease = _cubic_bezier_ease(self._progresso_rot, 0.4, 0.0, 0.2, 1.0)
            self._angulo = 90.0 * ease
        else:
            self._progresso_rot = alvo
            self._angulo = 0.0
        passo_cor = dt / 0.15

        if self._progresso_cor < alvo:
            self._progresso_cor = min(alvo, self._progresso_cor + passo_cor)
        elif self._progresso_cor > alvo:
            self._progresso_cor = max(alvo, self._progresso_cor - passo_cor)

        try:
            self.desenhar()
            if self._progresso_rot != alvo or self._progresso_cor != alvo:
                self._anim_id = self.after(16, self._passo_animacao)
            else:
                self._ultimo_tick = None
        except tk.TclError:
            pass

    def _agendar_tooltip(self):
        self._cancelar_tooltip()
        if not self._tooltip_texto:
            return
        try:
            self._tooltip_id = self.after(360, self._mostrar_tooltip)
        except tk.TclError:
            pass

    def _cancelar_tooltip(self):
        if self._tooltip_id is not None:
            try:
                self.after_cancel(self._tooltip_id)
            except tk.TclError:
                pass
            self._tooltip_id = None

    @classmethod
    def _criar_imagem_tooltip_arredondada(
        cls, tw, th, raio=7.0, cor_fill="#ffffff", cor_borda="#b8c0c8", cor_fundo="#010203"
    ):
        """Gera um card arredondado via SDF com borda contínua de 1px sem falhas nos cantos."""
        cx = (tw - 1) / 2.0
        cy = (th - 1) / 2.0
        hw = (tw - 1) / 2.0
        hh = (th - 1) / 2.0
        r = min(float(raio), hw, hh)
        bg_rgb = cls._hex_rgba(cor_fundo, 255)[:3]
        border_rgb = cls._hex_rgba(cor_borda, 255)[:3]
        fill_rgb = cls._hex_rgba(cor_fill, 255)[:3]
        linhas = []
        pixels_flat = []
        for y in range(th):
            qy = abs(y - cy) - (hh - r)
            linha = []
            for x in range(tw):
                qx = abs(x - cx) - (hw - r)
                d = math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r
                if d > 0.45:
                    rgb = bg_rgb
                elif d >= -0.5:
                    rgb = border_rgb
                elif d >= -1.0:
                    t = (-0.5 - d) / 0.5
                    rgb = (
                        int(round(border_rgb[0] * (1.0 - t) + fill_rgb[0] * t)),
                        int(round(border_rgb[1] * (1.0 - t) + fill_rgb[1] * t)),
                        int(round(border_rgb[2] * (1.0 - t) + fill_rgb[2] * t)),
                    )
                else:
                    rgb = fill_rgb
                pixels_flat.append((rgb[0], rgb[1], rgb[2], 255))
                linha.append(f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}")
            linhas.append("{" + " ".join(linha) + "}")
        if PIL_DISPONIVEL and Image is not None and ImageTk is not None:
            img = Image.new("RGBA", (tw, th))
            img.putdata(pixels_flat)
            return ImageTk.PhotoImage(img)
        try:
            foto = tk.PhotoImage(width=tw, height=th)
            foto.put(" ".join(linhas))
            return foto
        except tk.TclError:
            return None

    def _mostrar_tooltip(self):
        self._tooltip_id = None
        if not self._em_hover or not self._tooltip_texto:
            return
        self._esconder_tooltip()
        try:
            win = tk.Toplevel(self)
            win.wm_overrideredirect(True)
            chroma = "#010203"
            transparente = False
            if os.name == "nt":
                try:
                    win.configure(bg=chroma)
                    win.wm_attributes("-transparentcolor", chroma)
                    transparente = True
                except tk.TclError:
                    transparente = False
            bg_canvas = chroma if transparente else PALETA["card"]
            if not transparente:
                win.configure(bg=bg_canvas)

            fonte_tip = (FAMILIA_FONTE, 8)
            try:
                f_med = tkfont.Font(font=fonte_tip)
                tw = max(48, f_med.measure(self._tooltip_texto) + 20)
                th = max(24, f_med.metrics("linespace") + 10)
            except tk.TclError:
                tw = max(48, len(self._tooltip_texto) * 6 + 20)
                th = 24

            canvas_tip = tk.Canvas(
                win,
                width=tw,
                height=th,
                bg=bg_canvas,
                bd=0,
                highlightthickness=0,
            )
            canvas_tip.pack()

            foto_tip = self._criar_imagem_tooltip_arredondada(
                tw,
                th,
                raio=7.0,
                cor_fill=PALETA["tooltip_bg"],
                cor_borda=PALETA["borda_campo_hover"],
                cor_fundo=chroma if transparente else PALETA["card"],
            )
            if foto_tip is not None:
                win._tip_photo_ref = foto_tip
                canvas_tip.create_image(0, 0, image=foto_tip, anchor="nw")
            else:
                pontos = _pontos_retangulo_arredondado(1.0, 1.0, tw - 1.0, th - 1.0, 7)
                canvas_tip.create_polygon(
                    pontos,
                    smooth=True,
                    fill=PALETA["tooltip_bg"],
                    outline=PALETA["borda_campo_hover"],
                    width=1,
                )

            canvas_tip.create_text(
                tw / 2.0,
                th / 2.0,
                text=self._tooltip_texto,
                font=fonte_tip,
                fill=PALETA["tooltip_fg"],
                anchor="center",
            )

            win.update_idletasks()
            # Alinha a borda direita do tooltip com o botão (deslocando para a esquerda)
            x = self.winfo_rootx() + self.winfo_width() - tw
            y = self.winfo_rooty() + self.winfo_height() + 6
            top = self.winfo_toplevel()
            if top is not None:
                min_x = top.winfo_rootx() + 8
                max_x = top.winfo_rootx() + top.winfo_width() - tw - 8
                if max_x >= min_x:
                    x = min(max(x, min_x), max_x)
            tela_w = self.winfo_screenwidth()
            tela_h = self.winfo_screenheight()
            if tela_w > tw + 16:
                x = min(max(x, 8), tela_w - tw - 8)
            else:
                x = max(0, x)
            if y + th + 8 > tela_h:
                y = self.winfo_rooty() - th - 6
            win.wm_geometry(f"{tw}x{th}+{int(x)}+{int(max(0, y))}")
            self._tooltip_win = win
        except tk.TclError:
            self._tooltip_win = None

    def _esconder_tooltip(self):
        self._cancelar_tooltip()
        if self._tooltip_win is not None:
            try:
                self._tooltip_win.destroy()
            except tk.TclError:
                pass
            self._tooltip_win = None

    def _ao_entrar(self, _evento):
        if self._estado != "normal":
            return
        self._em_hover = True
        self._agendar_animacao()
        self._agendar_tooltip()

    def _ao_sair(self, _evento):
        self._em_hover = False
        self._pressionado = False
        self._esconder_tooltip()
        self._agendar_animacao()

    def _ao_pressionar(self, _evento):
        if self._estado != "normal":
            return
        self._esconder_tooltip()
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
        self._ativo_login = bool(ativo)

    def configure(self, **kwargs):
        if "tooltip" in kwargs:
            self._tooltip_texto = kwargs.pop("tooltip")
        if "cor_fundo" in kwargs:
            self._cor_fundo = kwargs.pop("cor_fundo")
            kwargs["bg"] = self._cor_fundo
            self._box_cache.clear()
        if "fg_color" in kwargs:
            self._cor_fg = kwargs.pop("fg_color")
            self._box_cache.clear()
        if "hover_color" in kwargs:
            self._cor_hover = kwargs.pop("hover_color")
            self._box_cache.clear()
        if "active_color" in kwargs:
            self._cor_active = kwargs.pop("active_color")
            self._box_cache.clear()
        if "icon_color" in kwargs:
            self._cor_icone = kwargs.pop("icon_color")
            self._gear_frames_cache.clear()
        if "icon_hover_color" in kwargs:
            self._cor_icone_hover = kwargs.pop("icon_hover_color")
            self._gear_frames_cache.clear()
        if "border_color" in kwargs:
            self._cor_borda = kwargs.pop("border_color")
            self._box_cache.clear()
        if "border_hover_color" in kwargs:
            self._cor_borda_hover = kwargs.pop("border_hover_color")
            self._box_cache.clear()
        if "state" in kwargs:
            self._estado = kwargs.pop("state")
            self.configure(cursor="hand2" if self._estado == "normal" else "arrow")
        if kwargs:
            super().configure(**kwargs)
        self.desenhar()

    config = configure

    @staticmethod
    def _pontos_engrenagem(cx, cy, r_ext, r_int, dentes=6, angulo_deg=0.0):
        """Helper geométrico mantido para testes; o ícone exibido usa o contorno Lucide 'settings'."""
        pontos = []
        base = math.radians(angulo_deg)
        passo = (2.0 * math.pi) / dentes
        for i in range(dentes):
            a0 = base + i * passo
            for frac, raio in (
                (0.00, r_int),
                (0.14, r_int),
                (0.24, r_ext),
                (0.54, r_ext),
                (0.64, r_int),
                (0.78, r_int),
            ):
                ang = a0 + passo * frac
                pontos.append(cx + raio * math.cos(ang))
                pontos.append(cy + raio * math.sin(ang))
        return pontos

    @staticmethod
    def _hex_rgba(cor_hex, alpha=255):
        h = cor_hex.lstrip("#")
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)

    def _obter_imagem_caixa(self, largura, altura, cor_fill, cor_borda, larg_borda, pad_ext=0.0):
        if not PIL_DISPONIVEL or Image is None or ImageDraw is None or ImageTk is None:
            return None
        pad_q = round(max(0.0, float(pad_ext)), 1)
        chave = (largura, altura, cor_fill, cor_borda, larg_borda, self._cor_fundo, pad_q)
        if chave in self._box_cache:
            return self._box_cache[chave]
        escala = 4
        w = largura * escala
        h = altura * escala
        img = Image.new("RGBA", (w, h), self._hex_rgba(self._cor_fundo, 255))
        draw = ImageDraw.Draw(img)
        stroke = larg_borda * escala
        margem = int(round(pad_q * escala))
        off_s = stroke // 2
        x1 = margem + off_s
        y1 = margem + off_s
        x2 = max(x1 + escala * 4, w - 1 - margem - off_s)
        y2 = max(y1 + escala * 4, h - 1 - margem - off_s)
        raio = min(self._raio * escala, max(0, (x2 - x1) // 2), max(0, (y2 - y1) // 2))
        draw.rounded_rectangle(
            (x1, y1, x2, y2),
            radius=raio,
            fill=self._hex_rgba(cor_fill, 255),
            outline=self._hex_rgba(cor_borda, 255),
            width=stroke,
        )
        reduzida = img.resize((largura, altura), REAMOSTRAGEM_LANCZOS)
        foto = ImageTk.PhotoImage(reduzida)
        if len(self._box_cache) > 96:
            self._box_cache.clear()
        self._box_cache[chave] = foto
        return foto

    def _obter_imagem_engrenagem(self, cor_hex, angulo_deg, tam_px=16):
        if not PIL_DISPONIVEL or Image is None or ImageDraw is None or ImageTk is None:
            return None
        # Simetria rotacional de 60° (6 lóbulos do ícone Lucide 'settings')
        ang_q = int(round(angulo_deg)) % 60
        chave = (cor_hex, ang_q, tam_px)
        if chave in self._gear_frames_cache:
            return self._gear_frames_cache[chave]
        escala = 12
        lado = tam_px * escala
        fator = lado / 24.0
        stroke_w = max(2, int(round(2.0 * fator)))
        r_cap = stroke_w / 2.0
        img = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        cor_rgba = self._hex_rgba(cor_hex, 255)

        rad = math.radians(ang_q)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        pts = []
        for px, py in self._contorno_base:
            rx = px - 12.0
            ry = py - 12.0
            gx = (rx * cos_a - ry * sin_a + 12.0) * fator
            gy = (rx * sin_a + ry * cos_a + 12.0) * fator
            pts.append((gx, gy))
        if len(pts) >= 2:
            draw.line(pts, fill=cor_rgba, width=stroke_w)
            for gx, gy in pts:
                draw.ellipse((gx - r_cap, gy - r_cap, gx + r_cap, gy + r_cap), fill=cor_rgba)

        # Círculo interno: cx=12, cy=12, r=3, stroke-width=2
        cx = cy = 12.0 * fator
        r_in = 3.0 * fator
        r_ext_in = r_in + stroke_w / 2.0
        r_int_in = max(0.0, r_in - stroke_w / 2.0)
        draw.ellipse(
            (cx - r_ext_in, cy - r_ext_in, cx + r_ext_in, cy + r_ext_in),
            fill=cor_rgba,
        )
        draw.ellipse(
            (cx - r_int_in, cy - r_int_in, cx + r_int_in, cy + r_int_in),
            fill=(0, 0, 0, 0),
        )

        reduzida = img.resize((tam_px, tam_px), REAMOSTRAGEM_LANCZOS)
        foto = ImageTk.PhotoImage(reduzida)
        if len(self._gear_frames_cache) > 128:
            self._gear_frames_cache.clear()
        self._gear_frames_cache[chave] = foto
        return foto

    def desenhar(self):
        largura = self.winfo_width()
        altura = self.winfo_height()
        if largura < 6 or altura < 6:
            largura = altura = self._tamanho
        self.delete("all")
        if self._pressionado and self._estado == "normal":
            cor_base = self._cor_active
            cor_borda = self._cor_borda_hover
        else:
            cor_base = misturar_cores(self._cor_fg, self._cor_hover, self._progresso_cor)
            cor_borda = misturar_cores(self._cor_borda, self._cor_borda_hover, self._progresso_cor)
        cor_icone = misturar_cores(self._cor_icone, self._cor_icone_hover, self._progresso_cor)
        if self._em_foco and self._estado == "normal":
            cor_borda = PALETA["foco"]
            larg_borda = 2
        else:
            larg_borda = 1

        pad_zoom = calcular_padding_zoom(
            self._progresso_cor,
            pressionado=(self._pressionado and self._estado == "normal"),
            pad_repouso=2.0,
            pad_hover=0.0,
            pad_press=1.2,
        )
        cx = largura / 2.0
        cy = altura / 2.0
        foto_box = self._obter_imagem_caixa(
            largura, altura, cor_base, cor_borda, larg_borda, pad_ext=pad_zoom
        )
        if foto_box is not None:
            self._box_photo_ref = foto_box
            self.create_image(0, 0, image=foto_box, anchor="nw")
        else:
            pad_fb = pad_zoom + 1.0
            pontos = _pontos_retangulo_arredondado(
                pad_fb, pad_fb, max(pad_fb + 4.0, largura - pad_fb), max(pad_fb + 4.0, altura - pad_fb), self._raio
            )
            self.create_polygon(
                pontos, smooth=True, fill=cor_base, outline=cor_borda, width=larg_borda
            )

        foto = self._obter_imagem_engrenagem(cor_icone, self._angulo, tam_px=self._icon_size)
        if foto is not None:
            self._gear_photo_ref = foto
            self.create_image(cx, cy, image=foto, anchor="center")
        else:
            fator = self._icon_size / 24.0
            dx = cx - self._icon_size / 2.0
            dy = cy - self._icon_size / 2.0
            pts = _amostrar_lucide_settings(
                escala=fator, desloc_x=dx, desloc_y=dy, angulo_deg=self._angulo
            )
            flat = [v for p in pts for v in p]
            self.create_line(
                *flat,
                fill=cor_icone,
                width=max(1.2, 2.0 * fator),
                capstyle="round",
                joinstyle="round",
            )
            r_in = 3.0 * fator
            self.create_oval(
                cx - r_in, cy - r_in, cx + r_in, cy + r_in,
                outline=cor_icone, width=max(1.2, 2.0 * fator),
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
            padding=(6, 5),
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
        estilo.configure(
            "TNotebook",
            background=PALETA["bg"],
            borderwidth=0,
            tabmargins=(2, 4, 2, 0),
        )
        estilo.configure(
            "TNotebook.Tab",
            background=PALETA["tab_bg"],
            foreground=PALETA["texto_sec"],
            padding=(14, 7),
            borderwidth=1,
            bordercolor=PALETA["borda"],
            font=(FAMILIA_FONTE, 9, "bold"),
        )
        estilo.map(
            "TNotebook.Tab",
            background=[
                ("selected", PALETA["tab_sel_bg"]),
                ("active", PALETA["btn_sec_hover"]),
            ],
            foreground=[
                ("selected", PALETA["texto"]),
                ("active", PALETA["texto"]),
            ],
            expand=[("selected", (0, 0, 0, 0))],
        )
        estilo.configure(
            "Vertical.TScrollbar",
            background=PALETA["btn_sec"],
            troughcolor=PALETA["bg"],
            bordercolor=PALETA["borda"],
            arrowcolor=PALETA["texto_sec"],
        )
        estilo.map(
            "TEntry",
            bordercolor=[("focus", PALETA["foco"]), ("active", PALETA["borda_campo_hover"])],
            lightcolor=[("focus", PALETA["foco"])],
            darkcolor=[("focus", PALETA["foco"])],
        )
        estilo.map(
            "TCombobox",
            bordercolor=[("focus", PALETA["foco"]), ("active", PALETA["borda_campo_hover"])],
            lightcolor=[("focus", PALETA["foco"])],
            darkcolor=[("focus", PALETA["foco"])],
        )
        estilo.map(
            "TSpinbox",
            bordercolor=[("focus", PALETA["foco"]), ("active", PALETA["borda_campo_hover"])],
        )
        estilo.map(
            "Secondary.TButton",
            bordercolor=[("active", PALETA["borda_campo_hover"]), ("focus", PALETA["foco"])],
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
                active_color=PALETA["primario_active"],
                cor_fundo=PALETA["card"],
            )
            self.pausar.configure(
                fg_color=PALETA["escuro"],
                hover_color=PALETA["escuro_hover"],
                active_color=PALETA["escuro_hover"],
                cor_fundo=PALETA["card"],
            )
            self.cancelar.configure(
                fg_color=PALETA["perigo"],
                hover_color=PALETA["perigo_hover"],
                active_color=PALETA["perigo_hover"],
                cor_fundo=PALETA["card"],
            )
        if hasattr(self, "btn_add_fila"):
            self.btn_add_fila.configure(
                fg_color=PALETA["primario"],
                hover_color=PALETA["primario_hover"],
                active_color=PALETA["primario_active"],
                cor_fundo=PALETA["card"],
            )
        for btn_sec in (
            list(getattr(self, "_botoes_topo", {}).values())
            + list(getattr(self, "_botoes_fila", {}).values())
            + [
                b
                for b in (
                    getattr(self, "btn_colar_url", None),
                    getattr(self, "btn_limpar_url", None),
                )
                if b is not None
            ]
        ):
            btn_sec.configure(
                fg_color=PALETA["btn_sec"],
                hover_color=PALETA["btn_sec_hover"],
                active_color=PALETA["btn_sec_active"],
                text_color=PALETA["texto"],
                border_color=PALETA["borda_campo"],
                border_hover_color=PALETA["borda_campo_hover"],
                cor_fundo=PALETA["card"],
            )
        if hasattr(self, "btn_config"):
            self.btn_config.configure(
                fg_color=PALETA["btn_sec"],
                hover_color=PALETA["btn_sec_hover"],
                active_color=PALETA["btn_sec_active"],
                icon_color=PALETA["texto"],
                icon_hover_color=PALETA["texto"],
                border_color=PALETA["borda_campo"],
                border_hover_color=PALETA["borda_campo_hover"],
                cor_fundo=PALETA["card"],
            )
        if hasattr(self, "banner_ytdlp"):
            self.banner_ytdlp.configure(
                bg=PALETA["banner_warn_bg"],
                highlightbackground=PALETA["banner_warn_borda"],
            )
        if hasattr(self, "lbl_banner_ytdlp"):
            self.lbl_banner_ytdlp.configure(
                bg=PALETA["banner_warn_bg"], fg=PALETA["banner_warn_fg"]
            )
        if hasattr(self, "btn_banner_atualizar"):
            self.btn_banner_atualizar.configure(
                fg_color=PALETA["primario"],
                hover_color=PALETA["primario_hover"],
                active_color=PALETA["primario_active"],
                cor_fundo=PALETA["banner_warn_bg"],
            )
        if hasattr(self, "btn_banner_fechar"):
            self.btn_banner_fechar.configure(
                bg=PALETA["banner_warn_bg"],
                fg=PALETA["banner_warn_fg"],
                activebackground=PALETA["banner_warn_bg"],
                activeforeground=PALETA["banner_warn_fg"],
            )
        if hasattr(self, "banner_app_update"):
            self.banner_app_update.configure(
                bg=PALETA["banner_info_bg"],
                highlightbackground=PALETA["banner_info_borda"],
            )
        if hasattr(self, "lbl_banner_app_update"):
            self.lbl_banner_app_update.configure(
                bg=PALETA["banner_info_bg"], fg=PALETA["banner_info_fg"]
            )
        if hasattr(self, "btn_banner_app_baixar"):
            self.btn_banner_app_baixar.configure(
                fg_color=PALETA["foco"],
                hover_color=PALETA["foco"],
                active_color=PALETA["foco"],
                cor_fundo=PALETA["banner_info_bg"],
            )
        if hasattr(self, "btn_banner_app_fechar"):
            self.btn_banner_app_fechar.configure(
                bg=PALETA["banner_info_bg"],
                fg=PALETA["banner_info_fg"],
                activebackground=PALETA["banner_info_bg"],
                activeforeground=PALETA["banner_info_fg"],
            )
        if hasattr(self, "log"):
            self.log.configure(
                background=PALETA["console_bg"],
                foreground=PALETA["console_fg"],
                insertbackground=PALETA["console_fg"],
                highlightbackground=PALETA["borda"],
            )

