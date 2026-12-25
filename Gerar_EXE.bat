@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
title Gerar Baixador.exe

set "APP_DIR=%~dp0"
if "%APP_DIR:~-1%"=="\" set "APP_DIR=%APP_DIR:~0,-1%"
cd /d "%APP_DIR%"

if not exist "%APP_DIR%\main.py" (
    echo [ERRO] main.py nao foi encontrado nesta pasta:
    echo %APP_DIR%
    pause
    exit /b 1
)

if not exist "%APP_DIR%\icone.ico" (
    echo [ERRO] icone.ico nao foi encontrado nesta pasta:
    echo %APP_DIR%
    pause
    exit /b 1
)

set "PY_CMD="
where py >nul 2>&1
if %errorlevel%==0 (
    py -3 -c "import sys" >nul 2>&1
    if !errorlevel!==0 set "PY_CMD=py -3"
)
if not defined PY_CMD (
    where python >nul 2>&1
    if !errorlevel!==0 set "PY_CMD=python"
)
if not defined PY_CMD (
    echo [ERRO] Python 3.10+ nao foi encontrado no Windows.
    echo Instale em https://www.python.org/downloads/ e marque "Add python.exe to PATH".
    pause
    exit /b 1
)

echo.
echo [1/4] Instalando/atualizando dependencias para gerar o executavel...
%PY_CMD% -m pip install --upgrade pyinstaller pillow tkinterdnd2 pywebview
if %errorlevel% neq 0 (
    echo [AVISO] Falha ao instalar algum pacote opcional; tentando continuar apenas com pyinstaller...
    %PY_CMD% -m pip install --upgrade pyinstaller
    if !errorlevel! neq 0 (
        echo [ERRO] Nao foi possivel instalar o PyInstaller.
        pause
        exit /b 1
    )
)

set "EXTRA_ARGS="
%PY_CMD% -c "import tkinterdnd2" >nul 2>&1
if %errorlevel%==0 (
    set "EXTRA_ARGS=--collect-all tkinterdnd2"
) else (
    echo [AVISO] tkinterdnd2 nao encontrado; arrastar e soltar ficara desativado no .exe.
)

%PY_CMD% -c "import PIL" >nul 2>&1
if %errorlevel%==0 (
    set "EXTRA_ARGS=!EXTRA_ARGS! --hidden-import PIL.Image --hidden-import PIL.ImageDraw --hidden-import PIL.ImageOps --hidden-import PIL.ImageTk"
)

%PY_CMD% -c "import webview" >nul 2>&1
if %errorlevel%==0 (
    set "EXTRA_ARGS=!EXTRA_ARGS! --hidden-import webview --collect-all webview"
) else (
    echo [AVISO] pywebview nao encontrado; o login embutido ficara indisponivel no .exe.
)

echo.
echo [2/4] Compilando Baixador.exe com PyInstaller (aguarde 1-2 minutos)...
%PY_CMD% -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name "Baixador" ^
  --icon "icone.ico" ^
  --add-data "icone.ico;." ^
  --exclude-module test_baixador ^
  --hidden-import i18n ^
  !EXTRA_ARGS! ^
  "main.py"

if %errorlevel% neq 0 (
    echo.
    echo [ERRO] Falha ao gerar o Baixador.exe. Confira a mensagem acima.
    pause
    exit /b 1
)

echo.
echo [3/4] Organizando pasta final em "%APP_DIR%\Baixador_App"...
if not exist "%APP_DIR%\Baixador_App" mkdir "%APP_DIR%\Baixador_App"
copy /Y "%APP_DIR%\dist\Baixador.exe" "%APP_DIR%\Baixador_App\Baixador.exe" >nul
if %errorlevel% neq 0 (
    echo [ERRO] Nao foi possivel copiar Baixador.exe para Baixador_App.
    echo        Feche o Baixador.exe se ele estiver aberto e tente novamente.
    pause
    exit /b 1
)
copy /Y "%APP_DIR%\icone.ico" "%APP_DIR%\Baixador_App\icone.ico" >nul
if %errorlevel% neq 0 (
    echo [AVISO] Nao foi possivel atualizar icone.ico em Baixador_App.
)

echo.
echo [4/4] Verificando ferramentas externas (yt-dlp e ffmpeg)...
where yt-dlp >nul 2>&1
if %errorlevel% neq 0 if not exist "%APP_DIR%\Baixador_App\yt-dlp.exe" (
    echo [AVISO] yt-dlp nao encontrado no PATH.
    echo         Rode: winget install yt-dlp.yt-dlp
    echo         ou coloque yt-dlp.exe dentro da pasta Baixador_App.
)
where ffmpeg >nul 2>&1
if %errorlevel% neq 0 if not exist "%APP_DIR%\Baixador_App\ffmpeg.exe" (
    echo [AVISO] ffmpeg nao encontrado no PATH.
    echo         Rode: winget install Gyan.FFmpeg
    echo         ou coloque ffmpeg.exe e ffprobe.exe dentro da pasta Baixador_App.
)

echo.
echo [OK] Executavel criado com sucesso!
echo Arquivo: "%APP_DIR%\Baixador_App\Baixador.exe"
echo.
set /p CRIAR_ATALHO="Deseja criar/atualizar atalhos no Menu Iniciar e Area de Trabalho para o Baixador.exe? (S/N): "
if /I "%CRIAR_ATALHO%"=="S" (
    set "BAIXADOR_APP_DIR=%APP_DIR%\Baixador_App"
    powershell -NoProfile -ExecutionPolicy Bypass -Command ^
      "$appDir = $env:BAIXADOR_APP_DIR; " ^
      "$appExe = Join-Path $appDir 'Baixador.exe'; " ^
      "$icon = Join-Path $appDir 'icone.ico'; " ^
      "$ws = New-Object -ComObject WScript.Shell; " ^
      "$nome = 'Baixador'; " ^
      "foreach ($dest in @((Join-Path ([Environment]::GetFolderPath('Programs')) ($nome + '.lnk')), (Join-Path ([Environment]::GetFolderPath('Desktop')) ($nome + '.lnk')))) { " ^
      "  $s = $ws.CreateShortcut($dest); " ^
      "  $s.TargetPath = $appExe; " ^
      "  $s.WorkingDirectory = $appDir; " ^
      "  $s.Description = $nome; " ^
      "  if (Test-Path $icon) { $s.IconLocation = $icon + ',0' } else { $s.IconLocation = $appExe + ',0' }; " ^
      "  $s.Save(); " ^
      "}; Write-Host '[OK] Atalhos criados para Baixador.exe!' -ForegroundColor Green"
)

echo.
echo Pronto! Voce ja pode abrir "%APP_DIR%\Baixador_App\Baixador.exe".
pause
