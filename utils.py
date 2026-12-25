import json
import os
import re
import struct
import subprocess
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from config import FORMATOS_AUDIO, localizar_ferramenta, opcoes_janela_oculta

CORES_ACEITAS_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def analisar_url(link):
    if not isinstance(link, str) or not link.strip():
        return None
    try:
        return urlparse(link.strip())
    except ValueError:
        return None


def normalizar_referer(valor):
    """Valida e normaliza uma URL HTTP/HTTPS usada como cabeçalho --referer."""
    if not isinstance(valor, str):
        return ""
    limpo = valor.strip()
    if not limpo or any(ch.isspace() or ord(ch) < 32 for ch in limpo):
        return ""
    parsed = analisar_url(limpo)
    if parsed is None or parsed.scheme not in ("http", "https") or not parsed.netloc:
        return ""
    return limpo


def parse_lista_urls(texto):
    """Extrai URLs HTTP/HTTPS válidas de um texto ou arquivo .txt (ignora vazios e # comentários)."""
    urls = []
    vistos = set()
    for linha in (texto or "").splitlines():
        limpa = linha.strip()
        if not limpa or limpa.startswith("#"):
            continue
        parsed = analisar_url(limpa)
        if parsed is None or parsed.scheme not in ("http", "https") or not parsed.netloc:
            continue
        chave = limpa.rstrip("/").lower()
        if chave in vistos:
            continue
        vistos.add(chave)
        urls.append(limpa)
    return urls


def detectar_plataforma(link):
    plataformas = {
        "youtube.com": "YouTube",
        "youtu.be": "YouTube",
        "vimeo.com": "Vimeo",
        "instagram.com": "Instagram",
        "tiktok.com": "TikTok",
        "twitter.com": "Twitter",
        "x.com": "X/Twitter",
        "facebook.com": "Facebook",
        "twitch.tv": "Twitch",
        "soundcloud.com": "SoundCloud",
    }
    endereco = analisar_url(link)
    host = (endereco.hostname or "").lower() if endereco else ""
    for dominio, nome in plataformas.items():
        if host == dominio or host.endswith(f".{dominio}"):
            return nome
    return "Outro site"


def sondar_midia(caminho):
    """Retorna codecs e propriedades principais de um arquivo de mídia."""
    ffprobe = localizar_ferramenta("ffprobe")
    if not ffprobe:
        return {}
    try:
        resultado = subprocess.run(
            [
                ffprobe,
                "-v",
                "error",
                "-show_entries",
                "stream=codec_type,codec_name,pix_fmt:format=duration",
                "-of",
                "json",
                str(caminho),
            ],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            **opcoes_janela_oculta(),
        )
    except (OSError, subprocess.TimeoutExpired):
        return {}
    if resultado.returncode != 0:
        return {}
    try:
        dados = json.loads(resultado.stdout or "{}")
    except json.JSONDecodeError:
        return {}
    info = {}
    for stream in dados.get("streams", []):
        tipo = stream.get("codec_type")
        if tipo in ("video", "audio") and tipo not in info:
            info[tipo] = stream.get("codec_name")
            if tipo == "video":
                info["pix_fmt"] = stream.get("pix_fmt")
    try:
        info["duracao"] = float(dados.get("format", {}).get("duration") or 0)
    except (TypeError, ValueError):
        info["duracao"] = 0
    return info


def conteudo_do_item(item):
    """Retorna 'video', 'audio', 'foto' ou 'ambos' conforme modo e corte do item."""
    if item.get("foto") or item.get("opcao") == 5:
        return "foto"
    opcao = item.get("opcao")
    if opcao == 1:
        return "video"
    if opcao == 2:
        return "audio"
    if opcao == 4 and item.get("conteudo") in ("video", "audio", "ambos"):
        return item["conteudo"]
    return "ambos"


def normalizar_formato_audio(valor):
    fmt = str(valor or "wav").strip().lower()
    return fmt if fmt in FORMATOS_AUDIO else "wav"


def item_requer_ffmpeg(item):
    """Indica se o item depende do ffmpeg para conclusão ou conversão."""
    if item.get("foto"):
        return False
    opcao = item.get("opcao")
    conteudo = conteudo_do_item(item)
    if opcao in (2, 3, 4):
        return True
    if (
        item.get("capitulos")
        or item.get("trecho")
        or item.get("converter_ae")
        or item.get("legendas")
        or item.get("embutir_capa")
    ):
        return True
    if conteudo == "audio":
        return True
    if conteudo == "ambos" and item.get("video") and item.get("audio"):
        return True
    return False


def formato_com_fallback(formato, fallback):
    formato = (formato or "").strip()
    if not formato:
        return fallback
    if "/" in formato:
        return formato
    return f"{formato}/{fallback}"


def eh_formato_audio_separado(fmt):
    """Indica se um formato do yt-dlp contém apenas áudio."""
    vc = (fmt.get("vcodec") or "none").lower()
    ac = (fmt.get("acodec") or "none").lower()
    if vc != "none":
        return False
    if ac != "none":
        return True
    res = (fmt.get("resolution") or "").lower()
    fid = (fmt.get("format_id") or "").lower()
    return "audio" in res or "audio" in fid


def classificar_formato_tabela(codigo, video_codec, audio_codec, resolucao=""):
    """Classifica uma linha da tabela de formatos em 'ambos', 'video', 'audio' ou ''."""
    vc = (video_codec or "").strip().lower()
    ac = (audio_codec or "").strip().lower()
    tem_video = vc not in ("", "-", "none")
    tem_audio = ac not in ("", "-", "none")
    if tem_video and tem_audio:
        return "ambos"
    if tem_video:
        return "video"
    if tem_audio:
        return "audio"
    res = (resolucao or "").strip().lower()
    fid = (codigo or "").strip().lower()
    if "audio" in res or "audio" in fid:
        return "audio"
    return ""


def filtrar_formatos_por_modo(formatos, opcao):
    """Filtra formatos conforme o modo: 1 = só vídeo (sem áudio), 2 = só áudio, 3/4 = todos."""
    lista = list(formatos or [])
    if opcao == 1:
        return [
            fmt
            for fmt in lista
            if (fmt.get("vcodec") or "none").lower() != "none"
            and (fmt.get("acodec") or "none").lower() == "none"
        ]
    if opcao == 2:
        return [fmt for fmt in lista if eh_formato_audio_separado(fmt)]
    return lista


def abrir_no_sistema(caminho):
    """Abre um arquivo ou pasta no gerenciador padrão do sistema operacional."""
    caminho = str(caminho)
    try:
        if os.name == "nt":
            os.startfile(caminho)
        elif os.uname().sysname == "Darwin":
            subprocess.Popen(["open", caminho])
        else:
            subprocess.Popen(["xdg-open", caminho])
        return True
    except OSError:
        return False


NAVEGADORES_COOKIES = ("firefox", "edge", "chrome", "brave", "opera", "vivaldi")

OPCOES_ORIGEM_COOKIES = (
    ("auto", "Automático (recomendado)"),
    ("arquivo", "cookies.txt"),
    ("firefox", "Firefox"),
    ("chrome", "Chrome"),
    ("brave", "Brave"),
    ("edge", "Edge"),
    ("opera", "Opera"),
    ("vivaldi", "Vivaldi"),
)


def rotulo_origem_cookies(codigo):
    for chave, rotulo in OPCOES_ORIGEM_COOKIES:
        if chave == codigo:
            return rotulo
    return OPCOES_ORIGEM_COOKIES[0][1]


def detectar_navegadores_cookies():
    """Retorna navegadores instalados com pasta de perfil detectada (Firefox primeiro no Windows)."""
    home = Path.home()
    if os.name == "nt":
        appdata = Path(os.environ.get("APPDATA") or home / "AppData" / "Roaming")
        local = Path(os.environ.get("LOCALAPPDATA") or home / "AppData" / "Local")
        caminhos = {
            "firefox": [appdata / "Mozilla" / "Firefox" / "Profiles"],
            "edge": [local / "Microsoft" / "Edge" / "User Data"],
            "chrome": [local / "Google" / "Chrome" / "User Data"],
            "brave": [local / "BraveSoftware" / "Brave-Browser" / "User Data"],
            "opera": [
                appdata / "Opera Software" / "Opera Stable",
                appdata / "Opera Software" / "Opera GX Stable",
            ],
            "vivaldi": [local / "Vivaldi" / "User Data"],
        }
    elif hasattr(os, "uname") and os.uname().sysname == "Darwin":
        sup = home / "Library" / "Application Support"
        caminhos = {
            "firefox": [sup / "Firefox" / "Profiles"],
            "edge": [sup / "Microsoft Edge"],
            "chrome": [sup / "Google" / "Chrome"],
            "brave": [sup / "BraveSoftware" / "Brave-Browser"],
            "opera": [sup / "com.operasoftware.Opera"],
            "vivaldi": [sup / "Vivaldi"],
        }
    else:
        cfg = home / ".config"
        caminhos = {
            "firefox": [home / ".mozilla" / "firefox"],
            "edge": [cfg / "microsoft-edge"],
            "chrome": [cfg / "google-chrome"],
            "brave": [cfg / "BraveSoftware" / "Brave-Browser"],
            "opera": [cfg / "opera"],
            "vivaldi": [cfg / "vivaldi"],
        }
    encontrados = []
    for nav in NAVEGADORES_COOKIES:
        if any(p.exists() for p in caminhos.get(nav, ())):
            encontrados.append(nav)
    return encontrados


def arquivo_cookie_valido(arquivo_cookie):
    try:
        p = Path(arquivo_cookie)
        return p.is_file() and p.stat().st_size >= 10
    except OSError:
        return False


def montar_args_cookie(usar_arquivo=False, arquivo_cookie=None, navegador=None):
    """Retorna os argumentos de cookie (--cookies-from-browser ou --cookies)."""
    nav = (navegador or "").strip().lower()
    if nav in NAVEGADORES_COOKIES:
        return ["--cookies-from-browser", nav]
    if usar_arquivo and arquivo_cookie:
        return ["--cookies", str(arquivo_cookie)]
    return []


def listar_fontes_cookie_fallback(
    arquivo_cookie, origem_preferida="auto", navegadores_detectados=None
):
    """Lista ordenada de fontes de cookies (tipo, valor, rotulo) para tentativa automática."""
    origem = (origem_preferida or "auto").strip().lower()
    fontes = []
    tem_txt = arquivo_cookie is not None and arquivo_cookie_valido(arquivo_cookie)

    if origem in NAVEGADORES_COOKIES:
        fontes.append(("browser", origem, rotulo_origem_cookies(origem)))
        if tem_txt:
            fontes.append(("arquivo", str(arquivo_cookie), "cookies.txt"))
        navegadores = (
            detectar_navegadores_cookies()
            if navegadores_detectados is None
            else list(navegadores_detectados)
        )
        for nav in navegadores:
            if nav in NAVEGADORES_COOKIES and nav != origem:
                fontes.append(("browser", nav, rotulo_origem_cookies(nav)))
        return fontes

    if origem == "arquivo":
        if tem_txt:
            fontes.append(("arquivo", str(arquivo_cookie), "cookies.txt"))
        return fontes

    # Modo automático: tenta cookies.txt (se existir) e depois navegadores instalados
    if tem_txt:
        fontes.append(("arquivo", str(arquivo_cookie), "cookies.txt"))
    navegadores = (
        detectar_navegadores_cookies()
        if navegadores_detectados is None
        else list(navegadores_detectados)
    )
    for nav in navegadores:
        if nav in NAVEGADORES_COOKIES:
            fontes.append(("browser", nav, rotulo_origem_cookies(nav)))
    return fontes


def formatar_tamanho_bytes(tamanho):
    if tamanho is None:
        return "-"
    try:
        valor = float(tamanho)
    except (TypeError, ValueError):
        return "-"
    if valor <= 0:
        return "-"
    unidades = ("B", "KB", "MB", "GB", "TB")
    indice = 0
    while valor >= 1024 and indice < len(unidades) - 1:
        valor /= 1024.0
        indice += 1
    if indice <= 1:
        return f"{valor:.0f} {unidades[indice]}"
    if indice == 2:
        return f"{valor:.1f} {unidades[indice]}"
    return f"{valor:.2f} {unidades[indice]}"


def precisa_cookies_erro(texto):
    texto_lower = (texto or "").lower()
    indicadores = (
        "not a bot",
        "sign in to confirm",
        "sign in",
        "cookies are required",
        "cookies required",
        "use --cookies",
        "logged-in",
        "log in",
        "login required",
        "only available for logged",
        "password-protected",
        "private video",
        "http error 403",
        "http error 401",
        "403: forbidden",
        "401: unauthorized",
        "members-only",
        "age-restricted",
        "oauth",
    )
    if any(ind in texto_lower for ind in indicadores):
        return True
    return "cookies" in texto_lower and (
        "invalid" in texto_lower or "expired" in texto_lower
    )


def formatar_duracao(segundos):
    if segundos is None:
        return "Duração desconhecida"
    try:
        total = int(float(segundos))
    except (ValueError, TypeError):
        return "Duração desconhecida"
    if total < 0:
        return "Duração desconhecida"
    horas, resto = divmod(total, 3600)
    minutos, segs = divmod(resto, 60)
    if horas:
        return f"{horas}:{minutos:02d}:{segs:02d}"
    return f"{minutos}:{segs:02d}"


def limpar_nome_arquivo(nome):
    """Remove caracteres inválidos para nome de arquivo no Windows."""
    limpo = re.sub(r'[\\/:*?"<>|]+', "", nome or "")
    limpo = re.sub(r"\s+", " ", limpo).strip().rstrip(".")
    return limpo or "arquivo"


def normalizar_tempo(texto):
    """Normaliza tempos de corte (ex: 1:30 -> 01:30) ou retorna None se inválido."""
    texto = (texto or "").strip()
    if not re.fullmatch(r"\d{1,2}(?::\d{2}){1,2}", texto):
        return None
    partes = [int(parte) for parte in texto.split(":")]
    if len(partes) == 2:
        minutos, segundos = partes
        if segundos >= 60:
            return None
        return f"{minutos:02d}:{segundos:02d}"
    horas, minutos, segundos = partes
    if minutos >= 60 or segundos >= 60:
        return None
    return f"{horas:02d}:{minutos:02d}:{segundos:02d}"


def tempo_para_segundos(texto):
    """Converte MM:SS ou HH:MM:SS válido para segundos inteiros."""
    partes = [int(parte) for parte in texto.split(":")]
    if len(partes) == 2:
        minutos, segundos = partes
        return minutos * 60 + segundos
    horas, minutos, segundos = partes
    return horas * 3600 + minutos * 60 + segundos


def extrair_video_id(link):
    """Extrai o ID de um link do YouTube para buscar a capa."""
    parsed = analisar_url(link)
    if not parsed:
        return None
    host = (parsed.hostname or "").lower()
    if "youtu.be" in host:
        vid = parsed.path.lstrip("/").split("/")[0]
        return vid or None
    if "youtube.com" in host:
        qs = parse_qs(parsed.query)
        if "v" in qs and qs["v"]:
            return qs["v"][0]
        partes = [p for p in parsed.path.split("/") if p]
        for idx, p in enumerate(partes):
            if p in ("shorts", "embed", "live") and idx + 1 < len(partes):
                return partes[idx + 1]
    return None


def _pontos_retangulo_arredondado(x1, y1, x2, y2, raio):
    return [
        x1 + raio, y1,
        x2 - raio, y1,
        x2, y1,
        x2, y1 + raio,
        x2, y2 - raio,
        x2, y2,
        x2 - raio, y2,
        x1 + raio, y2,
        x1, y2,
        x1, y2 - raio,
        x1, y1 + raio,
        x1, y1,
    ]


def misturar_cores(cor1, cor2, fator):
    if not (CORES_ACEITAS_HEX.match(cor1) and CORES_ACEITAS_HEX.match(cor2)):
        return cor1
    r1, g1, b1 = int(cor1[1:3], 16), int(cor1[3:5], 16), int(cor1[5:7], 16)
    r2, g2, b2 = int(cor2[1:3], 16), int(cor2[3:5], 16), int(cor2[5:7], 16)
    r = int(r1 + (r2 - r1) * fator)
    g = int(g1 + (g2 - g1) * fator)
    b = int(b1 + (b2 - b1) * fator)
    return f"#{r:02x}{g:02x}{b:02x}"


def interpolar_hover(atual, alvo, passo=0.22):
    """Avança suavemente um progresso de hover entre 0.0 e 1.0 sem ultrapassar o alvo."""
    atual = max(0.0, min(1.0, float(atual)))
    alvo = max(0.0, min(1.0, float(alvo)))
    if abs(alvo - atual) <= passo:
        return alvo
    return atual + (passo if alvo > atual else -passo)


def calcular_padding_zoom(
    progresso, pressionado=False, pad_repouso=3.0, pad_hover=1.0, pad_press=2.2
):
    """Calcula a margem interna para um zoom curto ease-out sem deslocar o layout."""
    if pressionado:
        return float(pad_press)
    p = max(0.0, min(1.0, float(progresso)))
    suave = 1.0 - (1.0 - p) * (1.0 - p)
    return pad_repouso + (pad_hover - pad_repouso) * suave


def mensagem_erro_amigavel(erro):
    texto = str(erro).strip()
    if "Detalhes do yt-dlp:" in texto:
        detalhes = texto.split("Detalhes do yt-dlp:", 1)[1].strip()
    elif texto.lower().startswith(("erro no download:", "erro ao baixar")):
        detalhes = ""
    else:
        detalhes = texto
    texto_lower = detalhes.lower()
    if "yt-dlp não foi encontrado" in texto_lower or "no such file" in texto_lower:
        solucao = "Verifique se o yt-dlp está instalado ou na mesma pasta do programa."
    elif "requested format is not available" in texto_lower:
        solucao = (
            "O código escolhido pode não existir para este link. O download tenta "
            "automaticamente formatos alternativos; se nenhum funcionar, atualize o "
            "yt-dlp e confira se o vídeo ainda está disponível."
        )
    elif "not a bot" in texto_lower or "sign in to confirm" in texto_lower:
        if (
            "dpapi" in texto_lower
            or "failed to decrypt" in texto_lower
            or "app-bound" in texto_lower
            or "cookie database" in texto_lower
            or "could not copy" in texto_lower
        ):
            solucao = (
                "O YouTube pediu verificação anti-bot ('não sou um robô') e o Windows "
                "bloqueou os cookies do Chrome, Brave e Edge (DPAPI).\n"
                "Nesse caso, desmarcar 'Cookies' não resolve. Para voltar a baixar:\n"
                "• Mais confiável: exporte um cookies.txt do YouTube (extensão "
                "'Get cookies.txt LOCALLY') e coloque na mesma pasta do Baixador.exe "
                "(Baixador_App\\cookies.txt), depois marque 'Cookies'.\n"
                "• Alternativa: instale o Firefox, faça login no YouTube nele e tente novamente.\n"
                "• Se usar VPN, desligue e clique em 'Atualizar yt-dlp' no topo.\n"
                "• Se persistir mesmo com cookies válidos, instale um provedor de PO Token "
                "(ex.: yt-dlp-getpot-wpc no Windows ou bgutil-ytdlp-pot-provider)."
            )
        else:
            solucao = (
                "O YouTube pediu verificação anti-bot ('não sou um robô').\n"
                "• Clique em 'Atualizar yt-dlp' no topo e tente novamente.\n"
                "• Coloque um cookies.txt exportado do YouTube na pasta do programa "
                "(Baixador_App\\cookies.txt) ou use o Firefox logado no YouTube.\n"
                "• Se persistir mesmo com cookies válidos, um provedor de PO Token "
                "(ex.: yt-dlp-getpot-wpc no Windows ou bgutil-ytdlp-pot-provider) ajuda a validar a sessão.\n"
                "• Se usar VPN, desligue e tente novamente."
            )
    elif (
        "dpapi" in texto_lower
        or "failed to decrypt" in texto_lower
        or "app-bound" in texto_lower
        or "issues/10927" in texto_lower
        or "cookie database" in texto_lower
        or ("could not copy" in texto_lower and "cookie" in texto_lower)
    ):
        solucao = (
            "O Windows bloqueou a leitura dos cookies do navegador (proteção DPAPI / "
            "App-Bound do Chrome, Brave e Edge).\n"
            "• Para vídeos públicos ou não listados: desmarque 'Cookies' e tente novamente.\n"
            "• Para vídeos privados/restritos: escolha Firefox em 'Origem dos cookies', "
            "feche o navegador ou use um arquivo cookies.txt na pasta do programa."
        )
    elif "vimeo" in texto_lower and ("403" in texto_lower or "forbidden" in texto_lower):
        solucao = (
            "O Vimeo retornou erro 403 Forbidden (muito comum em vídeos incorporados ou de cursos).\n"
            "• Preencha o campo 'Referer (opcional)' com o endereço da página/site onde o vídeo está "
            "incorporado (ex.: https://site-do-curso.com) e tente novamente.\n"
            "• Se o vídeo for privado, ative 'Cookies' com um cookies.txt exportado ou Firefox logado."
        )
    elif precisa_cookies_erro(texto_lower):
        solucao = (
            "O site exige autenticação. Use um cookies.txt na pasta do programa "
            "(Baixador_App\\cookies.txt) ou escolha Firefox em 'Origem dos cookies' "
            "(Chrome, Brave e Edge podem bloquear cookies via DPAPI no Windows)."
        )
    elif "tempo esgotado" in texto_lower or "timed out" in texto_lower or "conexão" in texto_lower:
        solucao = "Confira a internet, tente novamente e verifique se o vídeo está acessível."
    elif "foto" in texto.lower() or "imagem" in texto.lower():
        solucao = "Confira se o endereço aponta para uma imagem acessível e se há espaço na pasta de destino."
    else:
        solucao = "Tente novamente. Se continuar, atualize o yt-dlp e confira a URL e as configurações."
    return f"{texto}\n\nComo resolver:\n{solucao}"


_PADROES_ERRO_SITE_YTDLP = (
    "unable to extract",
    "extractor",
    "signature extraction",
    "nsig",
    "n challenge",
    "sabr",
    "player response",
    "unsupported url",
    "requested format is not available",
    "http error 403",
    "http error 404",
    "http error 410",
    "http error 429",
    "403 forbidden",
    "not a bot",
    "sign in to confirm",
    "po token",
    "video unavailable",
    "json decode",
    "failed to parse json",
    "regex",
    "unable to download webpage",
    "unable to download video data",
    "no video formats found",
    "this video is unavailable",
    "content isn't available",
)


def erro_provavel_site_ou_ytdlp(erro):
    """Retorna True quando o erro parece mudança de site/extrator resolvível atualizando yt-dlp."""
    texto = str(erro or "").strip().lower()
    if not texto:
        return False
    # Ignora erros claramente locais (arquivo/ffmpeg/permissão/pasta/foto)
    if (
        "yt-dlp não foi encontrado" in texto
        or "ffmpeg não foi encontrado" in texto
        or "pillow ausente" in texto
        or "espaço insuficiente" in texto
    ):
        return False
    return any(padrao in texto for padrao in _PADROES_ERRO_SITE_YTDLP)


def ler_entradas_historico(caminho_historico):
    """Lê historico.log e retorna lista estruturada de registros (mais recentes por último)."""
    try:
        linhas = caminho_historico.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    entradas = []
    atual = None
    for linha in linhas:
        if not linha.strip():
            continue
        if linha.startswith("  Arquivo:") and atual is not None:
            atual["arquivo"] = linha.split("Arquivo:", 1)[1].strip()
            continue
        partes = [p.strip() for p in linha.split("|", 4)]
        if len(partes) == 5:
            atual = {
                "data": partes[0],
                "plataforma": partes[1],
                "opcao_texto": partes[2],
                "resultado": partes[3],
                "link": partes[4],
                "arquivo": "",
            }
            entradas.append(atual)
    return entradas


def serializar_item_fila(item):
    """Extrai apenas campos JSON-serializáveis de um item da fila."""
    status = item.get("status", "aguardando")
    if status == "baixando":
        status = "pausado"
    trecho = item.get("trecho")
    if isinstance(trecho, (list, tuple)) and len(trecho) == 2:
        trecho_limpo = [str(trecho[0]), str(trecho[1])]
    else:
        trecho_limpo = None
    return {
        "link": str(item.get("link", "")),
        "opcao": int(item.get("opcao", 3)),
        "cookies": bool(item.get("cookies", False)),
        "cookie_origem": str(item.get("cookie_origem", "") or ""),
        "capitulos": bool(item.get("capitulos", False)),
        "trecho": trecho_limpo,
        "conteudo": item.get("conteudo"),
        "video": str(item.get("video", "") or ""),
        "audio": str(item.get("audio", "") or ""),
        "video_codec": str(item.get("video_codec", "") or ""),
        "audio_codec": str(item.get("audio_codec", "") or ""),
        "video_combinado": bool(item.get("video_combinado", False)),
        "sobrescrever": bool(item.get("sobrescrever", False)),
        "converter_ae": bool(item.get("converter_ae", False)),
        "audio_formato": normalizar_formato_audio(item.get("audio_formato", "wav")),
        "legendas": bool(item.get("legendas", False)),
        "embutir_capa": bool(item.get("embutir_capa", False)),
        "foto": bool(item.get("foto", False)),
        "referer": normalizar_referer(item.get("referer", "")),
        "status": status,
    }


def extrair_pngs_ico(caminho_ico):
    """Extrai frames PNG embutidos de um arquivo .ico (para iconphoto nítido sem Pillow)."""
    try:
        dados = Path(caminho_ico).read_bytes()
    except OSError:
        return []
    if len(dados) < 6:
        return []
    reservado, tipo, qtd = struct.unpack_from("<HHH", dados, 0)
    if reservado != 0 or tipo != 1 or qtd <= 0:
        return []
    pngs = []
    for idx in range(qtd):
        pos = 6 + idx * 16
        if pos + 16 > len(dados):
            break
        largura, altura, _cores, _rsv, _planos, _bpp, tamanho, offset = (
            struct.unpack_from("<BBBBHHII", dados, pos)
        )
        if offset + tamanho > len(dados):
            continue
        blob = dados[offset : offset + tamanho]
        if blob.startswith(b"\x89PNG\r\n\x1a\n"):
            dim = (largura or 256) * (altura or 256)
            pngs.append((dim, blob))
    pngs.sort(key=lambda item: item[0], reverse=True)
    return [blob for _, blob in pngs]
