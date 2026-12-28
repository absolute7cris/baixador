import os
import re
import subprocess
import urllib.request
from pathlib import Path
from urllib.parse import unquote

try:
    from PIL import Image
    PIL_DISPONIVEL = True
except ImportError:
    Image = None
    PIL_DISPONIVEL = False

from config import localizar_ferramenta, opcoes_janela_oculta
from utils import (
    analisar_url,
    conteudo_do_item,
    limpar_nome_arquivo,
    sondar_midia,
)


MAX_BYTES_FOTO = 50 * 1024 * 1024


def remover_temporario_conversao(temporario, registrar):
    try:
        Path(temporario).unlink(missing_ok=True)
    except OSError as erro:
        registrar(f"Aviso: não foi possível remover temporário de conversão: {erro}")


def converter_para_ae(app, idx, caminho, pausa_contador=None):
    """Converte mídia incompatível para MOV ProRes 422 LT + PCM 24-bit (AE) e preserva o original em falhas."""
    caminho = Path(caminho)
    if conteudo_do_item(app.itens[idx]) not in ("video", "ambos"):
        return caminho
    ffmpeg = localizar_ferramenta("ffmpeg")
    info = sondar_midia(caminho)
    if not ffmpeg or not info:
        aviso = (
            "ffmpeg/ffprobe ausente ou mídia não identificável; "
            "conversão ignorada."
        )
        app.itens[idx]["aviso"] = aviso
        app.registrar(f"Aviso: {aviso}")
        return caminho

    video = info.get("video")
    audio = info.get("audio")
    video_ok = video is None or (
        video == "prores" and info.get("pix_fmt") == "yuv422p10le"
    )
    audio_ok = audio in (None, "pcm_s24le", "pcm_s16le")
    if video_ok and audio_ok and caminho.suffix.lower() == ".mov":
        return caminho

    final = caminho.with_suffix(".mov")
    reservou_final = False
    if final != caminho and not app.itens[idx].get("sobrescrever", False):
        lock = getattr(app, "_fila_lock", None)
        reservados = getattr(app, "_ae_destinos_reservados", None)
        if lock is not None and reservados is not None:
            with lock:
                final_original = final
                sufixo = 2
                while final in reservados or final.exists():
                    final = final_original.with_name(
                        f"{final_original.stem} ({sufixo}){final_original.suffix}"
                    )
                    sufixo += 1
                reservados.add(final)
                reservou_final = True
        else:
            final_original = final
            sufixo = 2
            while final.exists():
                final = final_original.with_name(
                    f"{final_original.stem} ({sufixo}){final_original.suffix}"
                )
                sufixo += 1
    temporario = caminho.with_name(f"{caminho.stem}.{idx}.ae-temp.mov")
    comando = [
        ffmpeg,
        "-nostdin",
        "-y",
        "-i",
        str(caminho),
        "-progress",
        "pipe:1",
        "-nostats",
    ]
    if video:
        comando.extend(("-map", "0:v:0"))
        if audio:
            comando.extend(("-map", "0:a?"))
        if video_ok:
            comando.extend(("-c:v", "copy"))
        else:
            comando.extend(
                (
                    "-c:v",
                    "prores_ks",
                    "-profile:v",
                    "1",
                    "-vendor",
                    "apl0",
                    "-pix_fmt",
                    "yuv422p10le",
                    "-threads",
                    "0",
                    "-fps_mode",
                    "cfr",
                )
            )
    elif audio:
        comando.extend(("-map", "0:a?"))
    if audio:
        if audio_ok:
            comando.extend(("-c:a", "copy"))
        else:
            comando.extend(("-c:a", "pcm_s24le"))
    comando.append(str(temporario))

    try:
        app.registrar(
            f"Convertendo ({video or '-'}/{audio or '-'} → ProRes 422 LT/PCM 24-bit .mov): {caminho.name}"
        )
        app.mensagens.put(("status", "Convertendo para ProRes 422 LT (.mov)..."))
        ultimas_linhas = []
        codigo = -1
        for usar_fps_mode in (True, False):
            comando_tentativa = list(comando)
            if not usar_fps_mode:
                if "-fps_mode" not in comando_tentativa:
                    break
                indice_fps = comando_tentativa.index("-fps_mode")
                comando_tentativa[indice_fps : indice_fps + 2] = ["-vsync", "cfr"]
            processo = None
            ultimas_linhas = []
            try:
                processo = subprocess.Popen(
                    comando_tentativa,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    bufsize=1,
                    **({"start_new_session": True} if os.name != "nt" else {}),
                    **opcoes_janela_oculta(),
                )
                app.adicionar_processo(processo)
                if app.cancelado or app.pausado:
                    app.encerrar_processo()
                encerramento_solicitado = app.cancelado or app.pausado
                try:
                    if processo.stdout is not None:
                        for linha in processo.stdout:
                            linha = linha.rstrip()
                            if linha:
                                ultimas_linhas.append(linha)
                                del ultimas_linhas[:-8]
                            if (app.cancelado or app.pausado) and not encerramento_solicitado:
                                encerramento_solicitado = True
                                app.encerrar_processo()
                            if linha.startswith(("out_time_us=", "out_time_ms=")):
                                try:
                                    segundos = int(linha.partition("=")[2]) / 1_000_000
                                except ValueError:
                                    continue
                                duracao = info.get("duracao", 0)
                                if duracao:
                                    pct = min(99.0, 50 + segundos * 50 / duracao)
                                    app.mensagens.put(("progresso_item", (idx, pct)))
                finally:
                    if processo.stdout is not None:
                        try:
                            processo.stdout.close()
                        except OSError:
                            pass
                    app.remover_processo(processo)
                codigo = processo.wait()
            except OSError as erro:
                ultimas_linhas.append(str(erro))
                codigo = -1
            if codigo == 0:
                break
            saida = "\n".join(ultimas_linhas).lower()
            fps_mode_indisponivel = (
                usar_fps_mode
                and "fps_mode" in saida
                and any(
                    termo in saida
                    for termo in (
                        "unrecognized option",
                        "option not found",
                        "unknown option",
                        "not found",
                    )
                )
            )
            if not fps_mode_indisponivel:
                break
            app.registrar(
                "ffmpeg sem suporte a -fps_mode; tentando compatibilidade com -vsync cfr."
            )

        if app.cancelado:
            remover_temporario_conversao(temporario, app.registrar)
            return None
        if app.pausado or (
            pausa_contador is not None and app._pausa_contador != pausa_contador
        ):
            remover_temporario_conversao(temporario, app.registrar)
            return None
        if codigo != 0 or not temporario.is_file():
            remover_temporario_conversao(temporario, app.registrar)
            detalhe = "\n".join(ultimas_linhas)
            aviso = "Falha na conversão para After Effects; o arquivo original foi mantido."
            if detalhe:
                aviso += f" Detalhes: {detalhe}"
            app.itens[idx]["aviso"] = aviso
            app.registrar(aviso)
            return caminho
        try:
            os.replace(temporario, final)
        except OSError as erro:
            remover_temporario_conversao(temporario, app.registrar)
            aviso = f"ERRO ao finalizar conversão: {erro}. O arquivo original foi mantido."
            app.itens[idx]["aviso"] = aviso
            app.registrar(aviso)
            return caminho
        if caminho != final:
            try:
                caminho.unlink(missing_ok=True)
            except OSError as erro:
                aviso = f"Aviso: MOV ProRes convertido, mas o original não pôde ser removido: {erro}"
                app.itens[idx]["aviso"] = aviso
                app.registrar(aviso)
        return final
    finally:
        if reservou_final:
            with app._fila_lock:
                app._ae_destinos_reservados.discard(final)


def baixar_foto_item(app, idx, pausa_contador=None):
    item = app.itens[idx]
    if not PIL_DISPONIVEL:
        item["status"] = "erro"
        mensagem = "ERRO ao baixar foto: Pillow não está instalado para converter para PNG."
        app.registrar(mensagem)
        app.gravar_historico(item, -1)
        app.mensagens.put(("erro", mensagem))
        app.mensagens.put(("lista", None))
        return False
    url = analisar_url(item["link"])
    if url is None or url.scheme not in ("http", "https") or not url.netloc:
        item["status"] = "erro"
        mensagem = "ERRO ao baixar foto: a URL precisa usar http:// ou https://."
        app.registrar(mensagem)
        app.gravar_historico(item, -1)
        app.mensagens.put(("erro", mensagem))
        app.mensagens.put(("lista", None))
        return False
    app.mensagens.put(("progresso_item_reset", idx))
    app.mensagens.put(("progresso_item", (idx, 0)))
    app.mensagens.put(("lista", None))
    app.registrar(f"Iniciando foto: {item['link']}")

    nome_url = unquote(Path(url.path).name)
    nome_base = limpar_nome_arquivo(Path(nome_url).stem) if nome_url else ""
    nome_base = nome_base or f"imagem-{idx + 1:02d}"
    destino = app.pasta_saida / f"{nome_base}.png"
    temporario = app.pasta_saida / f".{nome_base}.{idx}.download"
    sobrescrever = item.get("sobrescrever", False)
    with app._fila_lock:
        destino_original = destino
        sufixo = 2
        while destino in app._foto_destinos_reservados or (
            destino.exists() and not sobrescrever
        ):
            destino = destino_original.with_name(
                f"{destino_original.stem} ({sufixo}){destino_original.suffix}"
            )
            sufixo += 1
        app._foto_destinos_reservados.add(destino)

    try:
        app.pasta_saida.mkdir(parents=True, exist_ok=True)
        requisicao = urllib.request.Request(
            item["link"], headers={"User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(requisicao, timeout=30) as resposta, temporario.open(
            "wb"
        ) as arquivo:
            url_final = analisar_url(resposta.geturl())
            if url_final is None or url_final.scheme not in ("http", "https"):
                raise ValueError("Redirecionamento para esquema inválido.")
            try:
                total = int(resposta.headers.get("Content-Length") or 0)
            except (TypeError, ValueError):
                total = 0
            if total > MAX_BYTES_FOTO:
                raise ValueError("A imagem excede o limite máximo permitido (50 MB).")
            recebido = 0
            while True:
                if app.cancelado:
                    raise InterruptedError
                if app.pausado or (
                    pausa_contador is not None
                    and app._pausa_contador != pausa_contador
                ):
                    raise InterruptedError
                bloco = resposta.read(1024 * 256)
                if not bloco:
                    break
                recebido += len(bloco)
                if recebido > MAX_BYTES_FOTO:
                    raise ValueError("A imagem excede o limite máximo permitido (50 MB).")
                arquivo.write(bloco)
                if total:
                    app.mensagens.put(("progresso_item", (idx, recebido * 100 / total)))

        if (
            app.pausado
            or (pausa_contador is not None and app._pausa_contador != pausa_contador)
        ) and not app.cancelado:
            raise InterruptedError
        if app.cancelado:
            raise InterruptedError
        with Image.open(temporario) as imagem:
            imagem.load()
            modo = (
                "RGBA"
                if "A" in imagem.getbands() or "transparency" in imagem.info
                else "RGB"
            )
            imagem.convert(modo).save(destino, format="PNG", optimize=True)
        temporario.unlink(missing_ok=True)
        item["arquivo"] = str(destino)
        item["status"] = "concluído"
        app.ultimo_baixado = destino
        app.mensagens.put(("progresso_item", (idx, 100)))
        app.registrar(f"Foto salva em PNG: {destino}")
        app.gravar_historico(item, 0)
        app.mensagens.put(("lista", None))
        return not app.pausado and not app.cancelado
    except InterruptedError:
        temporario.unlink(missing_ok=True)
        if (
            app.pausado
            or (pausa_contador is not None and app._pausa_contador != pausa_contador)
        ) and not app.cancelado:
            item["status"] = "pausado"
            app.registrar("Download da foto pausado; será reiniciado ao retomar.")
            app.mensagens.put(("pausado", None))
        else:
            item["status"] = "cancelado"
            app.registrar("Download da foto cancelado; arquivo temporário removido.")
            app.gravar_historico(item, -1)
        app.mensagens.put(("lista", None))
        return False
    except (OSError, ValueError) as erro:
        temporario.unlink(missing_ok=True)
        if app.pausado and not app.cancelado:
            item["status"] = "pausado"
            app.registrar("Download da foto pausado; será reiniciado ao retomar.")
            app.mensagens.put(("pausado", None))
            app.mensagens.put(("lista", None))
            return False
        item["status"] = "erro"
        mensagem = f"ERRO ao baixar/converter foto: {erro}"
        app.registrar(mensagem)
        app.mensagens.put(("erro", mensagem))
        app.gravar_historico(item, -1)
        app.mensagens.put(("lista", None))
        return False
    finally:
        with app._fila_lock:
            app._foto_destinos_reservados.discard(destino)


def limpar_arquivos_cancelados(
    pasta_saida,
    caminho,
    inicio_download,
    video_id=None,
    caminhos_extras=None,
    registrar=None,
):
    """Remove o resultado incompleto deste download e arquivos temporários."""
    candidatos = set()
    todos_caminhos = list(caminhos_extras or [])
    if caminho is not None:
        todos_caminhos.append(caminho)
    prefixos = set()
    for item_cam in todos_caminhos:
        if item_cam is None:
            continue
        p = Path(item_cam)
        candidatos.update(
            (
                p,
                Path(f"{p}.part"),
                Path(f"{p}.ytdl"),
                Path(f"{p}.aria2"),
            )
        )
        if p.name.endswith(".part"):
            candidatos.add(Path(str(p)[:-5]))
        stem_base = re.sub(r"\.f\d+$", "", p.stem)
        if len(stem_base) >= 4:
            prefixos.add(stem_base)
    try:
        for padrao in ("*.part", "*.ytdl", "*.aria2"):
            candidatos.update(
                arquivo
                for arquivo in Path(pasta_saida).rglob(padrao)
                if (
                    any(pref in arquivo.name for pref in prefixos)
                    if prefixos
                    else (video_id and video_id in arquivo.name)
                )
            )
    except OSError as erro:
        if registrar:
            registrar(f"Aviso ao buscar arquivos parciais: {erro}")
    removidos = 0
    for candidato in candidatos:
        try:
            if not candidato.is_file():
                continue
            if candidato.stat().st_mtime < inicio_download:
                continue
            candidato.unlink()
            removidos += 1
        except OSError as erro:
            if registrar:
                registrar(f"Aviso ao remover arquivo parcial {candidato.name}: {erro}")
    if removidos and registrar:
        registrar(f"Cancelamento: {removidos} arquivo(s) parcial(is) removido(s).")
