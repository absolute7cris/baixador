from pathlib import Path
import io
import json
import os
import shutil
import subprocess
import sys
import threading


def obter_pasta_script():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def obter_pasta_dados(pasta_base=None):
    """Retorna pasta gravável para config/cookies/fila/sessão (usa %APPDATA% se Program Files for somente leitura)."""
    base = Path(pasta_base) if pasta_base is not None else PASTA_SCRIPT
    if not getattr(sys, "frozen", False):
        return base
    teste = base / f".gravacao_teste_{os.getpid()}"
    try:
        teste.write_text("", encoding="utf-8")
        teste.unlink()
        return base
    except OSError:
        appdata = os.environ.get("APPDATA") or os.environ.get("LOCALAPPDATA")
        destino = Path(appdata) / "Baixador" if appdata else Path.home() / ".baixador"
        try:
            destino.mkdir(parents=True, exist_ok=True)
        except OSError:
            return base
        return destino


PASTA_SCRIPT = obter_pasta_script()
PASTA_DADOS = obter_pasta_dados(PASTA_SCRIPT)
PASTA_SAIDA = (
    Path.home() / "Videos" / "Downloads"
    if os.name == "nt"
    else PASTA_DADOS / "Downloads"
)
ARQUIVO_CONFIG = PASTA_DADOS / "config.json"
ARQUIVO_HISTORICO = PASTA_DADOS / "historico.log"
ARQUIVO_FILA = PASTA_DADOS / "fila_salva.json"
ARQUIVO_COOKIE = PASTA_DADOS / "cookies.txt"
PASTA_SESSAO_LOGIN = PASTA_DADOS / "sessao_login"

YT_DLP = "yt-dlp.exe" if os.name == "nt" else "yt-dlp"
FORMATOS_AUDIO = ("wav", "mp3", "m4a", "flac")
FORMATO_AUDIO_ORIGINAL = "bestaudio[format_note*=original]/bestaudio/best"
FORMATO_VIDEO_AUDIO_ORIGINAL = (
    "bestvideo+bestaudio[format_note*=original]/bestvideo+bestaudio/best"
)
THUMBNAIL_TAMANHO = (200, 113)
VERSAO_APP = "1.0.7"
REPO_GITHUB_APP = "absolute7cris/baixador"
URL_APP_RELEASES_API = f"https://api.github.com/repos/{REPO_GITHUB_APP}/releases/latest"
URL_APP_RELEASES_PAGE = f"https://github.com/{REPO_GITHUB_APP}/releases/latest"
PREFIXO_DOWNLOAD_APP = f"https://github.com/{REPO_GITHUB_APP}/releases/download/"

def localizar_recurso_embutido(nome):
    """Localiza um recurso tanto ao lado do executável/script quanto dentro do bundle PyInstaller."""
    candidato = PASTA_SCRIPT / nome
    if candidato.exists():
        return candidato
    base_bundle = getattr(sys, "_MEIPASS", None)
    if base_bundle:
        embutido = Path(base_bundle) / nome
        if embutido.exists():
            return embutido
    return candidato


def resolver_arquivo_cookie():
    """Retorna o caminho de cookies.txt válido em Baixador_App ou, no .exe, na pasta pai do projeto."""
    try:
        if ARQUIVO_COOKIE.is_file() and ARQUIVO_COOKIE.stat().st_size >= 10:
            return ARQUIVO_COOKIE
    except OSError:
        pass
    if getattr(sys, "frozen", False) and PASTA_SCRIPT.name.lower() == "baixador_app":
        candidato_pai = PASTA_SCRIPT.parent / "cookies.txt"
        try:
            if candidato_pai.is_file() and candidato_pai.stat().st_size >= 10:
                return candidato_pai
        except OSError:
            pass
    return ARQUIVO_COOKIE


def garantir_streams_padrao():
    """Garante sys.stdout/sys.stderr válidos em builds Windows sem console (--noconsole)."""
    if sys.stdout is None:
        sys.stdout = io.StringIO()
    if sys.stderr is None:
        sys.stderr = io.StringIO()


FLAGS_OPCIONAIS = [
    ("--js-runtimes",),
    ("--no-plugin-dirs",),
    ("--trim-filenames", "150"),
]

_ARGS_BASE_CACHE = None
_ARGS_BASE_LOCK = threading.Lock()
_CONFIG_LOCK = threading.Lock()
INTERVALO_VERIFICACAO_UPDATES = 12 * 3600


def opcoes_janela_oculta():
    if os.name != "nt":
        return {}
    return {"creationflags": subprocess.CREATE_NO_WINDOW}


def localizar_ferramenta(nome):
    ext = ".exe" if os.name == "nt" else ""
    candidato = PASTA_SCRIPT / f"{nome}{ext}"
    if candidato.exists():
        return str(candidato)
    return shutil.which(nome)


def obter_executavel_ytdlp():
    ytdlp_local = PASTA_SCRIPT / YT_DLP
    if ytdlp_local.exists():
        return str(ytdlp_local)
    return shutil.which("yt-dlp") or YT_DLP


EXECUTAVEL = obter_executavel_ytdlp()


def tem_ffmpeg():
    return bool(localizar_ferramenta("ffmpeg"))


def tem_ffprobe():
    return bool(localizar_ferramenta("ffprobe"))


def obter_aria2c():
    aria2c_local = PASTA_SCRIPT / ("aria2c.exe" if os.name == "nt" else "aria2c")
    if aria2c_local.exists():
        return str(aria2c_local), True
    encontrado = shutil.which("aria2c")
    if encontrado:
        return encontrado, True
    return "aria2c", False


def detectar_flags_suportadas(executavel):
    suporte = set()
    try:
        resultado = subprocess.run(
            [executavel, "--help"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
            **opcoes_janela_oculta(),
        )
        texto = (resultado.stdout or "") + (resultado.stderr or "")
        suporte = {grupo[0] for grupo in FLAGS_OPCIONAIS if grupo[0] in texto}
    except (OSError, subprocess.TimeoutExpired):
        pass
    return suporte


def _remover_args_aria2c(args):
    limpo = []
    i = 0
    while i < len(args):
        if args[i] in ("--downloader", "--downloader-args"):
            i += 2
            continue
        limpo.append(args[i])
        i += 1
    return limpo


def montar_argumentos_base(incluir_aria2c=True):
    args = [
        "--continue",
        "--newline",
        "--retries",
        "15",
        "--fragment-retries",
        "20",
        "--extractor-retries",
        "5",
        "--file-access-retries",
        "10",
        "--retry-sleep",
        "fragment:exp=1:10",
        "--socket-timeout",
        "30",
        "--concurrent-fragments",
        "16",
        "--http-chunk-size",
        "10M",
        "--buffer-size",
        "256K",
    ]
    executavel = obter_executavel_ytdlp()
    suporte = detectar_flags_suportadas(executavel)
    runtimes = [runtime for runtime in ("node", "deno") if shutil.which(runtime)]
    if "--js-runtimes" in suporte:
        for runtime in runtimes:
            args.extend(("--js-runtimes", runtime))
    for grupo in FLAGS_OPCIONAIS:
        if grupo[0] in suporte and grupo[0] != "--js-runtimes":
            args.extend(grupo)
    if incluir_aria2c:
        aria2c_cmd, aria2c_ok = obter_aria2c()
        if aria2c_ok:
            args.extend(
                [
                    "--downloader",
                    aria2c_cmd,
                    "--downloader-args",
                    "aria2c:-x 16 -s 16 -k 1M -j 16 --file-allocation=none --retry-wait=2 --max-tries=10 --summary-interval=1",
                ]
            )
    return args


def obter_argumentos_base(incluir_aria2c=True):
    global _ARGS_BASE_CACHE
    with _ARGS_BASE_LOCK:
        if _ARGS_BASE_CACHE is None:
            _ARGS_BASE_CACHE = montar_argumentos_base(incluir_aria2c=True)
        resultado = list(_ARGS_BASE_CACHE)
    if not incluir_aria2c:
        return _remover_args_aria2c(resultado)
    return resultado


def invalidar_cache_argumentos():
    global _ARGS_BASE_CACHE
    with _ARGS_BASE_LOCK:
        _ARGS_BASE_CACHE = None


def obter_argumentos_js():
    argumentos = obter_argumentos_base()
    resultado = []
    for indice, argumento in enumerate(argumentos[:-1]):
        if argumento == "--js-runtimes":
            resultado.extend((argumento, argumentos[indice + 1]))
    return resultado


def carregar_config():
    with _CONFIG_LOCK:
        try:
            with ARQUIVO_CONFIG.open("r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
                return dados if isinstance(dados, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}


def salvar_config(dados):
    with _CONFIG_LOCK:
        try:
            atual = {}
            if ARQUIVO_CONFIG.exists():
                try:
                    with ARQUIVO_CONFIG.open("r", encoding="utf-8") as arq_leitura:
                        lido = json.load(arq_leitura)
                        if isinstance(lido, dict):
                            atual = lido
                except (OSError, json.JSONDecodeError):
                    atual = {}
            atual.update(dados)
            temp = ARQUIVO_CONFIG.with_name(f".{ARQUIVO_CONFIG.name}.{os.getpid()}.tmp")
            try:
                with temp.open("w", encoding="utf-8") as arquivo:
                    json.dump(atual, arquivo, ensure_ascii=False, indent=2)
                    arquivo.flush()
                    os.fsync(arquivo.fileno())
                os.replace(temp, ARQUIVO_CONFIG)
            finally:
                if temp.exists():
                    try:
                        temp.unlink()
                    except OSError:
                        pass
            return True
        except OSError:
            return False


def atualizar_config_campos(**campos):
    return salvar_config(campos)
