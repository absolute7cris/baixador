"""Login embutido persistente (Edge WebView2 via pywebview) e exportação para cookies.txt."""

import os
import shutil
import sys
import threading
import time
from http.cookies import SimpleCookie
from pathlib import Path
from urllib.parse import urlparse

from config import ARQUIVO_COOKIE, PASTA_SESSAO_LOGIN, resolver_arquivo_cookie

try:
    import webview
    TEM_WEBVIEW = True
except ImportError:
    webview = None
    TEM_WEBVIEW = False

SITES_LOGIN = {
    "youtube": ("YouTube", "https://www.youtube.com/"),
    "vimeo": ("Vimeo", "https://vimeo.com/log_in"),
    "tiktok": ("TikTok", "https://www.tiktok.com/login"),
    "instagram": ("Instagram", "https://www.instagram.com/accounts/login/"),
    "twitter": ("X / Twitter", "https://x.com/i/flow/login"),
}

COOKIES_AUTH_YOUTUBE = {
    "SID",
    "HSID",
    "SSID",
    "APISID",
    "SAPISID",
    "__Secure-1PSID",
    "__Secure-3PSID",
    "LOGIN_INFO",
}

COOKIES_AUTH_VIMEO = {
    "vimeo",
    "is_logged_in",
    "has_logged_in",
    "vimeo_session",
}

COOKIES_AUTH_TIKTOK = {
    "sessionid",
    "sessionid_ss",
}

COOKIES_AUTH_INSTAGRAM = {
    "sessionid",
    "ds_user_id",
}

COOKIES_AUTH_TWITTER = {
    "auth_token",
}

_VALORES_COOKIE_VAZIOS = {
    "",
    "0",
    "false",
    "null",
    "none",
    "deleted",
    "expired",
    "-",
    "guest",
}

DOMINIOS_LOGIN_PADRAO = (
    "youtube.com",
    "google.com",
    "vimeo.com",
    "tiktok.com",
    "instagram.com",
    "x.com",
    "twitter.com",
)


def tem_sessao_salva(pasta_sessao=None):
    """Retorna True se existe uma pasta de sessão WebView2 persistida com dados."""
    pasta = Path(pasta_sessao) if pasta_sessao is not None else PASTA_SESSAO_LOGIN
    try:
        return pasta.is_dir() and any(pasta.iterdir())
    except OSError:
        return False


def limpar_sessao_login(pasta_sessao=None):
    """Remove os dados locais da sessão de login embutida."""
    pasta = Path(pasta_sessao) if pasta_sessao is not None else PASTA_SESSAO_LOGIN
    try:
        if pasta.exists():
            shutil.rmtree(pasta)
        return True
    except OSError:
        return False


def _normalizar_linha_netscape(linha):
    bruta = linha.strip()
    if not bruta:
        return ""
    if bruta.startswith("#HttpOnly_"):
        return bruta[len("#HttpOnly_"):]
    if bruta.startswith("#"):
        return ""
    return bruta


def _cookie_nao_expirado(valor_exp, agora=None):
    if agora is None:
        agora = int(time.time())
    try:
        exp = int(float(valor_exp))
    except (TypeError, ValueError):
        return False
    return exp == 0 or exp > agora


def _dominio_corresponde(dominio, sufixos):
    dom = dominio.strip().lower().lstrip(".")
    return any(dom == suf or dom.endswith("." + suf) for suf in sufixos)


def _valor_cookie_real(valor):
    limpo = str(valor or "").strip().strip('"').strip("'").strip()
    return bool(limpo) and limpo.lower() not in _VALORES_COOKIE_VAZIOS


def detectar_status_login_todos(caminho_cookie=None):
    """Verifica no cookies.txt quais sites suportados possuem cookies ativos (sem expor valores)."""
    resultado = {
        "youtube": False,
        "vimeo": False,
        "tiktok": False,
        "instagram": False,
        "twitter": False,
    }
    try:
        alvo = Path(caminho_cookie) if caminho_cookie is not None else resolver_arquivo_cookie()
    except OSError:
        return resultado
    if alvo is None or not alvo.is_file():
        return resultado
    agora = int(time.time())
    try:
        with alvo.open("r", encoding="utf-8", errors="ignore") as arq:
            for linha in arq:
                util = _normalizar_linha_netscape(linha)
                if not util:
                    continue
                partes = util.split("\t")
                if len(partes) < 7:
                    continue
                dominio = partes[0].strip().lower()
                exp_str = partes[4].strip()
                nome = partes[5].strip()
                valor = partes[6].strip()
                if not nome or not _valor_cookie_real(valor):
                    continue
                if not _cookie_nao_expirado(exp_str, agora):
                    continue
                if (
                    _dominio_corresponde(dominio, ("youtube.com", "google.com"))
                    and nome in COOKIES_AUTH_YOUTUBE
                ):
                    resultado["youtube"] = True
                elif _dominio_corresponde(dominio, ("vimeo.com",)) and nome in COOKIES_AUTH_VIMEO:
                    resultado["vimeo"] = True
                elif (
                    _dominio_corresponde(dominio, ("tiktok.com",))
                    and nome in COOKIES_AUTH_TIKTOK
                    and len(valor.strip().strip('"')) >= 6
                ):
                    resultado["tiktok"] = True
                elif (
                    _dominio_corresponde(dominio, ("instagram.com",))
                    and nome in COOKIES_AUTH_INSTAGRAM
                ):
                    limpo = valor.strip().strip('"')
                    if nome == "ds_user_id":
                        if limpo.isdigit() and int(limpo) > 0:
                            resultado["instagram"] = True
                    elif len(limpo) >= 8:
                        resultado["instagram"] = True
                elif (
                    _dominio_corresponde(dominio, ("x.com", "twitter.com"))
                    and nome in COOKIES_AUTH_TWITTER
                    and len(valor.strip().strip('"')) >= 6
                ):
                    resultado["twitter"] = True
                if all(resultado.values()):
                    break
    except OSError:
        return resultado
    return resultado


def detectar_status_login(caminho_cookie=None):
    """Verifica no cookies.txt se há cookies de sessão ativos de YouTube/Vimeo (sem expor valores)."""
    completo = detectar_status_login_todos(caminho_cookie)
    return {"youtube": completo["youtube"], "vimeo": completo["vimeo"]}


def remover_cookies_sites(caminho_arquivo=None, dominios=DOMINIOS_LOGIN_PADRAO):
    """Remove apenas cookies dos domínios informados, preservando os demais sites."""
    try:
        destino = Path(caminho_arquivo) if caminho_arquivo is not None else resolver_arquivo_cookie()
    except OSError:
        return False
    if destino is None or not destino.is_file():
        return True
    alvos = tuple(d.lower().lstrip(".") for d in dominios if d)
    mantidas = []
    try:
        for linha in destino.read_text(encoding="utf-8", errors="ignore").splitlines():
            util = _normalizar_linha_netscape(linha)
            if not util:
                continue
            partes = util.split("\t")
            if len(partes) < 7:
                continue
            dom = partes[0].strip().lower()
            if any(dom == alvo or dom.endswith("." + alvo) for alvo in alvos):
                continue
            mantidas.append("\t".join(partes[:7]))
        conteudo = "# Netscape HTTP Cookie File\n# Gerado pelo login embutido do Baixador\n\n"
        conteudo += "\n".join(mantidas) + ("\n" if mantidas else "")
        temp = destino.with_name(f".{destino.name}.{os.getpid()}.tmp")
        try:
            with temp.open("w", encoding="utf-8") as arq:
                arq.write(conteudo)
                arq.flush()
                os.fsync(arq.fileno())
            os.replace(temp, destino)
        finally:
            if temp.exists():
                try:
                    temp.unlink()
                except OSError:
                    pass
        return True
    except OSError:
        return False


def _normalizar_expiracao(valor):
    if valor is None or valor == "":
        return int(time.time()) + 180 * 86400
    try:
        num = int(float(valor))
        return max(0, num)
    except (TypeError, ValueError):
        try:
            from email.utils import parsedate_to_datetime
            dt = parsedate_to_datetime(str(valor))
            return max(0, int(dt.timestamp()))
        except Exception:
            return int(time.time()) + 180 * 86400


def formatar_cookies_netscape(cookies, url_referencia=""):
    """Converte cookies retornados pelo pywebview em linhas no formato Netscape cookies.txt."""
    host_padrao = ""
    if url_referencia:
        try:
            host_padrao = (urlparse(url_referencia).hostname or "").lower()
        except ValueError:
            host_padrao = ""
    linhas = []
    vistos = set()

    def adicionar_entrada(domain, path, secure, expires, name, value):
        nome = str(name or "").strip()
        if not nome:
            return
        dom = str(domain or host_padrao).strip().lower()
        if not dom:
            return
        incluir_sub = "TRUE" if dom.startswith(".") else "FALSE"
        caminho = str(path or "/").strip() or "/"
        seg = "TRUE" if secure else "FALSE"
        exp = _normalizar_expiracao(expires)
        val = str(value if value is not None else "").replace("\r", "").replace("\n", "").replace("\t", "")
        chave = (dom, caminho, nome)
        if chave in vistos:
            return
        vistos.add(chave)
        linhas.append(f"{dom}\t{incluir_sub}\t{caminho}\t{seg}\t{exp}\t{nome}\t{val}")

    for item in cookies or []:
        if isinstance(item, SimpleCookie):
            for nome, morsel in item.items():
                adicionar_entrada(
                    morsel.get("domain") or host_padrao,
                    morsel.get("path") or "/",
                    bool(morsel.get("secure")),
                    morsel.get("expires"),
                    nome,
                    morsel.value,
                )
        elif isinstance(item, dict):
            adicionar_entrada(
                item.get("domain") or host_padrao,
                item.get("path") or "/",
                bool(item.get("secure", False)),
                item.get("expires") or item.get("expirationDate"),
                item.get("name"),
                item.get("value"),
            )
    return linhas


def mesclar_cookies_netscape(caminho_arquivo, novas_linhas):
    """Mescla novas linhas Netscape em cookies.txt de forma atômica, preservando outros sites."""
    destino = Path(caminho_arquivo)
    registros = {}
    if destino.is_file():
        try:
            for linha in destino.read_text(encoding="utf-8", errors="ignore").splitlines():
                bruta = _normalizar_linha_netscape(linha)
                if not bruta:
                    continue
                partes = bruta.split("\t")
                if len(partes) >= 7:
                    chave = (partes[0].lower(), partes[2], partes[5])
                    registros[chave] = "\t".join(partes[:7])
        except OSError:
            pass
    for linha in novas_linhas or []:
        util = _normalizar_linha_netscape(linha)
        if not util:
            continue
        partes = util.split("\t")
        if len(partes) >= 7:
            chave = (partes[0].lower(), partes[2], partes[5])
            registros[chave] = "\t".join(partes[:7])
    destino.parent.mkdir(parents=True, exist_ok=True)
    conteudo = "# Netscape HTTP Cookie File\n# Gerado pelo login embutido do Baixador\n\n"
    conteudo += "\n".join(registros.values()) + ("\n" if registros else "")
    temp = destino.with_name(f".{destino.name}.{os.getpid()}.tmp")
    try:
        with temp.open("w", encoding="utf-8") as arq:
            arq.write(conteudo)
            arq.flush()
            os.fsync(arq.fileno())
        os.replace(temp, destino)
    finally:
        if temp.exists():
            try:
                temp.unlink()
            except OSError:
                pass
    return len(registros)


def executar_janela_login(url_inicial="https://www.youtube.com/", finalizar_processo=False):
    """Abre a janela embutida persistente (WebView2) e salva cookies sem travar ao fechar."""
    if not TEM_WEBVIEW:
        print(
            "ERRO: pywebview nao instalado. Execute: pip install pywebview",
            file=sys.stderr,
        )
        return 2
    PASTA_SESSAO_LOGIN.mkdir(parents=True, exist_ok=True)
    fechando = threading.Event()
    captura_lock = threading.Lock()
    cookies_lock = threading.Lock()
    cookies_coletados = {}
    ultimo_url = [url_inicial]
    ultima_assinatura = [None]
    houve_cookies = [False]

    janela = webview.create_window(
        "Baixador — Login (feche a janela ao concluir)",
        url_inicial,
        width=980,
        height=720,
        resizable=True,
    )

    def salvar_pendentes():
        with cookies_lock:
            if not cookies_coletados:
                return False
            linhas = list(cookies_coletados.values())
            assinatura = tuple(sorted(cookies_coletados.items()))
            if assinatura == ultima_assinatura[0]:
                return False
            ultima_assinatura[0] = assinatura
            houve_cookies[0] = True
        try:
            mesclar_cookies_netscape(ARQUIVO_COOKIE, linhas)
            return True
        except OSError:
            return False

    def capturar_cookies():
        if fechando.is_set():
            return
        if not captura_lock.acquire(blocking=False):
            return
        try:
            if fechando.is_set():
                return
            url_atual = janela.get_current_url() or ultimo_url[0]
            ultimo_url[0] = url_atual
            brutos = janela.get_cookies() or []
            linhas = formatar_cookies_netscape(brutos, url_atual)
            if linhas:
                with cookies_lock:
                    for linha in linhas:
                        partes = linha.split("\t")
                        if len(partes) >= 7:
                            chave = (partes[0].lower(), partes[2], partes[5])
                            cookies_coletados[chave] = "\t".join(partes[:7])
                salvar_pendentes()
        except Exception:
            pass
        finally:
            captura_lock.release()

    def ao_carregar():
        if fechando.is_set():
            return
        threading.Thread(target=capturar_cookies, daemon=True).start()

    def loop_captura():
        while not fechando.wait(1.5):
            capturar_cookies()

    def ao_fechar():
        # Nunca chame métodos do WebView2 dentro do evento closing (evita deadlock no Windows).
        fechando.set()
        return True

    janela.events.loaded += ao_carregar
    janela.events.closing += ao_fechar
    if hasattr(janela.events, "closed"):
        janela.events.closed += lambda: fechando.set()

    threading.Thread(target=loop_captura, daemon=True).start()
    try:
        webview.start(private_mode=False, storage_path=str(PASTA_SESSAO_LOGIN))
    finally:
        fechando.set()
        salvar_pendentes()

    codigo = 0 if (houve_cookies[0] or bool(cookies_coletados)) else 1
    if finalizar_processo:
        try:
            sys.stdout.flush()
            sys.stderr.flush()
        except Exception:
            pass
        os._exit(codigo)
    return codigo


if __name__ == "__main__":
    alvo = sys.argv[1] if len(sys.argv) > 1 else SITES_LOGIN["youtube"][1]
    sys.exit(executar_janela_login(alvo, finalizar_processo=True))
