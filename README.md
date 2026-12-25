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
- **After Effects ProRes 422 HQ conversion**: optionally transcode videos to **MOV ProRes 422 HQ (10-bit 4:2:2) + uncompressed 24-bit PCM audio** with no quality loss (keeps the original file if anything fails).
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
- **`ffmpeg` and `ffprobe`** on `PATH` or next to the app (required for merging streams, trimming, audio conversion, and ProRes 422 HQ).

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
