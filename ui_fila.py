"""Gerenciamento da fila de downloads, persistência em disco e histórico."""

import json
import os
import signal
import subprocess
import threading
from datetime import datetime
from pathlib import Path
from tkinter import messagebox

from config import (
    ARQUIVO_FILA,
    ARQUIVO_HISTORICO,
    FORMATO_VIDEO_AUDIO_ORIGINAL,
    opcoes_janela_oculta,
)
from conversao import limpar_arquivos_cancelados
from downloader import executar_download_item
from i18n import t
from utils import (
    analisar_url,
    conteudo_do_item,
    detectar_plataforma,
    extrair_video_id,
    limpar_nome_arquivo,
    normalizar_formato_audio,
    serializar_item_fila,
)


class FilaMixin:
    """Controla execução paralela, pausa/cancelamento, persistência e historico.log."""

    def salvar_fila_disco(self):
        with self._fila_lock:
            pendentes = [
                serializar_item_fila(item)
                for item in self.itens
                if item.get("status") in ("aguardando", "pausado", "baixando", "erro")
            ]
        try:
            if not pendentes:
                ARQUIVO_FILA.unlink(missing_ok=True)
                return
            temp = ARQUIVO_FILA.with_name(f".{ARQUIVO_FILA.name}.{os.getpid()}.tmp")
            try:
                with temp.open("w", encoding="utf-8") as arq:
                    json.dump(pendentes, arq, ensure_ascii=False, indent=2)
                    arq.flush()
                    os.fsync(arq.fileno())
                os.replace(temp, ARQUIVO_FILA)
            finally:
                if temp.exists():
                    try:
                        temp.unlink()
                    except OSError:
                        pass
        except OSError as erro:
            self.registrar(f"Aviso: não foi possível salvar fila pendente: {erro}")

    def restaurar_fila_salva(self):
        if not ARQUIVO_FILA.is_file():
            return
        try:
            dados = json.loads(ARQUIVO_FILA.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return
        if not isinstance(dados, list) or not dados:
            return
        restaurados = []
        for raw in dados:
            if not isinstance(raw, dict):
                continue
            link = str(raw.get("link", "")).strip()
            parsed = analisar_url(link)
            if parsed is None or parsed.scheme not in ("http", "https") or not parsed.netloc:
                continue
            item = serializar_item_fila(raw)
            if item["status"] not in ("aguardando", "pausado", "erro"):
                item["status"] = "aguardando"
            restaurados.append(item)
        if restaurados:
            with self._fila_lock:
                self.itens.extend(restaurados)
            self.atualizar_lista()
            self.registrar(
                f"{len(restaurados)} item(ns) pendente(s) restaurado(s) da sessão anterior."
            )
            self.status.set(f"{len(restaurados)} item(ns) restaurado(s) na fila")

    def construir_nome_previsto(self, item):
        titulo = (self.titulos_por_link.get(item["link"]) or "video").strip() or "video"
        titulo_limpo = limpar_nome_arquivo(titulo)
        conteudo = conteudo_do_item(item)
        if conteudo == "foto":
            ext = "png"
        elif conteudo == "audio":
            ext = normalizar_formato_audio(item.get("audio_formato", "wav"))
        elif item.get("converter_ae"):
            ext = "mov"
        else:
            ext = "mp4"
        if item.get("trecho"):
            inicio, fim = item["trecho"]
            intervalo = limpar_nome_arquivo(f"{inicio}-{fim}")
            return f"{titulo_limpo} [{intervalo}].{ext}"
        return f"{titulo_limpo}.{ext}"

    def _criar_item_padrao(self, link):
        origem_cookie_link = self._cookies_auto_por_link.get(link, "")
        return {
            "link": link,
            "opcao": 3,
            "cookies": bool(self.cookies.get()) or bool(origem_cookie_link),
            "cookie_origem": origem_cookie_link or self._origem_cookies_ativa,
            "capitulos": False,
            "trecho": None,
            "video": FORMATO_VIDEO_AUDIO_ORIGINAL,
            "audio": "",
            "sobrescrever": False,
            "converter_ae": self.converter_para_ae_var.get(),
            "audio_formato": normalizar_formato_audio(
                self.audio_formato_var.get() if hasattr(self, "audio_formato_var") else "wav"
            ),
            "legendas": bool(self.legendas_var.get()) if hasattr(self, "legendas_var") else False,
            "embutir_capa": bool(self.embutir_capa_var.get()) if hasattr(self, "embutir_capa_var") else False,
            "referer": "",
            "status": "aguardando",
        }

    def limpar_fila(self):
        if self.fila_ativa:
            messagebox.showwarning(
                "Download em andamento", "Pare o download antes de limpar a fila."
            )
            return
        self.itens.clear()
        self.links_pendentes.clear()
        self.progresso_item.clear()
        self.atualizar_lista()
        self.salvar_fila_disco()
        self.ocultar_card_info()
        self.status.set(t("status_fila_limpa"))

    def atualizar_lista(self):
        for item in self.lista.get_children():
            self.lista.delete(item)
        opcoes_nomes = {
            1: t("modo_1"),
            2: t("modo_2"),
            3: t("modo_3"),
            4: t("modo_4"),
            5: t("modo_5"),
        }
        icones_status = {
            "aguardando": t("st_aguardando"),
            "baixando": t("st_baixando"),
            "concluído": t("st_concluido"),
            "erro": t("st_erro"),
            "pausado": t("st_pausado"),
            "cancelado": t("st_cancelado"),
        }
        for idx, item in enumerate(self.itens):
            nome_opcao = opcoes_nomes.get(
                item.get("opcao"), f"#{item.get('opcao')}"
            )
            status_texto = icones_status.get(
                item.get("status"), item.get("status", "")
            )
            if item.get("status") == "concluído" and item.get("aviso"):
                status_texto = t("st_concluido_aviso")
            trecho = item.get("trecho")
            texto_trecho = f"{trecho[0]} → {trecho[1]}" if trecho else ""
            pct = self.progresso_item.get(idx)
            if pct is not None:
                prog = f"{pct:.0f}%"
            elif item.get("status") == "baixando":
                prog = "…"
            else:
                prog = ""
            status = item.get("status")
            if status in ("erro", "cancelado"):
                tag = "erro"
            elif status == "baixando":
                tag = "andamento"
            elif status == "pausado":
                tag = "pausado"
            else:
                tag = "ok"
            self.lista.insert(
                "",
                "end",
                iid=str(idx),
                values=(
                    f"#{idx + 1:02d}",
                    status_texto,
                    nome_opcao,
                    texto_trecho,
                    prog,
                    item["link"],
                ),
                tags=(tag,),
            )
        qtd = len(self.itens)
        if hasattr(self, "label_fila"):
            self.label_fila.configure(
                text=t(
                    "lbl_fila_titulo",
                    n=qtd,
                    itens=t("lbl_item_sing") if qtd == 1 else t("lbl_item_plur"),
                )
            )

    def atualizar_progresso_fila(self):
        if not self.itens:
            self.progresso.set(0)
            return
        progresso_total = 0.0
        for idx, item in enumerate(self.itens):
            if item.get("status") == "concluído":
                progresso_total += 100
            else:
                progresso_total += self.progresso_item.get(idx, 0)
        self.progresso.set(progresso_total / len(self.itens))

    def reenfileirar_item(self, _evento=None):
        if self.fila_ativa:
            return
        sel = self.lista.selection()
        if not sel:
            return
        try:
            idx = int(sel[0])
        except (ValueError, TypeError):
            return
        if 0 <= idx < len(self.itens) and self.itens[idx]["status"] in (
            "erro",
            "cancelado",
        ):
            self.itens[idx]["status"] = "aguardando"
            self.registrar(f"Item reenfileirado: {self.itens[idx]['link']}")
            self.atualizar_lista()
            self.salvar_fila_disco()

    def remover_item_fila(self, _evento=None):
        if self.fila_ativa:
            self.status.set("Pare o download antes de editar a fila.")
            return
        sel = self.lista.selection()
        if not sel:
            return
        try:
            idx = int(sel[0])
        except (ValueError, TypeError):
            return
        if 0 <= idx < len(self.itens):
            removido = self.itens.pop(idx)
            self.progresso_item = {
                indice - 1 if indice > idx else indice: progresso
                for indice, progresso in self.progresso_item.items()
                if indice != idx
            }
            self.registrar(f"Removido da fila: {removido['link']}")
            self.atualizar_lista()
            self.salvar_fila_disco()

    def tentar_novamente(self):
        if self.fila_ativa:
            return
        sel = self.lista.selection()
        if not sel:
            messagebox.showinfo(
                "Tentar de novo",
                "Selecione um item com erro ou cancelado na fila.",
            )
            return
        try:
            idx = int(sel[0])
        except (ValueError, TypeError):
            return
        if 0 <= idx < len(self.itens) and self.itens[idx]["status"] in (
            "erro",
            "cancelado",
        ):
            self.itens[idx]["status"] = "aguardando"
            self.registrar(f"Item reenfileirado: {self.itens[idx]['link']}")
            self.atualizar_lista()
            self.salvar_fila_disco()
        else:
            messagebox.showinfo(
                "Tentar de novo",
                "O item selecionado não está com erro/cancelado.",
            )

    def iniciar_fila(self):
        if self.atualizacao_ativa:
            self._interromper_atualizacao = True
            self._iniciar_apos_atualizacao = True
            self.status.set("Preparando download...")
            return
        if self.fila_ativa and self.pausado:
            self.pausado = False
            self._fila_evento.set()
            self.iniciar.configure(state="disabled")
            self.pausar.configure(state="normal", text=t("btn_pausar"))
            self.registrar("Download retomado.")
            return
        if self.fila_ativa:
            return
        pendentes = [
            item for item in self.itens if item["status"] in ("aguardando", "pausado")
        ]
        if not pendentes:
            messagebox.showinfo("Fila vazia", "Adicione pelo menos uma URL à fila.")
            return
        self.verificar_ffmpeg_preventivo(pendentes, parent=self.janela)
        self._origem_cookies_ativa = self.origem_cookies.get()
        self.pausado = False
        self.cancelado = False
        self.fila_ativa = True
        self._fila_evento.set()
        self.iniciar.configure(state="disabled")
        self.pausar.configure(state="normal", text=t("btn_pausar"))
        self.cancelar.configure(state="normal")
        threading.Thread(target=self.processar_fila, daemon=True).start()

    def processar_fila(self):
        pendentes = [
            i
            for i, it in enumerate(self.itens)
            if it["status"] in ("aguardando", "pausado")
        ]
        if not pendentes or self.cancelado:
            self.mensagens.put(("fim", False))
            return
        qtd_workers = min(self.concorrencia, len(pendentes))
        self.registrar(
            f"Iniciando fila com até {qtd_workers} download(s) simultâneo(s)."
        )
        workers = [
            threading.Thread(target=self._worker_fila, daemon=True)
            for _ in range(qtd_workers)
        ]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join()
        self.mensagens.put(("fim", self.pausado and not self.cancelado))

    def _worker_fila(self):
        while True:
            self._fila_evento.wait()
            if self.cancelado:
                return
            if self.pausado:
                continue
            with self._fila_lock:
                idx = None
                for i, it in enumerate(self.itens):
                    if it["status"] in ("aguardando", "pausado"):
                        idx = i
                        it["status"] = "baixando"
                        break
            if idx is None:
                return
            try:
                executar_download_item(self, idx)
            except Exception as erro:
                if 0 <= idx < len(self.itens):
                    item = self.itens[idx]
                    item["status"] = "erro"
                    mensagem = f"ERRO inesperado no worker: {erro!r}"
                    self.registrar(mensagem)
                    self.mensagens.put(("erro", mensagem))
                    self.gravar_historico(item, -1)
                    self.mensagens.put(("lista", None))
            if self.cancelado:
                return

    def gravar_historico(self, item, codigo):
        if codigo == 0:
            resultado = "OK"
        elif item.get("status") == "cancelado":
            resultado = "CANCELADO"
        else:
            resultado = "ERRO"
        registro = (
            f"{datetime.now():%Y-%m-%d %H:%M:%S} | "
            f"{detectar_plataforma(item['link'])} | opção {item['opcao']} | "
            f"{resultado} | {item['link']}"
        )
        if item.get("arquivo"):
            registro += f"\n  Arquivo: {item['arquivo']}"
        registro += "\n"
        try:
            with self._historico_lock:
                with ARQUIVO_HISTORICO.open("a", encoding="utf-8") as arquivo:
                    arquivo.write(registro)
        except OSError as erro:
            self.registrar(f"Aviso: não foi possível salvar o histórico: {erro}")

    def pausar_fila(self):
        if not self.fila_ativa:
            return
        self.pausado = True
        self._pausa_contador += 1
        self._fila_evento.clear()
        self.encerrar_processo()
        self.pausar.configure(state="disabled")
        self.iniciar.configure(state="normal", text=t("btn_retomar"))
        self.registrar("Pausa solicitada; os parciais serão retomados ao continuar.")

    def cancelar_fila(self):
        if not self.fila_ativa:
            return
        self.cancelado = True
        for item in self.itens:
            if item["status"] == "pausado":
                item["status"] = "cancelado"
                parciais = item.pop("_parciais", None)
                if parciais:
                    ult_cam, ini_dl, extras = parciais
                    limpar_arquivos_cancelados(
                        self.pasta_saida,
                        ult_cam,
                        ini_dl,
                        extrair_video_id(item["link"]),
                        caminhos_extras=extras,
                        registrar=self.registrar,
                    )
        self._fila_evento.set()
        self.encerrar_processo()
        self.cancelar.configure(state="disabled")
        self.mensagens.put(("lista", None))
        self.registrar("Cancelamento solicitado.")

    def obter_processo(self):
        with self.lock_processo:
            return list(self.processos)

    def adicionar_processo(self, processo):
        with self.lock_processo:
            if processo not in self.processos:
                self.processos.append(processo)

    def remover_processo(self, processo):
        with self.lock_processo:
            if processo in self.processos:
                self.processos.remove(processo)

    def encerrar_processo(self):
        processos = self.obter_processo()
        if not processos:
            return
        for processo in processos:
            try:
                if os.name == "nt":
                    subprocess.run(
                        ["taskkill", "/PID", str(processo.pid), "/T", "/F"],
                        stdin=subprocess.DEVNULL,
                        capture_output=True,
                        timeout=10,
                        creationflags=subprocess.CREATE_NO_WINDOW,
                    )
                else:
                    pgid = os.getpgid(processo.pid)
                    os.killpg(pgid, signal.SIGTERM)
            except (ProcessLookupError, PermissionError, OSError):
                try:
                    processo.terminate()
                except OSError:
                    pass

