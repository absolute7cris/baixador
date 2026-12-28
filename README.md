# Baixador

A lightweight Python/Tkinter desktop app to download videos, audio, playlists, and thumbnails from YouTube, Vimeo, Instagram, TikTok, X/Twitter, Facebook, Twitch, SoundCloud, and other sites supported by `yt-dlp`, with a clean interface, persistent queue, and a ready-to-use Windows installer.

## Key Features

- **Clean, lightweight desktop UI (Tkinter)**: organized light layout with video preview card (thumbnail, title, details), size indicator, and collapsible log.
- **Persistent download queue**: add multiple URLs (paste a list or import a `.txt` file), pause/resume/cancel, and automatically restore pending items from `fila_salva.json`.
- **Interactive history**: view previous downloads, filter entries, copy links, open saved files, or re-queue items with one click.
- **Multiple download modes**: video + audio, video only, audio only (**WAV, MP3, M4A, or FLAC**), section trimming (`MM:SS` or `HH:MM:SS`), and PNG thumbnail export for After Effects.
- **Subtitles & embedded cover art**: optional `.srt` subtitle downloads and embedded thumbnails in supported formats.
- **Clean filenames without overwriting**: removes video IDs from filenames (`Title.ext`) and automatically renames duplicates as `Title (2).ext`, `Title (3).ext` (including sidecar `.srt` files).
- **Manual format & codec selection**: pick exact video and audio stream codes from the table (double-click to apply).
- **After Effects ProRes 422 LT conversion**: optionally transcode videos to **MOV ProRes 422 LT (10-bit 4:2:2) + uncompressed 24-bit PCM audio** with no perceptible additional quality loss during conversion (keeps the original file if anything fails).
- **Embedded login & smart cookie fallback**: persistent Edge WebView2 sign-in (`✓ Logado` status detection for YouTube/Vimeo) plus automatic fallback across detected browsers and `cookies.txt`, and an optional **Referer** field to fix Vimeo `403` errors.
- **Accelerated downloads**: up to 8 parallel downloads, 16 concurrent fragments, 10 MB chunks, automatic retries, and automatic `aria2c` acceleration when installed (with native `yt-dlp` fallback).
- **Auto & manual updates**: silently checks for `yt-dlp`, `ffmpeg`, and `ffprobe` updates every 12 hours, plus an **Update yt-dlp** button in the top bar.
- **Windows installer (`Baixador_Setup.exe`) & portable ZIP**: built automatically via GitHub Actions and Inno Setup 6 with bundled `yt-dlp.exe` and `ffmpeg.exe`/`ffprobe.exe`. Lets users choose the install directory and asks where to save downloaded videos on first launch.
- **Multi-language UI**: live switcher in the top bar for **Português (Brasil)**, **English**, **Español**, **Français**, and **Deutsch** (saved in `config.json`).
- **Diagnostic error window**: includes a **Copy error** button for quick troubleshooting.

## Download for Windows (Recommended — no Python required)

1. Go to the **Releases** page on GitHub.
2. Download **`Baixador_Setup.exe`** (installer — lets you pick the install folder and create shortcuts) **or** **`Baixador_Portable.zip`** (portable version).
3. On first launch, Baixador asks **where you want to save your downloaded videos**. You can change it anytime via **Change folder** and switch the language in the top bar (**Português / English / Español / Français / Deutsch**).

> To publish a new release with an automated Windows installer, create and push a version tag:
> ```bash
> git tag v1.0.0
> git push --tags
> ```
> The `.github/workflows/release-windows.yml` workflow runs the unit tests, builds `Baixador.exe`, bundles official `yt-dlp.exe` and `ffmpeg.exe`/`ffprobe.exe`, generates `Baixador_Setup.exe` and `Baixador_Portable.zip`, and attaches them to the GitHub Release.

## Requirements (running from source)

### Required
- **Windows 10/11** (also runs via `python main.py` on Linux/macOS, except `.bat` scripts and WebView2 login).
- **Python 3.10+** — on Windows, check **"Add python.exe to PATH"** during installation.
- **`yt-dlp`** on `PATH` or next to the app (`yt-dlp.exe`).
- **`ffmpeg` and `ffprobe`** on `PATH` or next to the app (required for merging streams, trimming, audio conversion, and ProRes 422 LT).

### Optional (recommended)
- **`pillow`**: enhanced thumbnail preview and PNG export.
- **`tkinterdnd2`**: drag-and-drop URLs onto the window.
- **`pywebview`**: persistent embedded browser login window.
- **`aria2c`**: multi-connection acceleration when available on `PATH` or next to the app.
- **`node` or `deno`**: used automatically by `yt-dlp` when detected for JS challenges.

## Run from Source (Windows)

1. Download the repository (**Code → Download ZIP**) and extract it to a permanent folder.
2. Install `yt-dlp` and `ffmpeg` (optional `aria2c`):
   ```bash
   winget install yt-dlp.yt-dlp Gyan.FFmpeg
   winget install aria2.aria2
   ```
3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Launch the app:
   - Double-click **`Baixador.pyw`** (no console window), **or**
   - Run `python main.py` in a terminal.
5. To build a standalone `Baixador.exe`, double-click **`Gerar_EXE.bat`**.

## How to Use

1. Paste a video, playlist, or photo URL (platform is detected automatically).
2. Choose the desired mode (video, audio, both, trim section, or PNG photo) or double-click a row in the format table to pick exact streams.
3. Click **Add to queue** — or use **Import `.txt`** / **Paste list** to queue multiple URLs (lines starting with `#` are ignored).
4. Adjust **Parallel** downloads if desired and click **Start queue**.
5. For age-restricted, members-only, or private videos you have access to, use the top **Sign in** button (embedded persistent login) or keep cookie source on **Automatic**.

## Project Structure

```text
Baixador.pyw                          No-console Windows launcher
Gerar_EXE.bat                         Builds Baixador.exe with embedded icon and optional shortcuts
Instalador.iss                        Inno Setup 6 script (builds Baixador_Setup.exe in 5 languages)
.github/workflows/release-windows.yml Automated Windows build and GitHub Release workflow
icone.ico                             App icon for shortcuts, window, and taskbar
main.py                               Entry point (AppUserModelID, DPI scaling, --login-embutido)
i18n.py                               Translations (pt-BR, en, es, fr, de)
ui.py                                 Main window orchestrator (Tkinter, language, URL, Referer, login)
ui_tema.py                            Color palette, ttk styles, and animated BotaoAcao widget
ui_formatos.py                        Format lookup, stream table, and thumbnail preview card
ui_fila.py                            Parallel queue runner, atomic persistence, and history logging
ui_dialogos.py                        Secondary dialogs (errors, playlists, batch import, history)
auth_browser.py                       Persistent embedded login (WebView2/pywebview) & cookies.txt sync
downloader.py                         yt-dlp integration, clean filenames, subtitles, cover art
conversao.py                          MOV ProRes 422 LT / 24-bit PCM conversion, PNG export, cleanup
utils.py                              URL validation, .txt parser, cookie helpers, and utilities
config.py                             Paths (%APPDATA% fallback), acceleration, and config.json
test_baixador.py                      Unit test suite
requirements.txt                      Optional Python dependencies
```

## Tests

```bash
python -m unittest test_baixador.py
```

## Privacy

Never commit personal or locally generated files to GitHub:
- `cookies.txt` (**contains your login sessions — never share it!**)
- `sessao_login/` (embedded browser session data)
- `config.json` (local settings and download folder)
- `fila_salva.json` (local pending queue)
- `historico.log` (local history)
- `Downloads/` (downloaded files)

All of these are already ignored by `.gitignore`.

## Aviso do Windows Defender

Como o **Baixador.exe** é empacotado com **PyInstaller** e ainda **não possui assinatura digital** (certificado pago de *code signing*), o Windows Defender ou o SmartScreen podem exibir um alerta de falso positivo ao baixar ou executar o arquivo.

- Baixe sempre pelo instalador oficial em **GitHub Releases** e confira o hash **SHA-256** publicado na descrição de cada versão (`Get-FileHash .\Baixador_Setup.exe -Algorithm SHA256` no PowerShell).
- **Se o SmartScreen bloquear:** clique em **Mais informações → Executar assim mesmo**.
- **Se o Windows Defender remover ou bloquear:** abra **Segurança do Windows → Proteção contra vírus e ameaças → Gerenciar configurações → Exclusões → Adicionar ou remover exclusões** e adicione a pasta onde o Baixador foi instalado (ou o arquivo `Baixador_Setup.exe`).
- **Enviar falso positivo à Microsoft:** se quiser ajudar a reduzir esses avisos para todos os usuários, envie o arquivo para análise no portal oficial da Microsoft: <https://www.microsoft.com/en-us/wdsi/filesubmission>.

## Atualização do yt-dlp

Sites de vídeo e redes sociais alteram seus formatos e proteções com frequência. Quando um download falhar com erro de extração, formato indisponível ou bloqueio de site, **atualizar o `yt-dlp`** costuma resolver o problema.

O Baixador verifica automaticamente (em segundo plano, sem travar a interface) se há uma versão mais nova do `yt-dlp`, exibe um aviso discreto no topo e também oferece o botão **Atualizar yt-dlp** nas configurações e nas janelas de erro relacionadas a sites.

## Ferramentas relacionadas

Alternativas e complementos para diferentes necessidades de uso:

- **[yt-dlp (linha de comando)](https://github.com/yt-dlp/yt-dlp):** indicado para automação via scripts, servidores ou uso de parâmetros avançados direto no terminal.
- **[JDownloader](https://jdownloader.org/):** útil para downloads em lote de servidores de arquivos, galerias e links fora do foco de vídeo/áudio.
- **[FFmpeg (linha de comando)](https://ffmpeg.org/):** indicado para conversões manuais em lote, filtros personalizados ou ajustes específicos de codec.
- **DaVinci Resolve / Adobe Premiere Pro / After Effects:** softwares de edição e composição que aceitam diretamente os arquivos MP4/MKV, WAV, PNG e ProRes 422 LT gerados.
- **[Audacity](https://www.audacityteam.org/):** adequado para editar, cortar ou reduzir ruído em arquivos apenas de áudio (WAV, FLAC, MP3).

## Legal Notice

Use this application only to download content you have permission to access and save, respecting copyright laws and each platform's terms of service.

## License

Distributed under the MIT License. See [LICENSE](LICENSE) for details.
