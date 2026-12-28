"""Janelas secundárias: erros, playlist, importação em lote e histórico."""

import ctypes
import os
import re
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, font as tkfont, messagebox, ttk

from config import (
    ARQUIVO_HISTORICO,
    FORMATO_AUDIO_ORIGINAL,
    FORMATO_VIDEO_AUDIO_ORIGINAL,
)
from i18n import t
from ui_tema import BotaoAcao, FAMILIA_FONTE, FAMILIA_MONO, PALETA, PIL_DISPONIVEL
from utils import (
    abrir_no_sistema,
    analisar_url,
    conteudo_do_item,
    erro_provavel_site_ou_ytdlp,
    ler_entradas_historico,
    normalizar_tempo,
    parse_lista_urls,
    tempo_para_segundos,
)


class DialogosMixin:
    """Diálogos auxiliares e janelas secundárias do Baixador."""

    def _mostrar_dialogo_erro(self, titulo, mensagem, parent=None, sugerir_atualizar_ytdlp=None):
        dono = parent or self.janela
        texto_erro = str(mensagem or "").strip()
        mostrar_dica_ytdlp = (
            erro_provavel_site_ou_ytdlp(texto_erro)
            if sugerir_atualizar_ytdlp is None
            else bool(sugerir_atualizar_ytdlp)
        )
        dlg = tk.Toplevel(dono)
        dlg.title(titulo)
        dlg.configure(background=PALETA["bg"])
        dlg.minsize(500, 290 if mostrar_dica_ytdlp else 260)
        dlg.geometry("640x430" if mostrar_dica_ytdlp else "620x380")
        dlg.transient(dono)
        dlg.grab_set()
        if self._icones_app:
            try:
                dlg.iconphoto(False, *self._icones_app)
            except tk.TclError:
                pass
        if os.name == "nt" and self._caminho_ico.exists():
            dlg.after(40, lambda: self._aplicar_icone_windows(dlg))

        card = tk.Frame(
            dlg,
            bg=PALETA["card"],
            highlightbackground=PALETA["borda"],
            highlightthickness=1,
            bd=0,
        )
        card.pack(fill="both", expand=True, padx=14, pady=14)
        card.columnconfigure(0, weight=1)
        row_texto = 2 if mostrar_dica_ytdlp else 1
        card.rowconfigure(row_texto, weight=1)

        topo = tk.Frame(card, bg=PALETA["card"])
        topo.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 8))
        tk.Label(
            topo,
            text=titulo,
            font=(FAMILIA_FONTE, 11, "bold"),
            bg=PALETA["card"],
            fg=PALETA["perigo"],
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            topo,
            text=t("erro_subtitulo"),
            font=(FAMILIA_FONTE, 9),
            bg=PALETA["card"],
            fg=PALETA["texto_sec"],
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        def atualizar_agora():
            dlg.destroy()
            if hasattr(self, "atualizar_ytdlp"):
                self.atualizar_ytdlp()

        if mostrar_dica_ytdlp:
            aviso = tk.Frame(
                card,
                bg=PALETA["banner_warn_bg"],
                highlightbackground=PALETA["banner_warn_borda"],
                highlightthickness=1,
                padx=10,
                pady=8,
            )
            aviso.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 8))
            tk.Label(
                aviso,
                text=t("erro_dica_ytdlp"),
                font=(FAMILIA_FONTE, 9),
                bg=PALETA["banner_warn_bg"],
                fg=PALETA["banner_warn_fg"],
                justify="left",
                anchor="w",
                wraplength=420,
            ).pack(side="left", fill="x", expand=True, padx=(0, 10))
            ttk.Button(
                aviso,
                text=t("btn_atualizando") if getattr(self, "atualizacao_ativa", False) else t("btn_atualizar"),
                style="Primary.TButton",
                state="disabled" if getattr(self, "atualizacao_ativa", False) else "normal",
                command=atualizar_agora,
            ).pack(side="right")

        area_txt = tk.Frame(card, bg=PALETA["card"])
        area_txt.grid(row=row_texto, column=0, sticky="nsew", padx=14, pady=(0, 10))
        caixa = tk.Text(
            area_txt,
            wrap="word",
            font=(FAMILIA_MONO, 9),
            bg=PALETA["console_bg"],
            fg=PALETA["console_fg"],
            highlightbackground=PALETA["borda"],
            highlightthickness=1,
            relief="flat",
            bd=0,
            padx=10,
            pady=8,
        )
        scroll = ttk.Scrollbar(area_txt, orient="vertical", command=caixa.yview)
        caixa.configure(yscrollcommand=scroll.set)
        caixa.insert("1.0", texto_erro)
        caixa.configure(state="disabled")
        caixa.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        rodape = tk.Frame(card, bg=PALETA["card"])
        rodape.grid(row=row_texto + 1, column=0, sticky="ew", padx=14, pady=(0, 12))

        def copiar_erro():
            conteudo = f"{titulo}\n\n{texto_erro}" if titulo else texto_erro
            try:
                dlg.clipboard_clear()
                dlg.clipboard_append(conteudo)
                dlg.update()
                btn_copiar.configure(text=t("erro_copiado"))
                dlg.after(1800, lambda: btn_copiar.winfo_exists() and btn_copiar.configure(text=t("erro_copiar")))
            except tk.TclError:
                pass

        btn_copiar = ttk.Button(
            rodape,
            text=t("erro_copiar"),
            style="Primary.TButton",
            command=copiar_erro,
        )
        btn_copiar.pack(side="left")

        ttk.Button(
            rodape,
            text=t("btn_fechar"),
            style="Secondary.TButton",
            command=dlg.destroy,
        ).pack(side="right")

        dlg.bind("<Escape>", lambda _e: dlg.destroy())
        btn_copiar.focus_set()

    def perguntar_conteudo_corte(self):
        janela = tk.Toplevel(self.janela)
        janela.title("Conteúdo do corte")
        janela.configure(background=PALETA["bg"])
        janela.transient(self.janela)
        janela.resizable(False, False)
        janela.grab_set()
        resposta = {"conteudo": None}
        escolha = tk.StringVar(value="Vídeo + áudio")

        ttk.Label(
            janela,
            text="O que deseja baixar no trecho?",
            padding=(14, 14, 14, 8),
        ).pack(anchor="w")
        ttk.Combobox(
            janela,
            textvariable=escolha,
            state="readonly",
            values=("Vídeo sem áudio", "Somente áudio WAV", "Vídeo + áudio"),
            width=26,
        ).pack(padx=14, pady=(0, 14))

        def confirmar():
            resposta["conteudo"] = {
                "Vídeo sem áudio": "video",
                "Somente áudio WAV": "audio",
                "Vídeo + áudio": "ambos",
            }[escolha.get()]
            janela.destroy()

        botoes = ttk.Frame(janela, padding=(14, 0, 14, 14))
        botoes.pack(fill="x")
        ttk.Button(
            botoes, text="Continuar", command=confirmar, style="Primary.TButton"
        ).pack(side="right")
        ttk.Button(
            botoes, text="Cancelar", command=janela.destroy, style="Secondary.TButton"
        ).pack(side="right", padx=(0, 8))
        self.janela.wait_window(janela)
        return resposta["conteudo"]

    def importar_lista_txt(self):
        caminho = filedialog.askopenfilename(
            title="Importar lista de links (.txt)",
            filetypes=[("Arquivos de texto", "*.txt"), ("Todos os arquivos", "*.*")],
            parent=self.janela,
        )
        if not caminho:
            return
        try:
            conteudo = Path(caminho).read_text(encoding="utf-8", errors="replace")
        except OSError as erro:
            self._mostrar_dialogo_erro(
                "Erro ao ler arquivo", str(erro), parent=self.janela
            )
            return
        urls = parse_lista_urls(conteudo)
        if not urls:
            messagebox.showwarning(
                "Arquivo vazio",
                "Nenhuma URL HTTP/HTTPS válida foi encontrada no arquivo.",
                parent=self.janela,
            )
            return
        existentes = {item.get("link", "").rstrip("/").lower() for item in self.itens}
        novas = [u for u in urls if u.rstrip("/").lower() not in existentes]
        if not novas:
            self.status.set("Todas as URLs do arquivo já estão na fila.")
            return
        novos_itens = [self._criar_item_padrao(u) for u in novas]
        self.verificar_ffmpeg_preventivo(novos_itens, parent=self.janela)
        with self._fila_lock:
            self.itens.extend(novos_itens)
        self.atualizar_lista()
        self.salvar_fila_disco()
        self.registrar(f"{len(novos_itens)} URL(s) importada(s) de {Path(caminho).name}.")
        self.status.set(f"{len(novos_itens)} URL(s) importada(s) do .txt para a fila")

    def colar_lista_urls(self):
        janela_lista = tk.Toplevel(self.janela)
        janela_lista.title("Colar ou importar lista de URLs")
        janela_lista.geometry("640x480")
        janela_lista.configure(background=PALETA["bg"])
        janela_lista.transient(self.janela)

        ttk.Label(
            janela_lista,
            text="Cole uma URL por linha (linhas começadas com # são ignoradas):",
            padding=(12, 12, 12, 6),
        ).pack(anchor="w")

        corpo = ttk.Frame(janela_lista, padding=(12, 0, 12, 6))
        corpo.pack(fill="both", expand=True)
        texto = tk.Text(
            corpo,
            wrap="none",
            font=(FAMILIA_MONO, 9),
            bg=PALETA["campo_bg"],
            fg=PALETA["texto"],
            insertbackground=PALETA["texto"],
            relief="flat",
            bd=1,
        )
        self.lista_texto_ativa = texto
        scroll_y = ttk.Scrollbar(corpo, orient="vertical", command=texto.yview)
        texto.configure(yscrollcommand=scroll_y.set)
        texto.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        def carregar_txt():
            arq = filedialog.askopenfilename(
                title="Carregar arquivo .txt",
                filetypes=[("Arquivos de texto", "*.txt"), ("Todos os arquivos", "*.*")],
                parent=janela_lista,
            )
            if not arq:
                return
            try:
                conteudo = Path(arq).read_text(encoding="utf-8", errors="replace")
                if texto.get("1.0", "end").strip():
                    texto.insert("end", "\n" + conteudo)
                else:
                    texto.insert("1.0", conteudo)
            except OSError as erro:
                self._mostrar_dialogo_erro("Erro ao ler arquivo", str(erro), parent=janela_lista)

        def confirmar(configurar_um_por_um):
            urls = parse_lista_urls(texto.get("1.0", "end"))
            if not urls:
                messagebox.showwarning(
                    "Lista vazia", "Nenhuma URL válida encontrada.", parent=janela_lista
                )
                return
            self.lista_texto_ativa = None
            janela_lista.destroy()
            if configurar_um_por_um:
                self.links_pendentes.extend(urls)
                self.registrar(f"{len(urls)} URL(s) preparadas para configurar.")
                self.carregar_proximo_link_lista()
            else:
                novos_itens = [self._criar_item_padrao(u) for u in urls]
                self.verificar_ffmpeg_preventivo(novos_itens, parent=self.janela)
                with self._fila_lock:
                    self.itens.extend(novos_itens)
                self.atualizar_lista()
                self.salvar_fila_disco()
                self.registrar(f"{len(urls)} URL(s) adicionada(s) direto à fila.")
                self.status.set(f"{len(urls)} URL(s) adicionada(s) à fila")

        def fechar_lista():
            self.lista_texto_ativa = None
            janela_lista.destroy()

        rodape = ttk.Frame(janela_lista, padding=(12, 6, 12, 12))
        rodape.pack(fill="x")
        ttk.Button(
            rodape,
            text="Carregar .txt",
            command=carregar_txt,
            style="Secondary.TButton",
        ).pack(side="left")
        ttk.Button(
            rodape,
            text="Adicionar todas à fila",
            command=lambda: confirmar(False),
            style="Primary.TButton",
        ).pack(side="right")
        ttk.Button(
            rodape,
            text="Configurar uma por uma",
            command=lambda: confirmar(True),
            style="Secondary.TButton",
        ).pack(side="right", padx=(0, 8))
        ttk.Button(
            rodape, text="Cancelar", command=fechar_lista, style="Secondary.TButton"
        ).pack(side="right", padx=(0, 8))
        janela_lista.protocol("WM_DELETE_WINDOW", fechar_lista)

    def carregar_proximo_link_lista(self):
        if not self.links_pendentes:
            return
        link = self.links_pendentes.pop(0)
        self.url.delete(0, "end")
        self.url.insert(0, link)
        self.url_preenchido_auto = link
        self.ignorar_clipboard_uma_vez = True
        self.ocultar_card_info()
        self.limpar_formatos()
        self.status.set(
            f"Configurando link ({len(self.links_pendentes)} restante(s))..."
        )
        self.agendar_formatos()

    def configurar_itens_lista(self, indices):
        if self.fila_ativa:
            messagebox.showwarning(
                "Fila em andamento",
                "Pause ou finalize a fila antes de alterar os formatos dos itens.",
                parent=self.janela,
            )
            return
        indices = [indice for indice in indices if 0 <= indice < len(self.itens)]
        if not indices:
            messagebox.showinfo(
                "Configurar fila", "Adicione itens à fila antes de configurá-los."
            )
            return
        janela = tk.Toplevel(self.janela)
        janela.title("Escolha o formato de cada link")
        janela.geometry("920x540")
        janela.configure(background=PALETA["bg"])
        janela.transient(self.janela)

        ttk.Label(
            janela,
            text="Defina o que baixar em cada link:",
            padding=(14, 12, 14, 6),
        ).pack(anchor="w")

        corpo = ttk.Frame(janela, padding=(14, 0, 14, 6))
        corpo.pack(fill="both", expand=True)
        canvas = tk.Canvas(corpo, bg=PALETA["bg"], highlightthickness=0)
        barra = ttk.Scrollbar(corpo, orient="vertical", command=canvas.yview)
        linhas = ttk.Frame(canvas)
        canvas.configure(yscrollcommand=barra.set)
        canvas.create_window((0, 0), window=linhas, anchor="nw")
        linhas.bind(
            "<Configure>",
            lambda _evento: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.bind(
            "<MouseWheel>",
            lambda ev: canvas.yview_scroll(int(-1 * (ev.delta / 120)), "units")
            if ev.delta
            else None,
        )
        canvas.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")

        modos = (
            "Vídeo sem áudio",
            "Somente áudio WAV",
            "Vídeo + áudio (MP4/MKV)",
            "Cortar trecho do vídeo",
            "Foto PNG (After Effects)",
        )
        conteudos_corte = {
            "ambos": "Vídeo + áudio",
            "video": "Vídeo sem áudio",
            "audio": "Somente áudio WAV",
        }
        conteudos_inverso = {v: k for k, v in conteudos_corte.items()}
        escolhas = []
        for numero, indice in enumerate(indices, 1):
            item = self.itens[indice]
            linha = ttk.Frame(linhas, padding=(0, 4))
            linha.grid(row=numero - 1, column=0, sticky="ew")
            linhas.columnconfigure(0, weight=1)
            ttk.Label(linha, text=f"{numero}.", width=4).grid(
                row=0, column=0, sticky="w"
            )
            ttk.Label(linha, text=item["link"], width=44).grid(
                row=0, column=1, sticky="ew", padx=(0, 8)
            )
            modo = tk.StringVar(value=modos[item["opcao"] - 1])
            combo_modo = ttk.Combobox(
                linha,
                textvariable=modo,
                values=modos,
                state="readonly",
                width=23,
            )
            combo_modo.grid(row=0, column=2, sticky="w")

            conteudo_atual = (
                item.get("conteudo")
                if item.get("conteudo") in conteudos_corte
                else conteudo_do_item(item)
            )
            if conteudo_atual not in conteudos_corte:
                conteudo_atual = "ambos"
            var_corte = tk.StringVar(value=conteudos_corte[conteudo_atual])
            combo_corte = ttk.Combobox(
                linha,
                textvariable=var_corte,
                values=tuple(conteudos_corte.values()),
                state="readonly",
                width=18,
            )
            combo_corte.grid(row=0, column=3, padx=(6, 0))

            trecho_existente = item.get("trecho") or ("", "")
            inicio = tk.StringVar(value=trecho_existente[0])
            fim = tk.StringVar(value=trecho_existente[1])
            ent_ini = ttk.Entry(linha, textvariable=inicio, width=7)
            ent_ini.grid(row=0, column=4, padx=(6, 2))
            ent_fim = ttk.Entry(linha, textvariable=fim, width=7)
            ent_fim.grid(row=0, column=5)
            ttk.Label(linha, text="início / fim").grid(row=0, column=6, padx=(4, 0))

            def atualizar_campos_corte(
                _ev=None, m=modo, cc=combo_corte, ei=ent_ini, ef=ent_fim
            ):
                estado = "readonly" if m.get() == "Cortar trecho do vídeo" else "disabled"
                estado_ent = (
                    "normal" if m.get() == "Cortar trecho do vídeo" else "disabled"
                )
                cc.configure(state=estado)
                ei.configure(state=estado_ent)
                ef.configure(state=estado_ent)

            combo_modo.bind("<<ComboboxSelected>>", atualizar_campos_corte)
            atualizar_campos_corte()
            escolhas.append((indice, modo, var_corte, inicio, fim))

        def confirmar():
            configuracoes = []
            for indice, modo, var_corte, inicio, fim in escolhas:
                opcao = modos.index(modo.get()) + 1
                trecho = None
                conteudo_corte = conteudos_inverso.get(var_corte.get(), "ambos")
                if opcao == 4:
                    inicio_normalizado = normalizar_tempo(inicio.get())
                    fim_normalizado = normalizar_tempo(fim.get())
                    if (
                        not inicio_normalizado
                        or not fim_normalizado
                        or tempo_para_segundos(fim_normalizado)
                        <= tempo_para_segundos(inicio_normalizado)
                    ):
                        messagebox.showwarning(
                            "Corte inválido",
                            "Confira início e fim de cada linha de corte.",
                            parent=janela,
                        )
                        return
                    trecho = (inicio_normalizado, fim_normalizado)
                item = self.itens[indice]
                if opcao == 5:
                    if not PIL_DISPONIVEL:
                        messagebox.showwarning(
                            "Pillow ausente",
                            "Instale Pillow para converter fotos para PNG.",
                            parent=janela,
                        )
                        return
                    url = analisar_url(item["link"])
                    if (
                        url is None
                        or url.scheme not in ("http", "https")
                        or not url.netloc
                    ):
                        messagebox.showwarning(
                            "URL de imagem inválida",
                            "Fotos precisam de URLs iniciadas por http:// ou https://.",
                            parent=janela,
                        )
                        return
                configuracoes.append((indice, opcao, trecho, conteudo_corte))
            alterados = []
            for indice, opcao, trecho, conteudo_corte in configuracoes:
                item = self.itens[indice]
                mudou_modo = opcao != item.get("opcao")
                if opcao == 5:
                    if mudou_modo or not item.get("foto"):
                        item.update(
                            opcao=5,
                            foto=True,
                            trecho=None,
                            video="",
                            audio="",
                            video_codec="",
                            audio_codec="",
                        )
                        item.pop("conteudo", None)
                elif mudou_modo:
                    item.update(
                        opcao=opcao,
                        foto=False,
                        trecho=trecho,
                        video_codec="",
                        audio_codec="",
                    )
                    if opcao == 1:
                        item.update(video="bestvideo", audio="")
                        item.pop("conteudo", None)
                    elif opcao == 2:
                        item.update(video="", audio=FORMATO_AUDIO_ORIGINAL)
                        item.pop("conteudo", None)
                    elif opcao == 3:
                        item.update(video=FORMATO_VIDEO_AUDIO_ORIGINAL, audio="")
                        item.pop("conteudo", None)
                    elif opcao == 4:
                        item["conteudo"] = conteudo_corte
                        if conteudo_corte == "audio":
                            item.update(video="", audio=FORMATO_AUDIO_ORIGINAL)
                        elif conteudo_corte == "video":
                            item.update(video="bestvideo", audio="")
                        else:
                            item.update(video=FORMATO_VIDEO_AUDIO_ORIGINAL, audio="")
                elif opcao == 4:
                    item["trecho"] = trecho
                    mudou_conteudo = conteudo_corte != item.get("conteudo")
                    item["conteudo"] = conteudo_corte
                    if mudou_conteudo:
                        item.update(video_codec="", audio_codec="")
                    if conteudo_corte == "audio":
                        item.update(
                            video="",
                            audio=(
                                FORMATO_AUDIO_ORIGINAL
                                if mudou_conteudo
                                else item.get("audio") or FORMATO_AUDIO_ORIGINAL
                            ),
                        )
                    elif conteudo_corte == "video":
                        item.update(
                            video=(
                                "bestvideo"
                                if mudou_conteudo
                                else item.get("video") or "bestvideo"
                            ),
                            audio="",
                        )
                    else:
                        item.update(
                            video=(
                                FORMATO_VIDEO_AUDIO_ORIGINAL
                                if mudou_conteudo
                                else item.get("video") or FORMATO_VIDEO_AUDIO_ORIGINAL
                            ),
                            audio="" if mudou_conteudo else item.get("audio", ""),
                        )
                alterados.append(item)
            self.atualizar_lista()
            self.salvar_fila_disco()
            self.verificar_ffmpeg_preventivo(alterados, parent=janela)
            self.status.set("Modos dos links configurados")
            self.registrar("Formatos individuais da lista configurados.")
            janela.destroy()

        rodape = ttk.Frame(janela, padding=12)
        rodape.pack(fill="x")
        ttk.Button(
            rodape,
            text="Confirmar escolhas",
            command=confirmar,
            style="Primary.TButton",
        ).pack(side="right")
        ttk.Button(
            rodape, text="Fechar", command=janela.destroy, style="Secondary.TButton"
        ).pack(side="right", padx=(0, 8))

    def abrir_historico(self):
        janela_hist = tk.Toplevel(self.janela)
        janela_hist.title("Histórico de downloads")
        janela_hist.geometry("860x500")
        janela_hist.minsize(640, 360)
        janela_hist.configure(background=PALETA["bg"])

        topo_hist = ttk.Frame(janela_hist, padding=(14, 12, 14, 8))
        topo_hist.pack(fill="x")
        ttk.Label(topo_hist, text="Filtrar:", style="BgInfo.TLabel").pack(
            side="left", padx=(0, 8)
        )
        filtro_var = tk.StringVar()
        entrada_filtro = ttk.Entry(topo_hist, textvariable=filtro_var)
        entrada_filtro.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ttk.Button(
            topo_hist,
            text="Atualizar",
            command=lambda: preencher(),
            style="Secondary.TButton",
        ).pack(side="right")

        corpo_hist = ttk.Frame(janela_hist, padding=(14, 0, 14, 8))
        corpo_hist.pack(fill="both", expand=True)

        colunas_h = ("data", "plataforma", "opcao", "resultado", "link")
        tabela_hist = ttk.Treeview(
            corpo_hist, columns=colunas_h, show="headings", height=14
        )
        for col, tit, larg, st in (
            ("data", "Data/Hora", 140, False),
            ("plataforma", "Site", 100, False),
            ("opcao", "Modo", 85, False),
            ("resultado", "Status", 95, False),
            ("link", "Link", 380, True),
        ):
            tabela_hist.heading(col, text=tit)
            tabela_hist.column(
                col, width=larg, anchor="w" if col == "link" else "center", stretch=st
            )
        tabela_hist.tag_configure("OK", foreground="#15803d")
        tabela_hist.tag_configure("ERRO", foreground="#b91c1c")
        tabela_hist.tag_configure("CANCELADO", foreground=PALETA["texto_suave"])

        scroll_h = ttk.Scrollbar(
            corpo_hist, orient="vertical", command=tabela_hist.yview
        )
        tabela_hist.configure(yscrollcommand=scroll_h.set)
        tabela_hist.pack(side="left", fill="both", expand=True)
        scroll_h.pack(side="right", fill="y")

        arquivo_sel_var = tk.StringVar(value="Selecione um item para ver o arquivo salvo.")
        ttk.Label(
            janela_hist,
            textvariable=arquivo_sel_var,
            style="BgInfo.TLabel",
            padding=(14, 2, 14, 6),
        ).pack(anchor="w", fill="x")

        entradas_visiveis = {}

        def obter_selecionada():
            sel = tabela_hist.selection()
            if not sel:
                return None
            return entradas_visiveis.get(sel[0])

        def ao_selecionar(_ev=None):
            ent = obter_selecionada()
            if not ent:
                arquivo_sel_var.set("Selecione um item para ver o arquivo salvo.")
            elif ent.get("arquivo"):
                arquivo_sel_var.set(f"Arquivo: {ent['arquivo']}")
            else:
                arquivo_sel_var.set(f"Link: {ent['link']}")

        def copiar_link():
            ent = obter_selecionada()
            if not ent:
                return
            janela_hist.clipboard_clear()
            janela_hist.clipboard_append(ent["link"])
            self.status.set("Link do histórico copiado.")

        def adicionar_novamente():
            ent = obter_selecionada()
            if not ent:
                return
            m = re.search(r"(\d+)", ent.get("opcao_texto", ""))
            opcao = int(m.group(1)) if m else 3
            if opcao not in (1, 2, 3, 4, 5):
                opcao = 3
            item = self._criar_item_padrao(ent["link"])
            item["opcao"] = opcao
            if opcao == 5:
                item["foto"] = True
                item["video"] = ""
            elif opcao == 1:
                item["video"] = "bestvideo"
            elif opcao == 2:
                item["video"] = ""
                item["audio"] = FORMATO_AUDIO_ORIGINAL
            with self._fila_lock:
                self.itens.append(item)
            self.atualizar_lista()
            self.salvar_fila_disco()
            self.registrar(f"Reenfileirado do histórico: {ent['link']}")
            self.status.set("Link do histórico adicionado à fila")

        def abrir_arquivo():
            ent = obter_selecionada()
            if not ent or not ent.get("arquivo"):
                messagebox.showinfo(
                    "Arquivo indisponível",
                    "Este registro não possui arquivo associado.",
                    parent=janela_hist,
                )
                return
            arq = Path(ent["arquivo"])
            if not arq.exists():
                messagebox.showwarning(
                    "Arquivo não encontrado",
                    f"O arquivo não existe mais em:\n{arq}",
                    parent=janela_hist,
                )
                return
            abrir_no_sistema(arq)

        def preencher(*_args):
            for row in tabela_hist.get_children():
                tabela_hist.delete(row)
            entradas_visiveis.clear()
            entradas = ler_entradas_historico(ARQUIVO_HISTORICO)
            filtro = filtro_var.get().strip().lower()
            for idx_e, ent in enumerate(reversed(entradas)):
                texto_busca = " ".join(ent.values()).lower()
                if filtro and filtro not in texto_busca:
                    continue
                iid = str(idx_e)
                entradas_visiveis[iid] = ent
                tag = ent["resultado"] if ent["resultado"] in ("OK", "ERRO", "CANCELADO") else "OK"
                tabela_hist.insert(
                    "",
                    "end",
                    iid=iid,
                    values=(
                        ent["data"],
                        ent["plataforma"],
                        ent["opcao_texto"],
                        ent["resultado"],
                        ent["link"],
                    ),
                    tags=(tag,),
                )

        rodape = ttk.Frame(janela_hist, padding=(14, 4, 14, 12))
        rodape.pack(fill="x")
        ttk.Button(
            rodape,
            text="Adicionar à fila novamente",
            command=adicionar_novamente,
            style="Primary.TButton",
        ).pack(side="right")
        ttk.Button(
            rodape,
            text="Copiar link",
            command=copiar_link,
            style="Secondary.TButton",
        ).pack(side="right", padx=(0, 8))
        ttk.Button(
            rodape,
            text="Abrir arquivo",
            command=abrir_arquivo,
            style="Secondary.TButton",
        ).pack(side="right", padx=(0, 8))

        tabela_hist.bind("<<TreeviewSelect>>", ao_selecionar)
        tabela_hist.bind("<Double-Button-1>", lambda _e: adicionar_novamente())
        entrada_filtro.bind("<KeyRelease>", preencher)
        preencher()

    def agendar_resumo_erros(self, mensagem):
        self.erros_pendentes.append(str(mensagem))
        if self.dialogo_erros_agendado is None:
            self.dialogo_erros_agendado = self.janela.after(
                500, self.mostrar_resumo_erros
            )

    def mostrar_resumo_erros(self):
        self.dialogo_erros_agendado = None
        mensagens = self.erros_pendentes
        self.erros_pendentes = []
        if not mensagens:
            return
        contagens = {}
        for mensagem in mensagens:
            contagens[mensagem] = contagens.get(mensagem, 0) + 1
        linhas = []
        for mensagem, quantidade in list(contagens.items())[:5]:
            prefixo = f"{quantidade} ocorrências:\n" if quantidade > 1 else ""
            linhas.append(prefixo + mensagem)
        if len(contagens) > 5:
            linhas.append(
                f"Mais {len(contagens) - 5} tipos de erro. Consulte o log."
            )
        self._mostrar_dialogo_erro(
            f"Erros no download ({len(mensagens)})",
            "\n\n".join(linhas),
            parent=self.janela,
        )

    def perguntar_playlist(self, link, titulo_playlist, entries):
        janela = tk.Toplevel(self.janela)
        janela.title("Playlist detectada")
        janela.configure(background=PALETA["bg"])
        janela.transient(self.janela)
        janela.resizable(False, False)
        ttk.Label(
            janela,
            text=f"A URL é uma playlist com {len(entries)} vídeos:\n\n"
            f"{titulo_playlist}\n\nDeseja adicionar todos à fila?",
            justify="left",
            padding=16,
        ).pack(fill="both", expand=True)
        botoes = ttk.Frame(janela, padding=(12, 0, 12, 12))
        botoes.pack(fill="x")

        def responder(adicionar):
            if adicionar and link == self.link_formatos:
                parsed_pl = analisar_url(link)
                host_pl = (parsed_pl.hostname or "").lower() if parsed_pl else ""
                eh_youtube_pl = (
                    host_pl == "youtu.be"
                    or host_pl == "youtube.com"
                    or host_pl.endswith(".youtube.com")
                )
                novos = []
                for entry in entries:
                    if not isinstance(entry, dict):
                        continue
                    item_url = entry.get("webpage_url") or entry.get("url")
                    if (
                        not isinstance(item_url, str)
                        or not item_url.startswith(("http://", "https://"))
                    ) and eh_youtube_pl:
                        item_url = (
                            f"https://www.youtube.com/watch?v={entry.get('id')}"
                            if entry.get("id")
                            else None
                        )
                    if isinstance(item_url, str) and item_url.startswith(
                        ("http://", "https://")
                    ):
                        novos.append(self._criar_item_padrao(item_url))
                self.verificar_ffmpeg_preventivo(novos, parent=janela)
                with self._fila_lock:
                    self.itens.extend(novos)
                self.atualizar_lista()
                self.salvar_fila_disco()
                self.ocultar_card_info()
                self.status.set(
                    f"{len(novos)} vídeos da playlist adicionados à fila"
                )
            janela.destroy()

        ttk.Button(
            botoes,
            text="Adicionar",
            style="Primary.TButton",
            command=lambda: responder(True),
        ).pack(side="right")
        ttk.Button(
            botoes,
            text="Agora não",
            style="Secondary.TButton",
            command=lambda: responder(False),
        ).pack(side="right", padx=(0, 8))

    def emitir_notificacao_conclusao(self):
        try:
            if os.name == "nt":
                hwnd = ctypes.windll.user32.GetParent(self.janela.winfo_id())
                ctypes.windll.user32.FlashWindow(hwnd or self.janela.winfo_id(), True)
                ctypes.windll.user32.MessageBeep(0x00000040)
            else:
                self.janela.bell()
        except Exception as erro:
            self.registrar(f"Aviso: notificação de conclusão falhou: {erro}")

    def abrir_como_mexer(self):
        dlg = tk.Toplevel(self.janela)
        dlg.title(t("guia_titulo"))
        dlg.configure(background=PALETA["bg"])
        dlg.geometry("660x590")
        dlg.minsize(520, 420)
        dlg.transient(self.janela)
        if self._icones_app:
            try:
                dlg.iconphoto(False, *self._icones_app)
            except tk.TclError:
                pass
        if os.name == "nt" and self._caminho_ico.exists():
            dlg.after(40, lambda: self._aplicar_icone_windows(dlg))

        topo = tk.Frame(dlg, bg=PALETA["card"], bd=0)
        topo.pack(side="top", fill="x")
        tk.Frame(dlg, bg=PALETA["borda"], height=1).pack(side="top", fill="x")
        topo_in = tk.Frame(topo, bg=PALETA["card"], padx=18, pady=12)
        topo_in.pack(fill="x")
        tk.Label(
            topo_in,
            text=t("guia_titulo"),
            font=(FAMILIA_FONTE, 12, "bold"),
            bg=PALETA["card"],
            fg=PALETA["texto"],
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            topo_in,
            text=t("guia_subtitulo"),
            font=(FAMILIA_FONTE, 9),
            bg=PALETA["card"],
            fg=PALETA["texto_sec"],
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        rodape = tk.Frame(dlg, bg=PALETA["card"], padx=18, pady=10)
        rodape.pack(side="bottom", fill="x")
        tk.Frame(dlg, bg=PALETA["borda"], height=1).pack(side="bottom", fill="x")
        btn_fechar = BotaoAcao(
            rodape,
            text=t("btn_fechar"),
            command=dlg.destroy,
            fg_color=PALETA["primario"],
            hover_color=PALETA["primario_hover"],
            active_color=PALETA["primario_active"],
            cor_fundo=PALETA["card"],
            height=32,
            radius=6,
            padding_x=20,
            min_width=92,
        )
        btn_fechar.pack(side="right")

        btn_atualizar_ajuda = BotaoAcao(
            rodape,
            text=t("btn_atualizando") if getattr(self, "atualizacao_ativa", False) else t("btn_atualizar"),
            command=lambda: (dlg.destroy(), self.atualizar_ytdlp()),
            fg_color=PALETA["btn_sec"],
            hover_color=PALETA["btn_sec_hover"],
            active_color=PALETA["btn_sec_active"],
            text_color=PALETA["texto"],
            border_color=PALETA["borda_campo"],
            border_hover_color=PALETA["borda_campo_hover"],
            cor_fundo=PALETA["card"],
            font=(FAMILIA_FONTE, 9),
            state="disabled" if getattr(self, "atualizacao_ativa", False) else "normal",
            height=32,
            radius=6,
            padding_x=20,
            min_width=120,
            icon_name="refresh-cw",
            icon_size=15,
        )
        btn_atualizar_ajuda.pack(side="left")

        notebook = ttk.Notebook(dlg)
        notebook.pack(fill="both", expand=True, padx=14, pady=(10, 12))

        canvases_abas = []

        def criar_aba_secoes(titulo_aba, secoes):
            aba = tk.Frame(notebook, bg=PALETA["bg"])
            notebook.add(aba, text=titulo_aba)
            canvas = tk.Canvas(aba, bg=PALETA["bg"], bd=0, highlightthickness=0)
            scroll = ttk.Scrollbar(aba, orient="vertical", command=canvas.yview)
            conteudo = tk.Frame(canvas, bg=PALETA["bg"], padx=10, pady=10)
            janela_id = canvas.create_window((0, 0), window=conteudo, anchor="nw")
            conteudo.bind(
                "<Configure>",
                lambda _e, c=canvas: c.configure(scrollregion=c.bbox("all")),
            )
            canvas.bind(
                "<Configure>",
                lambda e, c=canvas, j=janela_id: c.itemconfigure(j, width=e.width),
            )
            canvas.configure(yscrollcommand=scroll.set)
            canvas.pack(side="left", fill="both", expand=True)
            scroll.pack(side="right", fill="y")
            canvases_abas.append(canvas)

            for ch_titulo, ch_corpo in secoes:
                card = tk.Frame(
                    conteudo,
                    bg=PALETA["card"],
                    highlightbackground=PALETA["borda"],
                    highlightthickness=1,
                    bd=0,
                    padx=14,
                    pady=10,
                )
                card.pack(fill="x", pady=(0, 8), padx=(0, 4))
                tk.Label(
                    card,
                    text=t(ch_titulo),
                    font=(FAMILIA_FONTE, 10, "bold"),
                    bg=PALETA["card"],
                    fg=PALETA["texto"],
                    anchor="w",
                ).pack(fill="x")
                tk.Label(
                    card,
                    text=t(ch_corpo),
                    font=(FAMILIA_FONTE, 9),
                    bg=PALETA["card"],
                    fg=PALETA["texto_sec"],
                    justify="left",
                    anchor="w",
                    wraplength=560,
                ).pack(fill="x", pady=(4, 0))

        secoes_uso = (
            ("guia_secao_passos", "guia_passos_texto"),
            ("guia_secao_urls", "guia_urls_texto"),
            ("guia_secao_modos", "guia_modos_texto"),
            ("guia_secao_fila_txt", "guia_fila_txt_texto"),
            ("guia_secao_login", "guia_login_texto"),
            ("guia_secao_prores", "guia_prores_texto"),
            ("guia_secao_referer", "guia_referer_texto"),
            ("guia_secao_atalhos", "guia_atalhos_texto"),
            ("guia_secao_tabela", "guia_tabela_texto"),
        )
        secoes_erros = (
            ("guia_erro_403_tit", "guia_erro_403_txt"),
            ("guia_erro_bot_tit", "guia_erro_bot_txt"),
            ("guia_erro_dpapi_tit", "guia_erro_dpapi_txt"),
            ("guia_erro_formato_tit", "guia_erro_formato_txt"),
            ("guia_erro_ffmpeg_tit", "guia_erro_ffmpeg_txt"),
            ("guia_erro_rede_tit", "guia_erro_rede_txt"),
        )

        criar_aba_secoes(t("guia_aba_uso"), secoes_uso)
        criar_aba_secoes(t("guia_aba_erros"), secoes_erros)

        def _rolar(evento):
            if not canvases_abas:
                return
            try:
                idx = notebook.index("current")
            except tk.TclError:
                idx = 0
            alvo = canvases_abas[min(idx, len(canvases_abas) - 1)]
            delta = getattr(evento, "delta", 0)
            if delta:
                alvo.yview_scroll(int(-1 * (delta / 120)), "units")
            elif getattr(evento, "num", None) == 4:
                alvo.yview_scroll(-3, "units")
            elif getattr(evento, "num", None) == 5:
                alvo.yview_scroll(3, "units")

        dlg.bind("<MouseWheel>", _rolar)
        dlg.bind("<Button-4>", _rolar)
        dlg.bind("<Button-5>", _rolar)
        dlg.bind("<Escape>", lambda _e: dlg.destroy())
