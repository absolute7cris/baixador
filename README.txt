Baixador — Versão Modular
========================================

Arquivos incluídos:
- Gerar_EXE.bat      Compila o aplicativo Baixador.exe (com ícone embutido e atalho opcional)
- Baixador.pyw       Atalho sem janela preta do CMD no Windows (execução via Python)
- icone.ico          Ícone do aplicativo para Windows (barra de tarefas e atalhos)
- main.py            Ponto de entrada do aplicativo
- ui.py              Janela principal (orquestrador Tkinter, modo, URL e Referer)
- ui_tema.py         Paleta de cores, estilo ttk e botão animado (BotaoAcao)
- ui_formatos.py     Consulta de formatos, tabela de faixas e card de miniatura
- ui_fila.py         Fila paralela, persistência atômica e historico.log
- ui_dialogos.py     Janelas auxiliares (erros, playlist, importação em lote e histórico)
- auth_browser.py    Login embutido persistente (WebView2/pywebview) e cookies.txt
- downloader.py      Integração com yt-dlp, nomes limpos sem sobrescrever, legendas e capa
- conversao.py       Conversão para MOV ProRes 422 HQ/PCM 24-bit (After Effects), fotos PNG e limpeza
- utils.py           Validação de URLs, parser de listas .txt, histórico e utilitários
- config.py          Caminhos, aceleração de downloads, detecção dinâmica e config.json
- test_baixador.py   Testes unitários das funções principais

Requisitos:
1. Python 3.10+
2. Dependências opcionais recomendadas:
   pip install pillow tkinterdnd2
3. Tenha yt-dlp e ffmpeg no PATH ou na mesma pasta dos arquivos .py
   (opcional: aria2c para acelerar downloads multi-conexão).

Como gerar o aplicativo Baixador.exe e criar atalho no Menu Iniciar (Windows):
  Dê um duplo clique em Gerar_EXE.bat

Como executar manualmente via Python:
  Dê um duplo clique em Baixador.pyw (ou rode: python main.py)

Como rodar os testes:
  python -m unittest test_baixador.py
