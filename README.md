# Baixador

Aplicativo desktop em Python/Tkinter para baixar vídeos, áudios, playlists e fotos de vários sites (YouTube, Vimeo, Instagram, TikTok, X/Twitter, Facebook, Twitch, SoundCloud e outros suportados pelo `yt-dlp`) com interface limpa, fila persistente e foco em praticidade no Windows.

## Recursos principais

- **Interface limpa e leve (Tkinter)**: layout claro com cartões organizados, prévia do vídeo, indicador de tamanho e log legível.
- **Fila de downloads persistente**: adiciona vários links (inclusive colando uma lista ou importando arquivo `.txt`), permite pausar/retomar/cancelar e salva itens pendentes automaticamente em `fila_salva.json`.
- **Histórico interativo**: visualize downloads anteriores, filtre resultados, copie links, abra o arquivo salvo ou adicione novamente à fila.
- **Múltiplos modos de download**: vídeo + áudio, somente vídeo, somente áudio, corte de trecho por tempo (`MM:SS` ou `HH:MM:SS`) e download de fotos em PNG.
- **Escolha manual de formatos**: selecione exatamente o código de vídeo e áudio desejado (duplo clique na tabela aplica o formato).
- **Compatibilidade com After Effects**: opção para converter automaticamente vídeos para **MOV ProRes 422 HQ (10-bit 4:2:2) + áudio PCM 24-bit**, preservando máxima qualidade para edição (e mantendo o arquivo original caso ocorra alguma falha).
- **Cookies do navegador com fallback automático**: vem em **Automático (recomendado)** — detecta apenas os navegadores instalados no PC (além de `cookies.txt`) e aceita escolher manualmente Firefox, Chrome, Brave, Edge, Opera ou Vivaldi.
- **Downloads acelerados**: suporte a até 8 downloads simultâneos, 16 fragmentos paralelos, blocos de 10 MB, buffer de 256 KB, novas tentativas automáticas e uso automático de `aria2c` quando instalado.
- **Atualização automática e botão manual**: verifica e atualiza `yt-dlp`, `ffmpeg` e `ffprobe` silenciosamente a cada 12 horas, e também traz o botão **Atualizar yt-dlp** na barra superior para atualizar e ver o resultado na hora.
- **Executável `.exe` e instalador Windows (`Baixador_Setup.exe`)**: o script `Instalador.iss` e o GitHub Actions geram o instalador pronto (com `yt-dlp.exe` e `ffmpeg.exe` embutidos) onde a pessoa escolhe a pasta de instalação e, ao abrir pela primeira vez, escolhe onde salvar os vídeos.
- **Multi-idioma**: seletor no topo com **Português (Brasil)**, **English**, **Español**, **Français** e **Deutsch** (salvo em `config.json`).
- **Janela de erro com botão "Copiar erro"**: facilita copiar o diagnóstico completo com um clique.

## Requisitos

### Obrigatórios
- **Windows 10/11** (também roda via `python main.py` em Linux/macOS, exceto o atalho `.bat`).
- **Python 3.10 ou superior** — durante a instalação no Windows, marque **"Add python.exe to PATH"**.
- **`yt-dlp`** disponível no `PATH` ou na mesma pasta do aplicativo (`yt-dlp.exe`).
- **`ffmpeg` e `ffprobe`** no `PATH` ou na mesma pasta do aplicativo (necessários para juntar vídeo/áudio, cortar trechos, converter áudio ou preparar vídeos para After Effects).

### Opcionais (recomendados)
- **`pillow`**: melhora o tratamento de miniaturas e imagens.
- **`tkinterdnd2`**: permite arrastar e soltar links/arquivos `.txt` na janela.
- **`aria2c`**: acelera downloads com múltiplas conexões quando presente no `PATH` ou na mesma pasta do aplicativo.
- **`node` ou `deno`**: usados automaticamente pelo `yt-dlp` quando detectados para suporte a desafios JS.

## Baixar pronto para Windows (Recomendado — sem precisar de Python)

1. Acesse a aba **Releases** no GitHub.
2. Baixe **`Baixador_Setup.exe`** (instalador — deixa você escolher a pasta onde instalar e cria atalhos) **ou** **`Baixador_Portable.zip`** (versão portátil).
3. Ao abrir o Baixador pela primeira vez, ele pergunta **onde você quer salvar seus vídeos baixados** e você pode trocar o idioma no seletor do topo (**Português / English / Español / Français / Deutsch**).

> Para publicar uma nova versão com instalador automático no GitHub, basta criar e enviar uma tag:
> ```bash
> git tag v1.0.0
> git push --tags
> ```
> O workflow `.github/workflows/release-windows.yml` compila o `Baixador.exe`, baixa `yt-dlp.exe` + `ffmpeg.exe`/`ffprobe.exe` oficiais, gera `Baixador_Setup.exe` e `Baixador_Portable.zip` e anexa na Release automaticamente.

## Como instalar pelo código-fonte (Windows)

1. **Baixe os arquivos do repositório**:
   - Clique no botão verde **Code** > **Download ZIP**.
   - Extraia a pasta em um local fixo (exemplo: `C:\Apps\Baixador`).
2. **Instale o Python 3.10+**:
   - Baixe em [python.org/downloads](https://www.python.org/downloads/) e marque **"Add python.exe to PATH"**.
3. **Instale o `yt-dlp` e o `ffmpeg`** (abra o Prompt de Comando / PowerShell e rode):
   ```bash
   winget install yt-dlp.yt-dlp Gyan.FFmpeg
   ```
   *(Opcional para acelerar ainda mais downloads:)*
   ```bash
   winget install aria2.aria2
   ```
   > Alternativa: você também pode colocar `yt-dlp.exe`, `ffmpeg.exe`, `ffprobe.exe` e `aria2c.exe` diretamente dentro da mesma pasta do Baixador.
4. **Instale as dependências Python opcionais** (dentro da pasta do Baixador):
   ```bash
   pip install -r requirements.txt
   ```
5. **Gere o aplicativo `Baixador.exe` (e crie o atalho no Menu Iniciar)**:
   - Dê um duplo clique em **`Gerar_EXE.bat`**.
   - Ele compila `Baixador_App\Baixador.exe` com o ícone embutido e pergunta se você quer criar/atualizar o atalho no Menu Iniciar e na Área de Trabalho.

### Executar manualmente
- Duplo clique em `Baixador.pyw` (sem terminal), **ou**
- No terminal, dentro da pasta:
  ```bash
  python main.py
  ```

### Gerar o executável `Baixador.exe` (Windows)
- Dê um duplo clique em **`Gerar_EXE.bat`** — ele instala o PyInstaller automaticamente, compila `Baixador_App\Baixador.exe` com o ícone embutido e pergunta se deseja criar/atualizar os atalhos no Menu Iniciar e na Área de Trabalho.

## Como usar

1. Cole a URL do vídeo, playlist ou foto no campo principal (o aplicativo detecta a plataforma automaticamente).
2. Escolha o modo desejado (vídeo, áudio, ambos, trecho ou foto) ou dê duplo clique em um formato da tabela para selecionar manualmente.
3. Clique em **Adicionar à fila** — ou use a janela de lista para colar vários links (uma URL por linha; linhas começadas com `#` são ignoradas) ou carregar um `.txt`.
4. Ajuste a quantidade de downloads **Simultâneos** se quiser e clique em **Iniciar fila**.
5. Se um site exigir login (idade, membros, vídeo privado que você tem acesso), deixe em **Automático (recomendado)** ou escolha a **Origem dos cookies** manualmente. No Chrome/Brave/Edge pode ser necessário fechar o navegador para leitura dos cookies (ou pode haver bloqueio DPAPI do Windows).

## Estrutura do projeto

```text
Baixador.pyw       Atalho sem janela preta do CMD no Windows (execução via Python)
Gerar_EXE.bat      Compila Baixador.exe com ícone embutido e atalho opcional
Instalador.iss     Script Inno Setup 6 (gera Baixador_Setup.exe com 5 idiomas e escolha de pasta)
.github/workflows/release-windows.yml  Build e publicação automática do instalador no GitHub
icone.ico          Ícone do aplicativo para atalhos, janela e barra de tarefas
main.py                       Ponto de entrada (AppUserModelID e DPI no Windows)
i18n.py                       Traduções (pt-BR, en, es, fr, de)
ui.py                         Janela principal (orquestrador Tkinter, idioma, modo, URL e Referer)
ui_tema.py                    Paleta de cores, estilo ttk e botão animado reutilizável (BotaoAcao)
ui_formatos.py                Consulta de formatos, tabela de faixas e card de miniatura
ui_fila.py                    Fila paralela, persistência atômica (fila_salva.json) e historico.log
ui_dialogos.py                Janelas auxiliares (erros, playlist, lote e histórico)
auth_browser.py               Login embutido persistente (WebView2/pywebview) e cookies.txt
downloader.py                 Integração com yt-dlp, nomes limpos sem sobrescrever, legendas e capa
conversao.py                  Conversão MOV ProRes 422 HQ/PCM 24-bit (After Effects), fotos PNG e limpeza
utils.py                      Validação de URLs, parser .txt, cookies, histórico e utilitários
config.py                     Caminhos (com fallback %APPDATA%), aceleração, detecção dinâmica e config.json
test_baixador.py              Testes unitários das funções principais
requirements.txt              Dependências Python opcionais
```

## Testes

Para rodar os testes unitários:

```bash
python -m unittest test_baixador.py
```

## Privacidade e arquivos pessoais

Nunca suba para o GitHub arquivos gerados localmente ou pessoais:
- `cookies.txt` (**contém suas sessões de login — jamais compartilhe!**)
- `config.json` (preferências locais e caminho da sua pasta de downloads)
- `fila_salva.json` (sua fila pendente local)
- `historico.log` (seu histórico local)
- `Downloads/` (arquivos baixados)

Esses arquivos já estão bloqueados no `.gitignore`.

## Aviso legal

Use este aplicativo apenas para baixar conteúdos que você tem permissão para acessar e salvar, respeitando os direitos autorais e os termos de uso de cada plataforma.

## Licença

Distribuído sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.
