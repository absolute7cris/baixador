"""Consulta de formatos, tabela de faixas e card de pré-visualização com miniatura."""

import base64
import io
import subprocess
import threading
import tkinter as tk
import urllib.request
from tkinter import messagebox

from config import THUMBNAIL_TAMANHO, opcoes_janela_oculta, tem_ffmpeg
from downloader import consultar_formatos_link
from i18n import t
from ui_tema import (
    FAMILIA_FONTE,
    Image,
    ImageDraw,
    ImageOps,
    ImageTk,
    PALETA,
    PIL_DISPONIVEL,
    REAMOSTRAGEM_LANCZOS,
)
from utils import (
    _pontos_retangulo_arredondado,
    analisar_url,
    classificar_formato_tabela,
    detectar_plataforma,
    eh_formato_audio_separado,
    extrair_video_id,
    filtrar_formatos_por_modo,
    formatar_tamanho_bytes,
    normalizar_referer,
)


class FormatosMixin:
    """Gerencia consulta de links, tabela de formatos e capa do vídeo."""

    def mostrar_card_info(self, titulo, detalhes, thumbnail_url=None, link=None):
        self.info_titulo_var.set(self._limitar_titulo(titulo))
        self.info_detalhes_var.set(detalhes)
        self.card_info.grid(row=3, column=0, sticky="ew")
        self._estrutura_card()
        link = link or self.url.get().strip()
        endereco = analisar_url(link)
        host = (endereco.hostname or "").lower() if endereco else ""
        eh_youtube = (
            host == "youtu.be" or host == "youtube.com" or host.endswith(".youtube.com")
        )
        video_id = extrair_video_id(link) if eh_youtube else None
        if PIL_DISPONIVEL or tem_ffmpeg():
            threading.Thread(
                target=self.atualizar_thumbnail,
                args=(video_id, thumbnail_url, link),
                daemon=True,
            ).start()

    def ocultar_card_info(self):
        self.info_titulo_var.set("")
        self.info_detalhes_var.set("")
        self._limpar_imagens_card()
        for chave in (
            "_item_sombra",
            "_item_borda",
            "_item_miolo",
            "_item_fundo",
            "_item_capa",
            "_item_titulo",
            "_item_detalhes",
        ):
            item = getattr(self, chave, None)
            if item is not None:
                try:
                    self.card_conteudo.delete(item)
                except tk.TclError:
                    pass
                setattr(self, chave, None)
        self.card_info.grid_remove()

    def _limpar_imagens_card(self):
        self._imagem_original = None
        self._fundo_pre_render = None
        self._foto_fundo = None
        self._foto_capa = None
        self._dados_capa_png = None

    @staticmethod
    def _limitar_titulo(titulo, max_chars=92):
        titulo = (titulo or "").strip()
        if len(titulo) <= max_chars:
            return titulo
        return titulo[: max_chars - 1].rstrip() + "…"

    def atualizar_thumbnail(self, video_id, thumbnail_url=None, link=None):
        urls = []
        if video_id:
            urls.extend(
                (
                    f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg",
                    f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg",
                    f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg",
                )
            )
        parsed_thumb = analisar_url(thumbnail_url)
        if parsed_thumb is not None and parsed_thumb.scheme in ("http", "https"):
            if thumbnail_url not in urls:
                urls.append(thumbnail_url)
        if not urls:
            return

        dados = None
        ultimo_erro = None
        for url in urls:
            try:
                requisicao = urllib.request.Request(
                    url, headers={"User-Agent": "Mozilla/5.0"}
                )
                with urllib.request.urlopen(requisicao, timeout=10) as resposta:
                    url_final = analisar_url(resposta.geturl())
                    if url_final is None or url_final.scheme not in ("http", "https"):
                        raise ValueError("Redirecionamento de miniatura inválido.")
                    limite_thumb = 10 * 1024 * 1024
                    lido = resposta.read(limite_thumb + 1)
                    if len(lido) > limite_thumb:
                        raise ValueError("Miniatura excede o limite de 10 MB.")
                    dados = lido
                if dados:
                    break
            except (OSError, ValueError) as erro:
                ultimo_erro = erro
                continue
        if not dados:
            if ultimo_erro:
                self.registrar(f"Aviso ao baixar miniatura: {ultimo_erro}")
            return

        if PIL_DISPONIVEL:
            try:
                imagem = Image.open(io.BytesIO(dados)).convert("RGB")
                imagem.thumbnail((800, 450), REAMOSTRAGEM_LANCZOS)
                self.mensagens.put(("thumbnail", (imagem, link)))
                return
            except Exception as erro:
                self.registrar(f"Aviso ao decodificar miniatura com Pillow: {erro}")

        from config import localizar_ferramenta

        ffmpeg = localizar_ferramenta("ffmpeg")
        if ffmpeg:
            try:
                res = subprocess.run(
                    [
                        ffmpeg,
                        "-y",
                        "-i",
                        "pipe:0",
                        "-vf",
                        f"scale={THUMBNAIL_TAMANHO[0]}:{THUMBNAIL_TAMANHO[1]}:force_original_aspect_ratio=increase,crop={THUMBNAIL_TAMANHO[0]}:{THUMBNAIL_TAMANHO[1]}",
                        "-frames:v",
                        "1",
                        "-f",
                        "image2pipe",
                        "-vcodec",
                        "png",
                        "pipe:1",
                    ],
                    input=dados,
                    capture_output=True,
                    timeout=10,
                    **opcoes_janela_oculta(),
                )
                if res.returncode == 0 and res.stdout:
                    png_b64 = base64.b64encode(res.stdout).decode("ascii")
                    self.mensagens.put(("thumbnail", (png_b64, link)))
                    return
            except (OSError, subprocess.TimeoutExpired) as erro:
                self.registrar(f"Aviso ao converter miniatura via ffmpeg: {erro}")

    def aplicar_imagem_card(self, imagem, link):
        if link is not None and link != self.url.get().strip():
            return
        if isinstance(imagem, (str, bytes, bytearray)):
            self._imagem_original = None
            self._fundo_pre_render = None
            self._dados_capa_png = (
                imagem
                if isinstance(imagem, str)
                else base64.b64encode(bytes(imagem)).decode("ascii")
            )
        else:
            self._dados_capa_png = None
            self._imagem_original = imagem
            self._fundo_pre_render = None
        self._renderizar_card()

    @staticmethod
    def arredondar_thumbnail(imagem, raio=12):
        imagem = imagem.convert("RGBA")
        largura, altura = imagem.size
        mascara = Image.new("L", (largura, altura), 0)
        desenho = ImageDraw.Draw(mascara)
        desenho.rounded_rectangle(
            [0, 0, largura - 1, altura - 1], radius=raio, fill=255
        )
        imagem.putalpha(mascara)
        return imagem

    def _renderizar_card(self):
        if self._resize_agendado is not None:
            self.janela.after_cancel(self._resize_agendado)
            self._resize_agendado = None
        self._estrutura_card()

    def _estrutura_card(self):
        if getattr(self, "card_conteudo", None) is None:
            return
        canvas = self.card_conteudo
        largura = canvas.winfo_width()
        altura = canvas.winfo_height()
        if largura < 10:
            largura = 900
        if altura < 10:
            altura = 134

        raio = 12
        try:
            pontos = _pontos_retangulo_arredondado(2, 2, largura, altura, raio)
            if self._item_sombra is None:
                self._item_sombra = canvas.create_polygon(
                    *pontos, smooth=True, fill=PALETA["sombra"], outline=""
                )
            else:
                canvas.coords(self._item_sombra, *pontos)
                canvas.itemconfigure(self._item_sombra, fill=PALETA["sombra"])
            canvas.tag_lower(self._item_sombra)

            pontos = _pontos_retangulo_arredondado(0, 0, largura - 2, altura - 2, raio)
            if self._item_borda is None:
                self._item_borda = canvas.create_polygon(
                    *pontos, smooth=True, fill=PALETA["borda"], outline=""
                )
            else:
                canvas.coords(self._item_borda, *pontos)
                canvas.itemconfigure(self._item_borda, fill=PALETA["borda"])
            canvas.tag_raise(self._item_borda)

            pontos = _pontos_retangulo_arredondado(
                1, 1, largura - 3, altura - 3, raio - 1
            )
            if self._item_miolo is None:
                self._item_miolo = canvas.create_polygon(
                    *pontos, smooth=True, fill=PALETA["heading_bg"], outline=""
                )
            else:
                canvas.coords(self._item_miolo, *pontos)
                canvas.itemconfigure(self._item_miolo, fill=PALETA["heading_bg"])
            canvas.tag_raise(self._item_miolo)

            if self._item_fundo is not None:
                try:
                    canvas.delete(self._item_fundo)
                except tk.TclError:
                    pass
                self._item_fundo = None
            self._foto_fundo = None

            if self._imagem_original is not None:
                capa = ImageOps.fit(
                    self._imagem_original, THUMBNAIL_TAMANHO, REAMOSTRAGEM_LANCZOS
                )
                capa = self.arredondar_thumbnail(capa, raio=8)
                self._foto_capa = ImageTk.PhotoImage(capa)
                y_capa = max(10, (altura - THUMBNAIL_TAMANHO[1]) // 2)
                if self._item_capa is None:
                    self._item_capa = canvas.create_image(
                        14, y_capa, anchor="nw", image=self._foto_capa
                    )
                else:
                    canvas.itemconfigure(self._item_capa, image=self._foto_capa)
                    canvas.coords(self._item_capa, 14, y_capa)
                canvas.tag_raise(self._item_capa)
            elif self._dados_capa_png is not None:
                self._foto_capa = tk.PhotoImage(data=self._dados_capa_png)
                y_capa = max(10, (altura - THUMBNAIL_TAMANHO[1]) // 2)
                if self._item_capa is None:
                    self._item_capa = canvas.create_image(
                        14, y_capa, anchor="nw", image=self._foto_capa
                    )
                else:
                    canvas.itemconfigure(self._item_capa, image=self._foto_capa)
                    canvas.coords(self._item_capa, 14, y_capa)
                canvas.tag_raise(self._item_capa)
        except Exception as erro:
            self.registrar(f"Aviso: não foi possível renderizar o card: {erro}")
            return
        self._layout_card_textos()

    def _layout_card_textos(self):
        if getattr(self, "card_conteudo", None) is None:
            return
        canvas = self.card_conteudo
        largura = canvas.winfo_width()
        if largura < 100:
            largura = 900
        x_texto = 232 if self._foto_capa is not None else 18
        wrap = max(120, largura - 3 - x_texto - 16)
        cor_titulo = PALETA["texto"]
        cor_detalhes = PALETA["texto_sec"]

        if self._item_titulo is None:
            self._item_titulo = canvas.create_text(
                x_texto,
                14,
                anchor="nw",
                width=wrap,
                text=self.info_titulo_var.get(),
                fill=cor_titulo,
                font=(FAMILIA_FONTE, 11, "bold"),
            )
        else:
            canvas.itemconfigure(
                self._item_titulo,
                text=self.info_titulo_var.get(),
                width=wrap,
                fill=cor_titulo,
            )
            canvas.coords(self._item_titulo, x_texto, 14)

        y_detalhes = 14
        try:
            bbox_titulo = canvas.bbox(self._item_titulo)
            if bbox_titulo:
                y_detalhes = bbox_titulo[3] + 6
        except tk.TclError:
            pass
        if self._item_detalhes is None:
            self._item_detalhes = canvas.create_text(
                x_texto,
                y_detalhes,
                anchor="nw",
                width=wrap,
                text=self.info_detalhes_var.get(),
                fill=cor_detalhes,
                font=(FAMILIA_FONTE, 9),
            )
        else:
            canvas.itemconfigure(
                self._item_detalhes,
                text=self.info_detalhes_var.get(),
                width=wrap,
                fill=cor_detalhes,
            )
            canvas.coords(self._item_detalhes, x_texto, y_detalhes)
        canvas.tag_raise(self._item_titulo)
        canvas.tag_raise(self._item_detalhes)

    def _ao_redimensionar_card(self, _evento):
        if self._resize_agendado is not None:
            self.janela.after_cancel(self._resize_agendado)
        self._resize_agendado = self.janela.after(120, self._renderizar_card)

    def agendar_formatos(self, _evento=None):
        link = self.url.get().strip()
        if link.startswith(("http://", "https://")):
            if link == self._ultima_url_consultada:
                return
            if self.consulta_agendada is not None:
                self.janela.after_cancel(self.consulta_agendada)
            self.consulta_agendada = self.janela.after(300, self.carregar_formatos)
        else:
            if self.consulta_agendada is not None:
                self.janela.after_cancel(self.consulta_agendada)
                self.consulta_agendada = None
            self._ultima_url_consultada = ""
            self.ocultar_card_info()
            self.limpar_formatos()

    def limpar_formatos(self):
        self.formatos = []
        for item in self.tabela.get_children():
            self.tabela.delete(item)
        self._definir_entry(self.codigo_video, "")
        self._definir_entry(self.codigo_audio, "")
        self.plataforma.configure(text=t("lbl_plataforma_aguardando"))

    def carregar_formatos(self):
        link = self.url.get().strip()
        if not link:
            messagebox.showwarning(
                "URL ausente", "Informe uma URL antes de carregar os formatos."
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
        self.ocultar_card_info()
        self.limpar_formatos()
        self.plataforma.configure(
            text=t("plataforma_fmt", plataforma=detectar_plataforma(link))
        )
        self.link_formatos = link
        self._ultima_url_consultada = link
        self.status.set(t("status_consultando"))
        self.registrar(f"Consultando link: {link}")
        threading.Thread(
            target=consultar_formatos_link,
            args=(
                self.mensagens,
                link,
                self.cookies.get(),
                self._origem_cookies_ativa,
                referer_limpo,
            ),
            daemon=True,
        ).start()

    def mostrar_formatos(self):
        for item in self.tabela.get_children():
            self.tabela.delete(item)

        def chave_qualidade(formato):
            return (
                formato.get("height") or 0,
                formato.get("fps") or 0,
                formato.get("tbr") or formato.get("abr") or 0,
            )

        mostrar_todos = self.mostrar_todos_formatos.get()
        opcao_atual = self.opcao.current() + 1 if hasattr(self, "opcao") else 3

        formatos_separados = [
            formato
            for formato in self.formatos
            if (
                (formato.get("vcodec") or "none") != "none"
                and (formato.get("acodec") or "none") == "none"
            )
            or eh_formato_audio_separado(formato)
        ]
        formatos_combinados = [
            formato
            for formato in self.formatos
            if (formato.get("vcodec") or "none") != "none"
            and (formato.get("acodec") or "none") != "none"
        ]
        tem_video_separado = any(
            (formato.get("vcodec") or "none") != "none"
            and (formato.get("acodec") or "none") == "none"
            for formato in formatos_separados
        )
        if mostrar_todos:
            formatos_compativeis = formatos_separados + formatos_combinados
        elif tem_video_separado:
            formatos_compativeis = [
                formato
                for formato in formatos_separados
                if (
                    (formato.get("vcodec") or "none").lower().startswith(("avc1", "h264"))
                    and (formato.get("acodec") or "none") == "none"
                )
                or (
                    (formato.get("acodec") or "none").lower().startswith(("mp4a", "aac"))
                    and (formato.get("vcodec") or "none") == "none"
                )
            ]
            if not any(
                (f.get("vcodec") or "none") != "none" for f in formatos_compativeis
            ):
                formatos_compativeis.extend(
                    f
                    for f in formatos_separados
                    if (f.get("vcodec") or "none") != "none"
                    and (f.get("acodec") or "none") == "none"
                )
            if not any(eh_formato_audio_separado(f) for f in formatos_compativeis):
                formatos_compativeis.extend(
                    f for f in formatos_separados if eh_formato_audio_separado(f)
                )
            if not any(eh_formato_audio_separado(f) for f in formatos_compativeis):
                formatos_compativeis.extend(formatos_combinados)
        else:
            formatos_compativeis = formatos_separados + formatos_combinados

        formatos_audio_originais = [
            formato
            for formato in formatos_compativeis
            if (formato.get("vcodec") or "none") == "none"
            and (formato.get("acodec") or "").lower().startswith(("mp4a", "aac"))
            and "original" in (formato.get("format_note") or "").lower()
        ]
        if formatos_audio_originais and not mostrar_todos:
            ids_originais = {
                str(formato.get("format_id")) for formato in formatos_audio_originais
            }
            formatos_compativeis = [
                formato
                for formato in formatos_compativeis
                if (formato.get("vcodec") or "none") != "none"
                or not (formato.get("acodec") or "").lower().startswith(("mp4a", "aac"))
                or str(formato.get("format_id")) in ids_originais
            ]
        formatos_compativeis = filtrar_formatos_por_modo(
            formatos_compativeis, opcao_atual
        )
        formatos = sorted(formatos_compativeis, key=chave_qualidade, reverse=True)
        for formato in formatos:
            video_codec = formato.get("vcodec") or "none"
            audio_codec = formato.get("acodec") or "none"
            tag = "video" if video_codec != "none" else "audio"
            if (
                video_codec != "none"
                and not video_codec.lower().startswith(("avc1", "h264"))
            ) or (
                audio_codec != "none"
                and not audio_codec.lower().startswith(("mp4a", "aac"))
            ):
                tag = "converter"
            idioma = formato.get("language") or "-"
            nota = formato.get("format_note") or ""
            faixa = (
                f"{idioma} ({nota})"
                if nota and idioma not in nota
                else nota or idioma
            )
            tamanho_str = formatar_tamanho_bytes(
                formato.get("filesize") or formato.get("filesize_approx")
            )
            self.tabela.insert(
                "",
                "end",
                values=(
                    formato.get("format_id", "-"),
                    formato.get("ext", "-"),
                    formato.get("resolution") or "-",
                    formato.get("fps") or "-",
                    tamanho_str,
                    formato.get("vcodec") or "-",
                    formato.get("acodec") or "-",
                    faixa,
                ),
                tags=(tag,),
            )

        videos_h264 = [
            f
            for f in formatos
            if (f.get("vcodec") or "none").lower().startswith(("avc1", "h264"))
        ]
        videos_qualquer = [
            f for f in formatos if (f.get("vcodec") or "none") != "none"
        ]
        melhor_video = (
            max(videos_h264, key=chave_qualidade)
            if videos_h264
            else (max(videos_qualquer, key=chave_qualidade) if videos_qualquer else None)
        )
        if opcao_atual == 1:
            self._definir_entry(
                self.codigo_video,
                str(melhor_video.get("format_id") or "") if melhor_video else "",
            )
            self._definir_entry(self.codigo_audio, "")
            return

        audios_disponiveis = [f for f in formatos if eh_formato_audio_separado(f)]
        if opcao_atual == 2:
            self._definir_entry(self.codigo_video, "")
            audios_orig_filtrados = [
                f
                for f in audios_disponiveis
                if "original" in (f.get("format_note") or "").lower()
            ]
            if audios_orig_filtrados:
                melhor_audio = max(audios_orig_filtrados, key=chave_qualidade)
            elif audios_disponiveis:
                melhor_audio = max(audios_disponiveis, key=chave_qualidade)
            else:
                melhor_audio = None
            self._definir_entry(
                self.codigo_audio,
                str(melhor_audio.get("format_id") or "") if melhor_audio else "",
            )
            return

        if melhor_video:
            self._definir_entry(
                self.codigo_video, str(melhor_video.get("format_id") or "")
            )
            if (melhor_video.get("acodec") or "none") != "none":
                self._definir_entry(self.codigo_audio, "")

        if formatos_audio_originais:
            melhor_audio_original = max(formatos_audio_originais, key=chave_qualidade)
            self._definir_entry(
                self.codigo_audio, str(melhor_audio_original.get("format_id") or "")
            )
        elif audios_disponiveis and (
            not melhor_video or (melhor_video.get("acodec") or "none") == "none"
        ):
            melhor_audio = max(audios_disponiveis, key=chave_qualidade)
            self._definir_entry(
                self.codigo_audio, str(melhor_audio.get("format_id") or "")
            )

    def selecionar_formato(self, _evento):
        selecionado = self.tabela.selection()
        if not selecionado:
            return
        iid = selecionado[0]
        codigo = self.tabela.set(iid, "codigo")
        video_codec = self.tabela.set(iid, "video")
        audio_codec = self.tabela.set(iid, "audio")
        resolucao = self.tabela.set(iid, "resolucao")
        tipo = classificar_formato_tabela(codigo, video_codec, audio_codec, resolucao)
        if not tipo:
            fmt = next(
                (f for f in self.formatos if str(f.get("format_id")) == str(codigo)),
                None,
            )
            if fmt and eh_formato_audio_separado(fmt):
                tipo = "audio"
        if tipo == "ambos":
            self._definir_entry(self.codigo_video, codigo)
            self._definir_entry(self.codigo_audio, "")
            self.registrar(f"Vídeo+áudio selecionado: {codigo}")
        elif tipo == "video":
            self._definir_entry(self.codigo_video, codigo)
            self.registrar(f"Vídeo selecionado: {codigo}")
        elif tipo == "audio":
            self._definir_entry(self.codigo_audio, codigo)
            self.registrar(f"Áudio selecionado: {codigo}")
        else:
            self.registrar(f"Formato selecionado: {codigo}")

