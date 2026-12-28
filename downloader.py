import hashlib
import importlib.metadata
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import uuid
import zipfile
from pathlib import Path

from config import (
    ARQUIVO_COOKIE,
    FORMATO_AUDIO_ORIGINAL,
    FORMATO_VIDEO_AUDIO_ORIGINAL,
    INTERVALO_VERIFICACAO_UPDATES,
    PASTA_SCRIPT,
    PREFIXO_DOWNLOAD_APP,
    URL_APP_RELEASES_API,
    URL_APP_RELEASES_PAGE,
    VERSAO_APP,
    atualizar_config_campos,
    carregar_config,
    invalidar_cache_argumentos,
    localizar_ferramenta,
    obter_argumentos_base,
    obter_argumentos_js,
    obter_executavel_ytdlp,
    opcoes_janela_oculta,
    resolver_arquivo_cookie,
)
from conversao import baixar_foto_item, converter_para_ae, limpar_arquivos_cancelados
from utils import (
    NAVEGADORES_COOKIES,
    conteudo_do_item,
    detectar_plataforma,
    extrair_video_id,
    formatar_duracao,
    formato_com_fallback,
    limpar_nome_arquivo,
    listar_fontes_cookie_fallback,
    montar_args_cookie,
    normalizar_formato_audio,
    normalizar_referer,
    precisa_cookies_erro,
)

_ULTIMA_ORIGEM_COOKIE_OK = None
_COOKIE_CACHE_LOCK = threading.Lock()
SEM_COOKIES = ("nenhum", "", "Sem cookies")
YOUTUBE_EXTRACTOR_ARGS_FALLBACK = (
    "youtube:player-client=default,-tv,-tv_samsung,-visionos,web_safari,web_embedded"
)


def _eh_erro_bot_youtube(texto):
    texto_lower = (texto or "").lower()
    return "not a bot" in texto_lower or "sign in to confirm" in texto_lower


def detectar_provedor_pot_token():
    """Retorna o nome do plugin PO Token instalado no Python (ex.: bgutil/getpot-wpc), ou None."""
    palavras_chave = ("getpot", "pot-provider", "pot_provider", "bgutil")
    try:
        for dist in importlib.metadata.distributions():
            nome = (dist.metadata.get("Name") or "").strip()
            nome_lower = nome.lower()
            if any(chave in nome_lower for chave in palavras_chave):
                return nome
    except Exception:
        return None
    return None


def _erro_acesso_cookie_navegador(texto):
    texto_lower = (texto or "").lower()
    indicadores = (
        "could not copy",
        "cookie database",
        "failed to decrypt",
        "dpapi",
        "10927",
        "permission denied",
        "keyring",
        "cannot access",
        "app-bound",
    )
    if any(ind in texto_lower for ind in indicadores):
        return True
    if ("locked" in texto_lower or "in use" in texto_lower) and "cookie" in texto_lower:
        return True
    return "could not find" in texto_lower and any(
        termo in texto_lower
        for termo in ("cookie", "profile", "firefox", "chrome", "brave", "edge", "opera", "vivaldi")
    )


def limpar_cache_cookie_ok():
    global _ULTIMA_ORIGEM_COOKIE_OK
    with _COOKIE_CACHE_LOCK:
        _ULTIMA_ORIGEM_COOKIE_OK = None


def _ordenar_fontes_com_cache(fontes, origem_preferida="auto"):
    with _COOKIE_CACHE_LOCK:
        ultimo = _ULTIMA_ORIGEM_COOKIE_OK
    if origem_preferida != "auto" or not ultimo or len(fontes) <= 1:
        return list(fontes)
    tipo_ok, val_ok = ultimo
    preferidas = [f for f in fontes if f[0] == tipo_ok and f[1] == val_ok]
    outras = [f for f in fontes if not (f[0] == tipo_ok and f[1] == val_ok)]
    return preferidas + outras


def _args_de_fonte_cookie(fonte):
    if not fonte:
        return []
    tipo, valor, _ = fonte
    if tipo == "browser":
        return montar_args_cookie(navegador=valor)
    if tipo == "arquivo":
        return montar_args_cookie(usar_arquivo=True, arquivo_cookie=valor)
    return []


def mover_sem_sobrescrever(origem, pasta_destino, lock=None, reservados=None):
    """Move origem para pasta_destino sem sobrescrever: gera 'Nome (2).ext' quando já existe."""
    origem = Path(origem)
    pasta_destino = Path(pasta_destino)
    pasta_destino.mkdir(parents=True, exist_ok=True)
    alvo_base = pasta_destino / origem.name

    def escolher_destino():
        destino = alvo_base
        sufixo = 2
        while destino.exists() or (reservados is not None and destino in reservados):
            destino = pasta_destino / f"{origem.stem} ({sufixo}){origem.suffix}"
            sufixo += 1
        if reservados is not None:
            reservados.add(destino)
        return destino

    if lock is not None:
        with lock:
            destino = escolher_destino()
    else:
        destino = escolher_destino()

    try:
        shutil.move(str(origem), str(destino))
    finally:
        if reservados is not None:
            if lock is not None:
                with lock:
                    reservados.discard(destino)
            else:
                reservados.discard(destino)

    # Move legendas laterais (.srt) acompanhando o mesmo nome base
    try:
        for arq in list(origem.parent.glob("*.srt")):
            if arq == origem or not arq.is_file():
                continue
            if arq.name.startswith(f"{origem.stem}."):
                resto = arq.name[len(origem.stem) :]
                destino_leg = pasta_destino / f"{destino.stem}{resto}"
                if not destino_leg.exists():
                    shutil.move(str(arq), str(destino_leg))
    except OSError:
        pass
    return destino


def _limpar_pasta_tmp(pasta_tmp):
    if not pasta_tmp:
        return
    pasta = Path(pasta_tmp)
    try:
        if pasta.exists():
            shutil.rmtree(pasta, ignore_errors=True)
        pai = pasta.parent
        if pai.name == ".baixador_tmp" and pai.is_dir() and not any(pai.iterdir()):
            pai.rmdir()
    except OSError:
        pass


def montar_comando_ytdlp(
    item,
    pasta_saida,
    usar_download_archive=False,
    cookie_fonte=None,
    sem_aria2c=False,
    extractor_args=None,
    pasta_archive=None,
):
    comando = [
        obter_executavel_ytdlp(),
        *obter_argumentos_base(incluir_aria2c=not sem_aria2c),
        "--encoding",
        "utf-8",
        "--no-playlist",
    ]
    if extractor_args:
        comando.extend(("--extractor-args", extractor_args))
    referer = normalizar_referer(item.get("referer", ""))
    if referer:
        comando.extend(("--referer", referer))
    ffmpeg = localizar_ferramenta("ffmpeg")
    if ffmpeg:
        comando.extend(("--ffmpeg-location", ffmpeg))
    video_codec = (item.get("video_codec") or "").lower()
    audio_codec = (item.get("audio_codec") or "").lower()
    formato_saida = (
        "mp4"
        if (
            not video_codec
            and not audio_codec
            or video_codec.startswith(("avc1", "h264"))
            and audio_codec.startswith(("mp4a", "aac"))
        )
        else "mkv"
    )
    if cookie_fonte is not None:
        args_cookie = _args_de_fonte_cookie(cookie_fonte)
    else:
        origem_item = (item.get("cookie_origem") or "").strip().lower()
        if item.get("cookies") and origem_item in NAVEGADORES_COOKIES:
            args_cookie = montar_args_cookie(navegador=origem_item)
        else:
            cookie_arq = resolver_arquivo_cookie()
            args_cookie = montar_args_cookie(
                usar_arquivo=item.get("cookies") and cookie_arq.exists(),
                arquivo_cookie=cookie_arq,
            )
    comando.extend(args_cookie)
    if usar_download_archive:
        base_archive = Path(pasta_archive) if pasta_archive is not None else Path(pasta_saida)
        arquivo_archive = base_archive / ".baixador_archive.txt"
        comando.extend(("--download-archive", str(arquivo_archive)))

    if item.get("sobrescrever", False):
        comando.extend(("--force-overwrites",))
    else:
        comando.extend(("--no-overwrites",))

    if item.get("trecho"):
        inicio, fim = item["trecho"]
        intervalo = limpar_nome_arquivo(f"{inicio}-{fim}")
        comando.extend(
            ("-P", str(pasta_saida), "-o", f"%(title)s [{intervalo}].%(ext)s")
        )
    else:
        comando.extend(("-P", str(pasta_saida), "-o", "%(title)s.%(ext)s"))

    conteudo = conteudo_do_item(item)
    if conteudo in ("video", "ambos"):
        comando.extend(("--embed-metadata",))
        if item.get("legendas"):
            comando.extend(
                ("--write-subs", "--write-auto-subs", "--sub-langs", "pt,pt-BR,en", "--convert-subs", "srt")
            )
        if item.get("embutir_capa") and not item.get("converter_ae"):
            comando.extend(("--embed-thumbnail",))

    if item.get("capitulos"):
        comando.extend(("--split-chapters",))

    if conteudo == "audio":
        formato = formato_com_fallback(item.get("audio", ""), FORMATO_AUDIO_ORIGINAL)
        audio_fmt = normalizar_formato_audio(item.get("audio_formato", "wav"))
        comando.extend(("-f", formato, "-x", "--audio-format", audio_fmt))
        if audio_fmt in ("mp3", "m4a"):
            comando.extend(("--audio-quality", "0"))
        if item.get("embutir_capa") and audio_fmt in ("mp3", "m4a", "flac"):
            comando.extend(("--embed-thumbnail",))
        comando.extend(("--embed-metadata",))
    elif conteudo == "video":
        formato = formato_com_fallback(item.get("video", ""), "bestvideo")
        comando.extend(("-f", formato))
    else:
        video_formato = (item.get("video") or "").strip()
        audio_formato = (item.get("audio") or "").strip()
        if video_formato and audio_formato:
            formato = formato_com_fallback(
                f"{video_formato}+{audio_formato}",
                FORMATO_VIDEO_AUDIO_ORIGINAL,
            )
        elif (
            video_formato
            and not item.get("video_combinado")
            and video_formato != FORMATO_VIDEO_AUDIO_ORIGINAL
            and "+" not in video_formato
            and "/" not in video_formato
        ):
            formato = f"{video_formato}+{FORMATO_AUDIO_ORIGINAL}/{video_formato}/{FORMATO_VIDEO_AUDIO_ORIGINAL}"
        else:
            formato = formato_com_fallback(
                video_formato, FORMATO_VIDEO_AUDIO_ORIGINAL
            )
        comando.extend(("-f", formato, "--merge-output-format", formato_saida))

    if item.get("opcao") == 4 and item.get("trecho"):
        inicio, fim = item["trecho"]
        comando.extend(
            ("--download-sections", f"*{inicio}-{fim}", "--force-keyframes-at-cuts")
        )

    ordem_codec = (
        "res,vcodec:h264,acodec:aac"
        if item.get("converter_ae", False)
        else "vcodec:h264,acodec:aac,res"
    )
    comando.extend(("-S", ordem_codec, "--", item["link"]))
    Path(pasta_saida).mkdir(parents=True, exist_ok=True)
    return comando


def executar_download_item(app, idx):
    item = app.itens[idx]
    conteudo = conteudo_do_item(item)
    pausa_contador = app._pausa_contador
    if app.cancelado or app.pausado:
        item["status"] = "pausado" if app.pausado and not app.cancelado else "cancelado"
        app.mensagens.put(("lista", None))
        return False
    if item.get("foto"):
        return baixar_foto_item(app, idx, pausa_contador)

    item.pop("arquivo", None)
    item.pop("_parciais", None)
    app.mensagens.put(("progresso_item_reset", idx))
    app.mensagens.put(("progresso_item", (idx, 0)))
    app.mensagens.put(("lista", None))
    app.registrar(f"Iniciando: {item['link']}")

    ultimo_caminho = None
    caminhos_destino = []
    caminhos_mesclados = []
    caminhos_capitulos = []
    caminhos_existentes = []
    em_split_chapters = False
    pulado_archive = False
    ultimas_linhas_saida = []
    inicio_download = time.time()
    usar_pasta_tmp = not item.get("sobrescrever", False)
    if usar_pasta_tmp:
        pasta_tmp_salva = item.get("_pasta_tmp")
        if pasta_tmp_salva and Path(pasta_tmp_salva).is_dir():
            pasta_trabalho = Path(pasta_tmp_salva)
        else:
            pasta_trabalho = (
                Path(app.pasta_saida) / ".baixador_tmp" / f"{idx}_{uuid.uuid4().hex[:8]}"
            )
            item["_pasta_tmp"] = str(pasta_trabalho)
    else:
        pasta_trabalho = Path(app.pasta_saida)

    if conteudo == "audio":
        formato_configurado = item.get("audio") or ""
    else:
        formato_configurado = item.get("video") or ""
    if (
        item.get("opcao", 3) in (3, 4)
        and item.get("audio")
        and formato_configurado
        and "+" not in formato_configurado
        and "/" not in formato_configurado
    ):
        formato_configurado = f"{formato_configurado}+{item['audio']}"
    total_streams = max(
        (seletor.count("+") + 1 for seletor in formato_configurado.split("/")),
        default=1,
    )
    origem_pref = (
        item.get("cookie_origem")
        or getattr(app, "_origem_cookies_ativa", "auto")
        or "auto"
    )
    fontes_disponiveis = _ordenar_fontes_com_cache(
        listar_fontes_cookie_fallback(
            resolver_arquivo_cookie(), origem_preferida=origem_pref
        ),
        origem_preferida=origem_pref,
    )
    tentadas = set()
    fonte_atual = None
    if item.get("cookies") and fontes_disponiveis:
        fonte_atual = fontes_disponiveis[0]
        tentadas.add((fonte_atual[0], fonte_atual[1]))
    tentou_sem_cookies = fonte_atual is None
    houve_bloqueio_cookie = False
    houve_erro_bot_youtube = False
    eh_vimeo = detectar_plataforma(item["link"]) == "Vimeo"
    eh_youtube = detectar_plataforma(item["link"]) == "YouTube"
    sem_aria2c = False
    tentou_sem_aria2c = False
    extractor_args_extra = None
    tentou_player_client_alt = False
    global _ULTIMA_ORIGEM_COOKIE_OK

    while True:
        stream_atual = 0
        fallback_registrado = False
        ultimas_linhas_saida = []
        try:
            opcoes_posix = {"start_new_session": True} if os.name != "nt" else {}
            comando = montar_comando_ytdlp(
                item,
                pasta_trabalho,
                usar_download_archive=getattr(
                    app,
                    "_usar_archive_ativo",
                    False,
                ),
                cookie_fonte=fonte_atual,
                sem_aria2c=sem_aria2c,
                extractor_args=extractor_args_extra,
                pasta_archive=app.pasta_saida,
            )
            processo = subprocess.Popen(
                comando,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                **opcoes_posix,
                **opcoes_janela_oculta(),
            )
            app.adicionar_processo(processo)
            if app.cancelado or app.pausado:
                app.encerrar_processo()
            try:
                for linha in processo.stdout:
                    linha_limpa = linha.rstrip()
                    app.registrar(linha_limpa)
                    if linha_limpa:
                        ultimas_linhas_saida.append(linha_limpa)
                        del ultimas_linhas_saida[:-8]

                    if "[SplitChapters]" in linha_limpa:
                        em_split_chapters = True
                    if "has already been recorded in the archive" in linha_limpa:
                        pulado_archive = True

                    caminho_destino = re.search(
                        r"\[(?:download|ExtractAudio|SplitChapters|Fixup[^\]]*)\]\s+Destination:\s*(.+)$",
                        linha_limpa,
                    )
                    if caminho_destino:
                        caminho = Path(caminho_destino.group(1).strip().strip('"'))
                        ultimo_caminho = caminho
                        if em_split_chapters:
                            caminhos_capitulos.append(caminho)
                        else:
                            caminhos_destino.append(caminho)
                    caminho_mesclado = re.search(
                        r"(?:\[Merger\]\s+)?Merging formats into:?\s+(.+)$",
                        linha_limpa,
                    )
                    if caminho_mesclado:
                        caminho = Path(caminho_mesclado.group(1).strip().strip('"'))
                        ultimo_caminho = caminho
                        caminhos_mesclados.append(caminho)
                    caminho_existente = re.search(
                        r"\[download\]\s+(.+?)\s+has already been downloaded",
                        linha_limpa,
                    )
                    if caminho_existente:
                        caminho = Path(caminho_existente.group(1).strip().strip('"'))
                        ultimo_caminho = caminho
                        caminhos_existentes.append(caminho)

                    formatos_selecionados = re.search(
                        r"Downloading\s+(\d+)\s+format\(s\):\s*(.+)$", linha_limpa
                    )
                    if formatos_selecionados:
                        total_streams = max(1, int(formatos_selecionados.group(1)))
                        preferido = formato_configurado.split("/", 1)[0].strip()
                        if (
                            not fallback_registrado
                            and re.fullmatch(r"\d+(?:\+\d+)*", preferido)
                            and formatos_selecionados.group(2).strip() != preferido
                        ):
                            fallback_registrado = True
                            app.registrar(
                                "Formato alternativo selecionado pelo yt-dlp: "
                                f"{formatos_selecionados.group(2).strip()}"
                            )
                        elif not fallback_registrado and "/" in formato_configurado:
                            fallback_registrado = True
                            app.registrar(
                                "Formato(s) efetivamente selecionado(s) pelo yt-dlp: "
                                f"{formatos_selecionados.group(2).strip()}"
                            )
                    if re.search(r"\[download\]\s+Destination:", linha_limpa):
                        stream_atual += 1

                    progresso = re.search(r"\[download\]\s+(\d+(?:\.\d+)?)%", linha_limpa)
                    if not progresso:
                        progresso = re.search(
                            r"\[#\S+\s+\S+/\S+\((\d+(?:\.\d+)?)%\)", linha_limpa
                        )
                    if progresso:
                        pct = float(progresso.group(1))
                        if stream_atual == 0:
                            stream_atual = 1
                        pct_total = (
                            (min(stream_atual, total_streams) - 1) * 100 + pct
                        ) / total_streams
                        if item.get("converter_ae", False) and conteudo in ("video", "ambos"):
                            pct_total *= 0.5
                        app.mensagens.put(("progresso_item", (idx, pct_total)))

                        tamanho = re.search(
                            r"of\s+~?\s*(\d+(?:\.\d+)?(?:[kKMGT]i?B))", linha_limpa
                        )
                        vel = re.search(
                            r"at\s+(\d+(?:\.\d+)?(?:[kKMGT]i?B/s))", linha_limpa
                        )
                        eta = re.search(r"ETA\s+(\d+:\d+(?::\d+)?)", linha_limpa)

                        info_parts = [f"Download: {pct:.1f}%"]
                        if tamanho:
                            info_parts.append(f"de {tamanho.group(1)}")
                        if vel:
                            info_parts.append(f"| {vel.group(1)}")
                        if eta:
                            info_parts.append(f"| ETA {eta.group(1)}")
                        app.mensagens.put(("status", " ".join(info_parts)))
            finally:
                if processo.stdout is not None:
                    try:
                        processo.stdout.close()
                    except OSError:
                        pass
                app.remover_processo(processo)
            codigo = processo.wait()
        except FileNotFoundError:
            mensagem_erro = "ERRO: yt-dlp não foi encontrado no PATH."
            app.registrar(mensagem_erro)
            app.mensagens.put(("erro", mensagem_erro))
            codigo = -1
        except OSError as erro:
            mensagem_erro = f"ERRO ao iniciar o download: {erro}"
            app.registrar(mensagem_erro)
            app.mensagens.put(("erro", mensagem_erro))
            codigo = -1

        if codigo == 0 and fonte_atual is not None:
            if fonte_atual[0] != "nenhum":
                with _COOKIE_CACHE_LOCK:
                    _ULTIMA_ORIGEM_COOKIE_OK = (fonte_atual[0], fonte_atual[1])
                item["cookie_origem"] = (
                    fonte_atual[1] if fonte_atual[0] == "browser" else "arquivo"
                )
                item["cookies"] = True
            elif houve_bloqueio_cookie:
                app.registrar(
                    "Download concluído sem cookies (os navegadores bloquearam a leitura DPAPI)."
                )

        if codigo != 0 and not app.cancelado and not app.pausado:
            saida_erro = "\n".join(ultimas_linhas_saida)
            if _eh_erro_bot_youtube(saida_erro):
                houve_erro_bot_youtube = True
            bloqueio_nav = (
                fonte_atual is not None
                and fonte_atual[0] != "nenhum"
                and _erro_acesso_cookie_navegador(saida_erro)
            )
            if bloqueio_nav:
                houve_bloqueio_cookie = True
            pede_auth = precisa_cookies_erro(saida_erro) or (
                eh_vimeo and fonte_atual is None
            )
            if bloqueio_nav or pede_auth:
                proxima = next(
                    (f for f in fontes_disponiveis if (f[0], f[1]) not in tentadas),
                    None,
                )
                if proxima is not None:
                    if bloqueio_nav:
                        app.registrar(
                            f"{fonte_atual[2]} bloqueou leitura dos cookies "
                            f"(DPAPI/bloqueio do navegador); tentando {proxima[2]}..."
                        )
                    else:
                        app.registrar(
                            f"Site solicitou autenticação/cookies; tentando automaticamente com {proxima[2]}..."
                        )
                    fonte_atual = proxima
                    tentadas.add((fonte_atual[0], fonte_atual[1]))
                    app.mensagens.put(
                        ("status", f"Tentando novamente com {fonte_atual[2]}...")
                    )
                    continue
                if bloqueio_nav and not tentou_sem_cookies:
                    tentou_sem_cookies = True
                    fonte_atual = SEM_COOKIES
                    app.registrar(
                        "Navegadores bloquearam os cookies (DPAPI); tentando novamente sem cookies..."
                    )
                    app.mensagens.put(
                        ("status", "Tentando novamente sem cookies...")
                    )
                    continue
            if (
                eh_youtube
                and (houve_erro_bot_youtube or _eh_erro_bot_youtube(saida_erro))
                and not tentou_player_client_alt
            ):
                tentou_player_client_alt = True
                extractor_args_extra = YOUTUBE_EXTRACTOR_ARGS_FALLBACK
                if bloqueio_nav:
                    fonte_atual = SEM_COOKIES
                    tentou_sem_cookies = True
                app.registrar(
                    "YouTube pediu verificação anti-bot; tentando clientes alternativos (sem tv_samsung/visionos)..."
                )
                app.mensagens.put(
                    ("status", "Tentando cliente alternativo do YouTube...")
                )
                continue
            usando_aria2c = "--downloader" in comando
            saida_lower = saida_erro.lower()
            erro_definitivo = (
                "http error 404" in saida_lower
                or "video unavailable" in saida_lower
                or "private video" in saida_lower
                or "has been removed" in saida_lower
                or ("not found" in saida_lower and "404" in saida_lower)
                or _eh_erro_bot_youtube(saida_lower)
                or _erro_acesso_cookie_navegador(saida_lower)
            )
            if (
                usando_aria2c
                and not tentou_sem_aria2c
                and not erro_definitivo
                and codigo > 0
            ):
                tentou_sem_aria2c = True
                sem_aria2c = True
                app.registrar(
                    "aria2c falhou neste servidor; tentando novamente com o downloader nativo do yt-dlp..."
                )
                app.mensagens.put(
                    ("status", "Tentando novamente sem aria2c...")
                )
                continue
        break

    if (
        (app.pausado or app._pausa_contador != pausa_contador)
        and not app.cancelado
        and codigo != 0
    ):
        item["_parciais"] = (
            ultimo_caminho,
            inicio_download,
            caminhos_destino + caminhos_mesclados + caminhos_capitulos,
        )
        item["status"] = "pausado"
        app.registrar("Pausado. O arquivo parcial foi preservado.")
        app.mensagens.put(("pausado", None))
        app.mensagens.put(("lista", None))
        return False

    if app.cancelado:
        if usar_pasta_tmp:
            _limpar_pasta_tmp(pasta_trabalho)
            item.pop("_pasta_tmp", None)
        else:
            limpar_arquivos_cancelados(
                app.pasta_saida,
                ultimo_caminho,
                inicio_download,
                extrair_video_id(item["link"]),
                caminhos_extras=caminhos_destino + caminhos_mesclados + caminhos_capitulos,
                registrar=app.registrar,
            )
        item["status"] = "cancelado"
        app.registrar(f"Cancelado: {item['link']}")
    else:
        if (
            codigo == 0
            and not pulado_archive
            and item.get("converter_ae", False)
            and conteudo in ("video", "ambos")
        ):
            if item.get("capitulos"):
                if not caminhos_capitulos:
                    vid = extrair_video_id(item["link"])
                    principais = set(
                        caminhos_mesclados + caminhos_destino + caminhos_existentes
                    )
                    try:
                        caminhos_capitulos = sorted(
                            arq
                            for arq in pasta_trabalho.glob("*")
                            if arq.is_file()
                            and arq not in principais
                            and arq.stat().st_mtime >= inicio_download
                            and (usar_pasta_tmp or not vid or vid in arq.name)
                            and arq.suffix.lower() in (".mp4", ".mkv", ".webm", ".mov")
                        )
                    except OSError:
                        caminhos_capitulos = []
                caminhos_conversao = list(
                    dict.fromkeys(
                        caminhos_capitulos
                        or caminhos_mesclados
                        or caminhos_destino
                        or caminhos_existentes
                    )
                )
            else:
                caminhos_conversao = [ultimo_caminho] if ultimo_caminho else []
            caminhos_conversao = [
                caminho
                for caminho in caminhos_conversao
                if caminho is not None and caminho.is_file()
            ]
            if caminhos_conversao:
                convertidos = []
                for caminho in caminhos_conversao:
                    convertido = converter_para_ae(app, idx, caminho, pausa_contador)
                    if convertido is None:
                        codigo = -1
                        break
                    convertidos.append(convertido)
                if codigo == 0 and convertidos:
                    ultimo_caminho = convertidos[-1]
                    item["arquivos"] = [str(caminho) for caminho in convertidos]
            else:
                aviso = "Não foi possível localizar o arquivo final para conversão."
                item["aviso"] = aviso
                app.registrar(f"Aviso: {aviso}")

        if (
            (app.pausado or app._pausa_contador != pausa_contador)
            and not app.cancelado
            and codigo != 0
        ):
            item["status"] = "pausado"
            app.registrar("Pausado. O arquivo parcial foi preservado.")
            app.mensagens.put(("pausado", None))
            app.mensagens.put(("lista", None))
            return False

        if codigo == 0 and usar_pasta_tmp and not pulado_archive:
            lock_dest = getattr(app, "_fila_lock", None)
            reservados_dest = getattr(app, "_ae_destinos_reservados", None)
            candidatos_finais = []
            if item.get("arquivos"):
                candidatos_finais = [Path(p) for p in item["arquivos"]]
            elif ultimo_caminho is not None:
                candidatos_finais = [ultimo_caminho]
            candidatos_finais = [p for p in candidatos_finais if p.is_file()]
            if not candidatos_finais and pasta_trabalho.is_dir():
                candidatos_finais = sorted(
                    arq
                    for arq in pasta_trabalho.iterdir()
                    if arq.is_file()
                    and not arq.name.endswith((".part", ".ytdl", ".srt"))
                )
            finais_movidos = []
            for origem_arq in candidatos_finais:
                try:
                    destino_arq = mover_sem_sobrescrever(
                        origem_arq, app.pasta_saida, lock=lock_dest, reservados=reservados_dest
                    )
                    finais_movidos.append(destino_arq)
                except OSError as erro:
                    app.registrar(f"Aviso ao mover arquivo final: {erro}")
                    finais_movidos.append(origem_arq)
            if finais_movidos:
                ultimo_caminho = finais_movidos[-1]
                if len(finais_movidos) > 1 or item.get("arquivos"):
                    item["arquivos"] = [str(p) for p in finais_movidos]
            # Move legendas restantes (caso o nome difira do arquivo principal)
            if pasta_trabalho.is_dir():
                for leg in list(pasta_trabalho.glob("*.srt")):
                    if leg.is_file():
                        try:
                            mover_sem_sobrescrever(
                                leg, app.pasta_saida, lock=lock_dest, reservados=reservados_dest
                            )
                        except OSError:
                            pass
            _limpar_pasta_tmp(pasta_trabalho)
            item.pop("_pasta_tmp", None)
        elif codigo == 0 and usar_pasta_tmp and pulado_archive:
            _limpar_pasta_tmp(pasta_trabalho)
            item.pop("_pasta_tmp", None)

        item["status"] = (
            "cancelado" if app.cancelado else "concluído" if codigo == 0 else "erro"
        )
        if pulado_archive and codigo == 0:
            item["aviso"] = "Pulado automaticamente (já consta no registro de downloads)."
        if codigo == 0 and ultimo_caminho is not None:
            item["arquivo"] = str(ultimo_caminho)
            if ultimo_caminho.exists():
                app.ultimo_baixado = ultimo_caminho
        if codigo == 0:
            app.mensagens.put(("progresso_item", (idx, 100)))
            app.registrar(f"Concluído: {item['link']}")
        elif app.cancelado:
            if usar_pasta_tmp:
                _limpar_pasta_tmp(pasta_trabalho)
                item.pop("_pasta_tmp", None)
            app.registrar(f"Cancelado durante a conversão: {item['link']}")
        else:
            mensagem_erro = (
                f"ERRO no download: código de saída {codigo}. "
                "Verifique a URL, a conexão e os formatos disponíveis."
            )
            if ultimas_linhas_saida:
                mensagem_erro += "\n\nDetalhes do yt-dlp:\n" + "\n".join(
                    ultimas_linhas_saida
                )
            if houve_bloqueio_cookie and "dpapi" not in mensagem_erro.lower():
                mensagem_erro += (
                    "\n\nAviso: a leitura dos cookies dos navegadores também foi "
                    "bloqueada pelo Windows (DPAPI)."
                )
            texto_erro_lower = mensagem_erro.lower()
            if (
                eh_vimeo
                and not normalizar_referer(item.get("referer", ""))
                and ("403" in texto_erro_lower or "forbidden" in texto_erro_lower)
            ):
                mensagem_erro += (
                    "\n\nDica Vimeo (403): preencha 'Referer (opcional)' com o endereço "
                    "da página onde o vídeo está incorporado."
                )
            if eh_youtube and houve_erro_bot_youtube:
                pot = detectar_provedor_pot_token()
                if pot:
                    mensagem_erro += f"\n\nPO Token detectado: {pot} (verifique se o serviço está ativo)."
                else:
                    mensagem_erro += (
                        "\n\nPO Token: nenhum provedor detectado (opcional: yt-dlp-getpot-wpc "
                        "ou bgutil-ytdlp-pot-provider)."
                    )
            app.registrar(mensagem_erro)
            app.mensagens.put(("erro", mensagem_erro))
    app.gravar_historico(item, codigo)
    app.mensagens.put(("lista", None))
    return not app.pausado and not app.cancelado


def consultar_formatos_link(
    mensagens, link, usar_cookies, origem_cookies="auto", referer=""
):
    global _ULTIMA_ORIGEM_COOKIE_OK
    referer_limpo = normalizar_referer(referer)

    def executar_consulta(fonte_cookie, extractor_args=None):
        comando = [
            obter_executavel_ytdlp(),
            *obter_argumentos_js(),
            "--encoding",
            "utf-8",
            "--no-playlist",
            "--dump-single-json",
            "--no-warnings",
            "--socket-timeout",
            "15",
        ]
        if extractor_args:
            comando.extend(("--extractor-args", extractor_args))
        if referer_limpo:
            comando.extend(("--referer", referer_limpo))
        comando.extend(_args_de_fonte_cookie(fonte_cookie))
        comando.extend(("--flat-playlist", "--", link))
        return subprocess.run(
            comando,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=90,
            **opcoes_janela_oculta(),
        )

    fontes_disponiveis = _ordenar_fontes_com_cache(
        listar_fontes_cookie_fallback(
            resolver_arquivo_cookie(), origem_preferida=origem_cookies
        ),
        origem_preferida=origem_cookies,
    )
    tentadas = set()
    fonte_atual = None
    if usar_cookies and fontes_disponiveis:
        fonte_atual = fontes_disponiveis[0]
        tentadas.add((fonte_atual[0], fonte_atual[1]))
    tentou_sem_cookies = fonte_atual is None
    houve_bloqueio_cookie = False
    houve_erro_bot_youtube = False
    erro_inicial_sem_cookies = ""
    eh_vimeo = detectar_plataforma(link) == "Vimeo"
    eh_youtube = detectar_plataforma(link) == "YouTube"
    extractor_args_extra = None
    tentou_player_client_alt = False

    try:
        while True:
            resultado = executar_consulta(fonte_atual, extractor_args=extractor_args_extra)
            if resultado.returncode == 0:
                if fonte_atual is not None and fonte_atual[0] != "nenhum":
                    with _COOKIE_CACHE_LOCK:
                        _ULTIMA_ORIGEM_COOKIE_OK = (fonte_atual[0], fonte_atual[1])
                    codigo_origem = (
                        fonte_atual[1] if fonte_atual[0] == "browser" else "arquivo"
                    )
                    mensagens.put(("cookie_origem_auto", (link, codigo_origem)))
                    mensagens.put(
                        (
                            "log",
                            f"Formatos carregados usando cookies de: {fonte_atual[2]}.",
                        )
                    )
                elif houve_bloqueio_cookie:
                    mensagens.put(
                        (
                            "log",
                            "Formatos carregados sem cookies (os navegadores bloquearam a leitura DPAPI).",
                        )
                    )
                break
            stderr_limpo = (resultado.stderr or "").strip()
            stdout_limpo = (resultado.stdout or "").strip()
            if stdout_limpo.lower() == "null":
                stdout_limpo = ""
            saida_err = stderr_limpo or stdout_limpo
            if _eh_erro_bot_youtube(saida_err):
                houve_erro_bot_youtube = True
            bloqueio_nav = (
                fonte_atual is not None
                and fonte_atual[0] != "nenhum"
                and _erro_acesso_cookie_navegador(saida_err)
            )
            if bloqueio_nav:
                houve_bloqueio_cookie = True
            elif fonte_atual is None and not erro_inicial_sem_cookies:
                erro_inicial_sem_cookies = saida_err
            pede_auth = precisa_cookies_erro(saida_err) or (
                eh_vimeo and fonte_atual is None
            )
            if not (bloqueio_nav or pede_auth):
                break
            proxima = next(
                (f for f in fontes_disponiveis if (f[0], f[1]) not in tentadas),
                None,
            )
            if proxima is None:
                if bloqueio_nav and not tentou_sem_cookies:
                    tentou_sem_cookies = True
                    fonte_atual = SEM_COOKIES
                    mensagens.put(
                        (
                            "log",
                            "Navegadores bloquearam os cookies (DPAPI); consultando sem cookies...",
                        )
                    )
                    mensagens.put(
                        ("status_consulta", (link, "Consultando sem cookies..."))
                    )
                    continue
                if (
                    eh_youtube
                    and (houve_erro_bot_youtube or _eh_erro_bot_youtube(saida_err))
                    and not tentou_player_client_alt
                ):
                    tentou_player_client_alt = True
                    extractor_args_extra = YOUTUBE_EXTRACTOR_ARGS_FALLBACK
                    if bloqueio_nav:
                        fonte_atual = SEM_COOKIES
                        tentou_sem_cookies = True
                    mensagens.put(
                        (
                            "log",
                            "YouTube pediu verificação anti-bot; tentando clientes alternativos (sem tv_samsung/visionos)...",
                        )
                    )
                    mensagens.put(
                        ("status_consulta", (link, "Tentando cliente alternativo do YouTube..."))
                    )
                    continue
                break
            if bloqueio_nav:
                mensagens.put(
                    (
                        "log",
                        f"{fonte_atual[2]} bloqueou os cookies (DPAPI/bloqueio); tentando {proxima[2]}...",
                    )
                )
            else:
                mensagens.put(
                    (
                        "log",
                        f"Site solicitou autenticação; consultando automaticamente com {proxima[2]}...",
                    )
                )
            fonte_atual = proxima
            tentadas.add((fonte_atual[0], fonte_atual[1]))
            mensagens.put(("status_consulta", (link, f"Consultando com {fonte_atual[2]}...")))
    except subprocess.TimeoutExpired:
        mensagens.put(("status_consulta", (link, "Falha ao consultar formatos (tempo esgotado)")))
        mensagens.put(("erro_consulta", (link, "ERRO: tempo esgotado ao consultar os formatos (90s).")))
        mensagens.put(("ocultar_card", link))
        return
    except OSError as erro:
        mensagens.put(("status_consulta", (link, "Falha ao consultar formatos")))
        mensagens.put(("erro_consulta", (link, f"ERRO ao consultar formatos: {erro}")))
        mensagens.put(("ocultar_card", link))
        return
    if resultado.returncode != 0:
        detalhe_erro = resultado.stderr.strip() or f"ERRO: código {resultado.returncode}"
        if erro_inicial_sem_cookies and _erro_acesso_cookie_navegador(detalhe_erro):
            detalhe_erro = (
                f"{erro_inicial_sem_cookies}\n\n"
                f"Aviso: também não foi possível ler os cookies do navegador ({detalhe_erro})."
            )
        elif houve_bloqueio_cookie and "dpapi" not in detalhe_erro.lower():
            detalhe_erro += (
                "\n\nAviso: os navegadores também bloquearam a leitura dos cookies (DPAPI)."
            )
        detalhe_lower = detalhe_erro.lower()
        if (
            eh_vimeo
            and not referer_limpo
            and ("403" in detalhe_lower or "forbidden" in detalhe_lower)
        ):
            detalhe_erro += (
                "\n\nDica Vimeo (403): informe o site onde o vídeo está incorporado "
                "no campo 'Referer (opcional)'."
            )
        if eh_youtube and houve_erro_bot_youtube:
            pot = detectar_provedor_pot_token()
            if not pot:
                detalhe_erro += (
                    "\n\nPO Token: nenhum provedor detectado (opcional: yt-dlp-getpot-wpc "
                    "ou bgutil-ytdlp-pot-provider)."
                )
        mensagens.put(("erro_consulta", (link, detalhe_erro)))
        mensagens.put(("status_consulta", (link, "Falha ao consultar formatos")))
        mensagens.put(("ocultar_card", link))
        return
    try:
        dados = json.loads(resultado.stdout)
    except json.JSONDecodeError:
        mensagens.put(("erro_consulta", (link, "ERRO: resposta JSON inválida.")))
        mensagens.put(("status_consulta", (link, "Falha ao consultar formatos")))
        mensagens.put(("ocultar_card", link))
        return

    if dados.get("_type") == "playlist" or "entries" in dados:
        titulo_playlist = dados.get("title", "Playlist")
        entries = dados.get("entries", []) or []
        mensagens.put(("playlist", (link, titulo_playlist, entries)))
        return

    formatos = dados.get("formats", [])
    titulo = dados.get("title", "Vídeo sem título")
    autor = dados.get("uploader") or dados.get("channel") or "Autor desconhecido"
    duracao = formatar_duracao(dados.get("duration"))
    info_str = f"{autor}  •  {duracao}"

    mensagens.put(("info_video", (link, titulo, info_str, dados.get("thumbnail"))))
    mensagens.put(("formatos", (link, formatos)))
    mensagens.put(("status_consulta", (link, "Formatos carregados com sucesso")))


_URL_FFMPEG_RELEASE_VERSION = "https://www.gyan.dev/ffmpeg/builds/release-version"
_URL_FFMPEG_RELEASE_ZIP = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"


def extrair_versao_ffmpeg(texto):
    """Extrai tupla numérica (maior, menor, patch) de builds de release do ffmpeg/ffprobe."""
    if not texto:
        return None
    primeira_linha = texto.strip().splitlines()[0]
    if re.search(r"\bversion\s+N-\d+", primeira_linha, re.IGNORECASE):
        return None
    match = re.search(r"(?:version\s+)?(\d+\.\d+(?:\.\d+)?)", primeira_linha, re.IGNORECASE)
    if not match:
        return None
    return tuple(int(parte) for parte in match.group(1).split("."))


def versao_eh_mais_nova(remota, local):
    """Compara tuplas de versão; retorna True apenas se remota > local."""
    if not remota or not local:
        return False
    tamanho = max(len(remota), len(local))
    r_pad = remota + (0,) * (tamanho - len(remota))
    l_pad = local + (0,) * (tamanho - len(local))
    return r_pad > l_pad


def precisa_verificar_atualizacoes(
    ultima_ts, agora=None, intervalo=INTERVALO_VERIFICACAO_UPDATES
):
    if agora is None:
        agora = time.time()
    try:
        ultimo = float(ultima_ts or 0)
    except (TypeError, ValueError):
        return True
    if ultimo <= 0:
        return True
    return (agora - ultimo) >= intervalo


def _pode_atualizar_agora(app):
    return (
        not getattr(app, "fila_ativa", False)
        and not getattr(app, "_fechando", False)
        and not getattr(app, "_interromper_atualizacao", False)
    )


def _executar_silencioso(comando, timeout=120):
    return subprocess.run(
        comando,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        **opcoes_janela_oculta(),
    )


def _obter_versao_ferramenta(caminho):
    try:
        res = _executar_silencioso([caminho, "-version"], timeout=15)
        if res.returncode == 0 and res.stdout:
            return extrair_versao_ffmpeg(res.stdout)
    except (OSError, subprocess.TimeoutExpired):
        pass
    return None


def _atualizar_ytdlp_silencioso(app):
    if not _pode_atualizar_agora(app):
        return False
    atualizado = False
    try:
        res = _executar_silencioso([obter_executavel_ytdlp(), "-U"], timeout=120)
        saida = ((res.stdout or "") + "\n" + (res.stderr or "")).strip()
        saida_lower = saida.lower()
        if res.returncode == 0:
            if "updating" in saida_lower or "updated yt-dlp" in saida_lower:
                invalidar_cache_argumentos()
                app.registrar("yt-dlp atualizado em segundo plano.")
                atualizado = True
            return atualizado
        # Caso yt-dlp tenha sido instalado via winget ou pip, tenta o gerenciador correspondente
        if "winget" in saida_lower and shutil.which("winget") and _pode_atualizar_agora(app):
            res_w = _executar_silencioso(
                [
                    "winget",
                    "upgrade",
                    "--id",
                    "yt-dlp.yt-dlp",
                    "--exact",
                    "--silent",
                    "--accept-package-agreements",
                    "--accept-source-agreements",
                    "--disable-interactivity",
                ],
                timeout=180,
            )
            saida_w = ((res_w.stdout or "") + (res_w.stderr or "")).lower()
            if res_w.returncode == 0 and (
                "successfully installed" in saida_w or "instalado com êxito" in saida_w
            ):
                invalidar_cache_argumentos()
                app.registrar("yt-dlp atualizado em segundo plano (winget).")
                atualizado = True
        elif (
            "pip" in saida_lower
            and not getattr(sys, "frozen", False)
            and _pode_atualizar_agora(app)
        ):
            res_p = _executar_silencioso(
                [sys.executable, "-m", "pip", "install", "-U", "--quiet", "yt-dlp"],
                timeout=180,
            )
            if res_p.returncode == 0:
                invalidar_cache_argumentos()
                atualizado = True
    except (OSError, subprocess.TimeoutExpired):
        pass
    return atualizado


def _atualizar_ffmpeg_local_silencioso(app, ffmpeg_local, ffprobe_local):
    if os.name != "nt" or not _pode_atualizar_agora(app):
        return False
    versao_ffmpeg = _obter_versao_ferramenta(str(ffmpeg_local)) if ffmpeg_local.exists() else None
    versao_ffprobe = (
        _obter_versao_ferramenta(str(ffprobe_local)) if ffprobe_local.exists() else None
    )
    versao_atual = versao_ffmpeg or versao_ffprobe
    # Se for build nightly/git não-release, preserva como está
    if versao_atual is None and (ffmpeg_local.exists() or ffprobe_local.exists()):
        return False
    try:
        req = urllib.request.Request(
            _URL_FFMPEG_RELEASE_VERSION, headers={"User-Agent": "Baixador/1.0"}
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            versao_remota = extrair_versao_ffmpeg(resp.read().decode("utf-8", errors="replace"))
    except (OSError, ValueError):
        return False
    if not versao_remota:
        return False
    precisa_trocar = (
        versao_eh_mais_nova(versao_remota, versao_atual)
        or (ffmpeg_local.exists() and not ffprobe_local.exists())
        or (ffprobe_local.exists() and not ffmpeg_local.exists())
    )
    if not precisa_trocar or not _pode_atualizar_agora(app):
        return False

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            zip_path = Path(tmpdir) / "ffmpeg.zip"
            req_zip = urllib.request.Request(
                _URL_FFMPEG_RELEASE_ZIP, headers={"User-Agent": "Baixador/1.0"}
            )
            with urllib.request.urlopen(req_zip, timeout=180) as resp, zip_path.open("wb") as out:
                while True:
                    if not _pode_atualizar_agora(app):
                        return False
                    bloco = resp.read(256 * 1024)
                    if not bloco:
                        break
                    out.write(bloco)
            if not _pode_atualizar_agora(app):
                return False
            with zipfile.ZipFile(zip_path, "r") as zf:
                alvos = {}
                for nome in zf.namelist():
                    base = Path(nome).name.lower()
                    if base in ("ffmpeg.exe", "ffprobe.exe"):
                        alvos[base] = nome
                if "ffmpeg.exe" not in alvos or "ffprobe.exe" not in alvos:
                    return False
                novos = []
                for base, membro in alvos.items():
                    destino = PASTA_SCRIPT / base
                    temp_dest = PASTA_SCRIPT / f".{base}.new"
                    with zf.open(membro, "r") as origem, temp_dest.open("wb") as dest:
                        shutil.copyfileobj(origem, dest)
                    if temp_dest.stat().st_size < 100 * 1024:
                        temp_dest.unlink(missing_ok=True)
                        for p_tmp, _ in novos:
                            p_tmp.unlink(missing_ok=True)
                        return False
                    with temp_dest.open("rb") as chk:
                        if chk.read(2) != b"MZ":
                            temp_dest.unlink(missing_ok=True)
                            for p_tmp, _ in novos:
                                p_tmp.unlink(missing_ok=True)
                            return False
                    novos.append((temp_dest, destino))
            try:
                if not _pode_atualizar_agora(app):
                    for temp_dest, _ in novos:
                        temp_dest.unlink(missing_ok=True)
                    return False
                for temp_dest, destino in novos:
                    os.replace(temp_dest, destino)
                versao_txt = ".".join(str(p) for p in versao_remota)
                app.registrar(f"ffmpeg e ffprobe atualizados em segundo plano ({versao_txt}).")
                return True
            except OSError:
                for temp_dest, _ in novos:
                    temp_dest.unlink(missing_ok=True)
                return False
    except (OSError, zipfile.BadZipFile, ValueError):
        return False


def _atualizar_ffmpeg_winget_silencioso(app):
    if os.name != "nt" or not shutil.which("winget") or not _pode_atualizar_agora(app):
        return False
    for pacote_id in ("Gyan.FFmpeg", "BtbN.FFmpeg.GPL"):
        if not _pode_atualizar_agora(app):
            return False
        try:
            res = _executar_silencioso(
                [
                    "winget",
                    "upgrade",
                    "--id",
                    pacote_id,
                    "--exact",
                    "--silent",
                    "--accept-package-agreements",
                    "--accept-source-agreements",
                    "--disable-interactivity",
                ],
                timeout=240,
            )
            saida = ((res.stdout or "") + "\n" + (res.stderr or "")).lower()
            if res.returncode == 0 and (
                "successfully installed" in saida or "instalado com êxito" in saida
            ):
                app.registrar(f"ffmpeg/ffprobe atualizados em segundo plano ({pacote_id}).")
                return True
            if "no available upgrade" in saida or "nenhuma atualização" in saida:
                return False
            if "no installed package" not in saida and "nenhum pacote instalado" not in saida:
                # Pacote encontrado ou erro transitório — não tenta o segundo pacote
                return False
        except (OSError, subprocess.TimeoutExpired):
            return False
    return False


def _atualizar_ffmpeg_suite_silencioso(app):
    if not _pode_atualizar_agora(app):
        return False
    ext = ".exe" if os.name == "nt" else ""
    ffmpeg_local = PASTA_SCRIPT / f"ffmpeg{ext}"
    ffprobe_local = PASTA_SCRIPT / f"ffprobe{ext}"
    if ffmpeg_local.exists() or ffprobe_local.exists():
        return _atualizar_ffmpeg_local_silencioso(app, ffmpeg_local, ffprobe_local)
    if localizar_ferramenta("ffmpeg") or localizar_ferramenta("ffprobe"):
        return _atualizar_ffmpeg_winget_silencioso(app)
    return False


def atualizar_componentes_silencioso(app):
    """Verifica e atualiza yt-dlp, ffmpeg e ffprobe silenciosamente em segundo plano."""
    try:
        if not _pode_atualizar_agora(app):
            return
        cfg = carregar_config()
        if not precisa_verificar_atualizacoes(cfg.get("ultima_verificacao_updates")):
            return
        app.mensagens.put(("atualizacao_inicio", None))
        try:
            _atualizar_ytdlp_silencioso(app)
            if _pode_atualizar_agora(app):
                mudou_ffmpeg = _atualizar_ffmpeg_suite_silencioso(app)
                if mudou_ffmpeg:
                    app.mensagens.put(("badges", None))
            if _pode_atualizar_agora(app):
                atualizar_config_campos(ultima_verificacao_updates=time.time())
        finally:
            app.mensagens.put(("atualizacao_fim", None))
    except Exception as erro:
        try:
            app.registrar(f"Aviso na verificação automática em segundo plano: {erro}")
        except Exception:
            pass


def atualizar_ytdlp_manual(app):
    """Atualiza o yt-dlp manualmente e envia o resultado visível para a interface."""
    app.registrar("Verificando atualizações do yt-dlp...")
    executavel = obter_executavel_ytdlp()
    try:
        res = _executar_silencioso([executavel, "-U"], timeout=120)
    except FileNotFoundError:
        msg = "yt-dlp não foi encontrado no PATH nem na pasta do aplicativo."
        app.registrar(f"ERRO: {msg}")
        app.mensagens.put(("update_ytdlp_fim", ("Atualizar yt-dlp", msg, True)))
        return
    except subprocess.TimeoutExpired:
        msg = "Tempo esgotado ao tentar atualizar o yt-dlp (120s). Verifique sua conexão."
        app.registrar(f"ERRO: {msg}")
        app.mensagens.put(("update_ytdlp_fim", ("Atualizar yt-dlp", msg, True)))
        return
    except OSError as erro:
        msg = f"Não foi possível executar o yt-dlp para atualizar: {erro}"
        app.registrar(f"ERRO: {msg}")
        app.mensagens.put(("update_ytdlp_fim", ("Atualizar yt-dlp", msg, True)))
        return

    saida = ((res.stdout or "") + "\n" + (res.stderr or "")).strip()
    saida_lower = saida.lower()

    if res.returncode == 0:
        atualizar_config_campos(ultima_verificacao_updates=time.time())
        if "up to date" in saida_lower or "up-to-date" in saida_lower:
            app.registrar("yt-dlp já está na versão mais recente.")
            resumo = saida or "O yt-dlp já está na versão mais recente."
            app.mensagens.put(
                ("update_ytdlp_fim", ("yt-dlp atualizado", resumo, False))
            )
            return
        if "updating" in saida_lower or "updated yt-dlp" in saida_lower:
            invalidar_cache_argumentos()
            app.registrar("yt-dlp atualizado com sucesso.")
            resumo = saida or "yt-dlp atualizado com sucesso."
            app.mensagens.put(
                ("update_ytdlp_fim", ("yt-dlp atualizado", resumo, False))
            )
            return
        app.registrar("Verificação do yt-dlp concluída.")
        app.mensagens.put(
            (
                "update_ytdlp_fim",
                ("Atualizar yt-dlp", saida or "Verificação concluída.", False),
            )
        )
        return

    # Fallback quando instalado via winget
    if "winget" in saida_lower and shutil.which("winget"):
        try:
            res_w = _executar_silencioso(
                [
                    "winget",
                    "upgrade",
                    "--id",
                    "yt-dlp.yt-dlp",
                    "--exact",
                    "--accept-package-agreements",
                    "--accept-source-agreements",
                    "--disable-interactivity",
                ],
                timeout=180,
            )
            saida_w = ((res_w.stdout or "") + "\n" + (res_w.stderr or "")).strip()
            saida_w_lower = saida_w.lower()
            if (
                "no available upgrade" in saida_w_lower
                or "nenhuma atualização" in saida_w_lower
                or res_w.returncode == -1978335189
                or "8a15002b" in saida_w_lower
            ):
                atualizar_config_campos(ultima_verificacao_updates=time.time())
                msg = "O yt-dlp (via winget) já está na versão mais recente."
                app.registrar(msg)
                app.mensagens.put(
                    ("update_ytdlp_fim", ("yt-dlp atualizado", msg, False))
                )
                return
            if res_w.returncode == 0 and (
                "successfully installed" in saida_w_lower
                or "instalado com êxito" in saida_w_lower
            ):
                invalidar_cache_argumentos()
                atualizar_config_campos(ultima_verificacao_updates=time.time())
                msg = "yt-dlp atualizado com sucesso via winget!"
                app.registrar(msg)
                app.mensagens.put(
                    ("update_ytdlp_fim", ("yt-dlp atualizado", msg, False))
                )
                return
            msg_erro = saida_w or saida or f"Erro ao atualizar via winget (código {res_w.returncode})."
            app.registrar(f"ERRO ao atualizar yt-dlp (winget): {msg_erro}")
            app.mensagens.put(
                ("update_ytdlp_fim", ("Erro ao atualizar yt-dlp", msg_erro, True))
            )
            return
        except (OSError, subprocess.TimeoutExpired) as erro:
            msg = f"Falha ao atualizar via winget: {erro}"
            app.registrar(f"ERRO: {msg}")
            app.mensagens.put(
                ("update_ytdlp_fim", ("Erro ao atualizar yt-dlp", msg, True))
            )
            return

    # Fallback quando instalado via pip (somente fora do .exe congelado)
    if "pip" in saida_lower and not getattr(sys, "frozen", False):
        try:
            res_p = _executar_silencioso(
                [sys.executable, "-m", "pip", "install", "-U", "yt-dlp"],
                timeout=180,
            )
            saida_p = ((res_p.stdout or "") + "\n" + (res_p.stderr or "")).strip()
            if res_p.returncode == 0:
                invalidar_cache_argumentos()
                atualizar_config_campos(ultima_verificacao_updates=time.time())
                msg = "yt-dlp atualizado com sucesso via pip."
                app.registrar(msg)
                app.mensagens.put(
                    ("update_ytdlp_fim", ("yt-dlp atualizado", msg, False))
                )
                return
            msg_erro = saida_p or f"Erro ao atualizar via pip (código {res_p.returncode})."
            app.registrar(f"ERRO ao atualizar yt-dlp (pip): {msg_erro}")
            app.mensagens.put(
                ("update_ytdlp_fim", ("Erro ao atualizar yt-dlp", msg_erro, True))
            )
            return
        except (OSError, subprocess.TimeoutExpired) as erro:
            msg = f"Falha ao atualizar via pip: {erro}"
            app.registrar(f"ERRO: {msg}")
            app.mensagens.put(
                ("update_ytdlp_fim", ("Erro ao atualizar yt-dlp", msg, True))
            )
            return

    msg_erro = saida or f"Não foi possível atualizar o yt-dlp (código {res.returncode})."
    app.registrar(f"ERRO ao atualizar yt-dlp: {msg_erro}")
    app.mensagens.put(
        ("update_ytdlp_fim", ("Erro ao atualizar yt-dlp", msg_erro, True))
    )


_URL_YTDLP_RELEASE_API = "https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest"


def _normalizar_tupla_versao_ytdlp(versao):
    texto = str(versao or "").strip().lstrip("vV")
    match = re.search(r"(\d{4})\.(\d{1,2})\.(\d{1,2})(?:\.(\d+))?", texto)
    if not match:
        return None
    partes = [int(match.group(1)), int(match.group(2)), int(match.group(3))]
    if match.group(4) is not None:
        partes.append(int(match.group(4)))
    return tuple(partes)


def comparar_versao_ytdlp(versao_local, versao_remota):
    """Retorna True se versao_remota for mais recente que versao_local."""
    t_local = _normalizar_tupla_versao_ytdlp(versao_local)
    t_remota = _normalizar_tupla_versao_ytdlp(versao_remota)
    if not t_local or not t_remota:
        return False
    # Iguala comprimento para comparar ex.: 2026.01.10 vs 2026.01.10.235900
    if len(t_local) < len(t_remota):
        t_local = t_local + (0,) * (len(t_remota) - len(t_local))
    elif len(t_remota) < len(t_local):
        t_remota = t_remota + (0,) * (len(t_local) - len(t_remota))
    return t_remota > t_local


def obter_versao_ytdlp(executavel=None, timeout=15):
    """Consulta a versão instalada do yt-dlp executando '--version'."""
    alvo = executavel or obter_executavel_ytdlp()
    try:
        res = _executar_silencioso([alvo, "--version"], timeout=timeout)
        if res.returncode == 0 and (res.stdout or "").strip():
            return res.stdout.strip().splitlines()[0].strip()
    except (OSError, subprocess.TimeoutExpired):
        pass
    return None


def verificar_ytdlp_desatualizado(executavel=None, timeout=8, url_api=_URL_YTDLP_RELEASE_API):
    """Compara a versão local do yt-dlp com a última release oficial no GitHub."""
    versao_local = obter_versao_ytdlp(executavel=executavel)
    if not versao_local:
        return {
            "desatualizado": False,
            "local": None,
            "remota": None,
            "erro": "yt-dlp não encontrado ou não respondeu.",
        }
    try:
        req = urllib.request.Request(
            url_api,
            headers={
                "User-Agent": "Baixador/1.0",
                "Accept": "application/vnd.github+json",
            },
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dados = json.loads(resp.read().decode("utf-8", errors="replace"))
        versao_remota = str(dados.get("tag_name") or "").strip().lstrip("vV")
    except (OSError, ValueError, json.JSONDecodeError) as erro:
        return {
            "desatualizado": False,
            "local": versao_local,
            "remota": None,
            "erro": str(erro),
        }
    if not versao_remota:
        return {
            "desatualizado": False,
            "local": versao_local,
            "remota": None,
            "erro": "Versão remota vazia.",
        }
    desatualizado = comparar_versao_ytdlp(versao_local, versao_remota)
    return {
        "desatualizado": desatualizado,
        "local": versao_local,
        "remota": versao_remota,
        "erro": None,
    }


def notificar_ytdlp_desatualizado_em_segundo_plano(app):
    """Worker de thread que verifica se o yt-dlp está desatualizado e avisa a UI sem travar."""
    try:
        if getattr(app, "_fechando", False) or getattr(app, "atualizacao_ativa", False):
            return
        info = verificar_ytdlp_desatualizado()
        if getattr(app, "_fechando", False):
            return
        if info.get("desatualizado"):
            local = info.get("local") or "?"
            remota = info.get("remota") or "?"
            app.registrar(
                f"Aviso: yt-dlp desatualizado ({local} → {remota} disponível)."
            )
            app.mensagens.put(("ytdlp_desatualizado", (local, remota)))
    except Exception as erro:
        try:
            app.registrar(f"Aviso ao verificar versão do yt-dlp: {erro}")
        except Exception:
            pass


def _normalizar_tupla_versao_app(versao):
    texto = str(versao or "").strip().lstrip("vV")
    match = re.match(r"^(\d+)\.(\d+)(?:\.(\d+))?(?:\.(\d+))?", texto)
    if not match:
        return None
    partes = [int(p) for p in match.groups() if p is not None]
    while len(partes) < 3:
        partes.append(0)
    return tuple(partes)


def comparar_versao_app(versao_local, versao_remota):
    """Retorna True se versao_remota (ex.: v1.0.8) for mais nova que versao_local (ex.: 1.0.7)."""
    t_local = _normalizar_tupla_versao_app(versao_local)
    t_remota = _normalizar_tupla_versao_app(versao_remota)
    if not t_local or not t_remota:
        return False
    n = max(len(t_local), len(t_remota))
    t_local = t_local + (0,) * (n - len(t_local))
    t_remota = t_remota + (0,) * (n - len(t_remota))
    return t_remota > t_local


def verificar_atualizacao_app(
    versao_local=VERSAO_APP,
    timeout=8,
    url_api=URL_APP_RELEASES_API,
    prefixo_download=PREFIXO_DOWNLOAD_APP,
):
    """Consulta a última release oficial do Baixador no GitHub."""
    local_limpa = str(versao_local or "").strip().lstrip("vV")
    try:
        req = urllib.request.Request(
            url_api,
            headers={
                "User-Agent": f"Baixador/{local_limpa or '1.0'}",
                "Accept": "application/vnd.github+json",
            },
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            dados = json.loads(resp.read().decode("utf-8", errors="replace"))
    except (OSError, ValueError, json.JSONDecodeError) as erro:
        return {
            "disponivel": False,
            "local": local_limpa,
            "remota": None,
            "url_pagina": URL_APP_RELEASES_PAGE,
            "url_instalador": "",
            "nome_instalador": "",
            "tamanho": 0,
            "sha256": "",
            "erro": str(erro),
        }

    if dados.get("draft") or dados.get("prerelease"):
        return {
            "disponivel": False,
            "local": local_limpa,
            "remota": None,
            "url_pagina": URL_APP_RELEASES_PAGE,
            "url_instalador": "",
            "nome_instalador": "",
            "tamanho": 0,
            "sha256": "",
            "erro": None,
        }

    remota = str(dados.get("tag_name") or "").strip().lstrip("vV")
    html_url = str(dados.get("html_url") or "").strip()
    if not html_url.startswith("https://github.com/"):
        html_url = URL_APP_RELEASES_PAGE

    url_instalador = ""
    nome_instalador = ""
    tamanho = 0
    sha256_esperado = ""
    assets = dados.get("assets") or []
    if isinstance(assets, list):
        for asset in assets:
            if not isinstance(asset, dict):
                continue
            nome = str(asset.get("name") or "").strip()
            dl_url = str(asset.get("browser_download_url") or "").strip()
            if (
                nome.lower() == "baixador_setup.exe"
                and dl_url.startswith(prefixo_download)
            ):
                url_instalador = dl_url
                nome_instalador = nome
                try:
                    tamanho = int(asset.get("size") or 0)
                except (TypeError, ValueError):
                    tamanho = 0
                digest = str(asset.get("digest") or "").strip().lower()
                if digest.startswith("sha256:") and len(digest) == 71:
                    sha256_esperado = digest.split(":", 1)[1]
                break

    disponivel = bool(remota) and comparar_versao_app(local_limpa, remota)
    return {
        "disponivel": disponivel,
        "local": local_limpa,
        "remota": remota or None,
        "url_pagina": html_url,
        "url_instalador": url_instalador,
        "nome_instalador": nome_instalador,
        "tamanho": tamanho,
        "sha256": sha256_esperado,
        "erro": None,
    }


def notificar_atualizacao_app_em_segundo_plano(app):
    """Worker silencioso que verifica se existe versão mais nova do próprio Baixador."""
    try:
        if getattr(app, "_fechando", False):
            return
        info = verificar_atualizacao_app()
        if getattr(app, "_fechando", False):
            return
        if info.get("disponivel"):
            app.registrar(
                f"Nova versão do Baixador disponível: v{info.get('remota')} (atual: v{info.get('local')})."
            )
            app.mensagens.put(("app_update_disponivel", info))
    except Exception as erro:
        try:
            app.registrar(f"Aviso ao verificar atualização do Baixador: {erro}")
        except Exception:
            pass


def baixar_instalador_app(
    app,
    info,
    timeout=60,
    pasta_destino=None,
    prefixo_download=PREFIXO_DOWNLOAD_APP,
):
    """Baixa Baixador_Setup.exe do GitHub Releases com progresso e validação SHA-256."""
    url_dl = str((info or {}).get("url_instalador") or "").strip()
    url_pagina = str((info or {}).get("url_pagina") or URL_APP_RELEASES_PAGE).strip()
    versao = re.sub(r"[^0-9A-Za-z._-]", "", str((info or {}).get("remota") or "nova"))
    sha_esperado = str((info or {}).get("sha256") or "").strip().lower()
    tamanho_esperado = int((info or {}).get("tamanho") or 0)

    if not url_dl.startswith(prefixo_download):
        app.mensagens.put(
            ("app_update_erro", ("URL de download inválida.", url_pagina))
        )
        return None

    base_dir = (
        Path(pasta_destino)
        if pasta_destino is not None
        else Path(tempfile.gettempdir()) / "Baixador_Update"
    )
    temp_path = None
    destino = base_dir / f"Baixador_Setup_v{versao}.exe"
    try:
        base_dir.mkdir(parents=True, exist_ok=True)
        temp_path = destino.with_suffix(".exe.part")
        req = urllib.request.Request(
            url_dl,
            headers={"User-Agent": f"Baixador/{VERSAO_APP}"},
        )
        hasher = hashlib.sha256()
        baixado = 0
        ultimo_pct = -1
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            total = tamanho_esperado
            if total <= 0:
                try:
                    total = int(resp.headers.get("Content-Length") or 0)
                except (TypeError, ValueError):
                    total = 0
            with open(temp_path, "wb") as arq:
                while True:
                    if getattr(app, "_fechando", False):
                        temp_path.unlink(missing_ok=True)
                        return None
                    bloco = resp.read(65536)
                    if not bloco:
                        break
                    arq.write(bloco)
                    hasher.update(bloco)
                    baixado += len(bloco)
                    if total > 0:
                        pct = min(99, int(baixado * 100 / total))
                        if pct != ultimo_pct and (pct - ultimo_pct >= 2 or pct == 99):
                            ultimo_pct = pct
                            app.mensagens.put(("app_update_progresso", pct))

        sha_obtido = hasher.hexdigest().lower()
        if sha_esperado and sha_obtido != sha_esperado:
            temp_path.unlink(missing_ok=True)
            app.mensagens.put(
                (
                    "app_update_erro",
                    ("Falha na verificação SHA-256 do instalador.", url_pagina),
                )
            )
            return None

        temp_path.replace(destino)
        app.mensagens.put(("app_update_progresso", 100))
        app.mensagens.put(("app_update_pronto", (str(destino), versao)))
        return destino
    except Exception as erro:
        if temp_path is not None:
            try:
                temp_path.unlink(missing_ok=True)
            except OSError:
                pass
        app.mensagens.put(("app_update_erro", (str(erro), url_pagina)))
        return None



