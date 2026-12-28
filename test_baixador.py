import sys
import tempfile
import unittest
from pathlib import Path

PASTA_MODULO = Path(__file__).resolve().parent
if str(PASTA_MODULO) not in sys.path:
    sys.path.insert(0, str(PASTA_MODULO))

import utils  # noqa: E402


class TestBaixadorUtils(unittest.TestCase):
    def test_analisar_url_valida_e_invalida(self):
        parsed = utils.analisar_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed.hostname, "www.youtube.com")
        self.assertIsNone(utils.analisar_url("https://[::1"))
        self.assertIsNone(utils.analisar_url(""))
        self.assertIsNone(utils.analisar_url(None))

    def test_parse_lista_urls(self):
        conteudo = """
        # Comentário ignorado
        https://www.youtube.com/watch?v=abc123
        https://www.youtube.com/watch?v=abc123/
        linha invalida sem esquema
        ftp://exemplo.com/arquivo.mp4
        https://vimeo.com/123456
        """
        urls = utils.parse_lista_urls(conteudo)
        self.assertEqual(
            urls,
            [
                "https://www.youtube.com/watch?v=abc123",
                "https://vimeo.com/123456",
            ],
        )

    def test_normalizar_tempo_e_segundos(self):
        self.assertEqual(utils.normalizar_tempo("1:30"), "01:30")
        self.assertEqual(utils.normalizar_tempo("1:02:03"), "01:02:03")
        self.assertIsNone(utils.normalizar_tempo("1:65"))
        self.assertIsNone(utils.normalizar_tempo("abc"))
        self.assertEqual(utils.tempo_para_segundos("01:30"), 90)
        self.assertEqual(utils.tempo_para_segundos("01:00:05"), 3605)

    def test_extrair_video_id(self):
        self.assertEqual(
            utils.extrair_video_id("https://youtu.be/dQw4w9WgXcQ?t=10"),
            "dQw4w9WgXcQ",
        )
        self.assertEqual(
            utils.extrair_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ"),
            "dQw4w9WgXcQ",
        )
        self.assertEqual(
            utils.extrair_video_id("https://www.youtube.com/shorts/xyz987"),
            "xyz987",
        )
        self.assertIsNone(utils.extrair_video_id("https://vimeo.com/12345"))

    def test_limpar_nome_arquivo(self):
        self.assertEqual(utils.limpar_nome_arquivo('Vídeo: "Teste" <1>?'), "Vídeo Teste 1")
        self.assertEqual(utils.limpar_nome_arquivo("///..."), "arquivo")

    def test_conteudo_e_ffmpeg_requerido(self):
        self.assertEqual(utils.conteudo_do_item({"opcao": 1}), "video")
        self.assertEqual(utils.conteudo_do_item({"opcao": 2}), "audio")
        self.assertEqual(utils.conteudo_do_item({"opcao": 5}), "foto")
        self.assertEqual(
            utils.conteudo_do_item({"opcao": 4, "conteudo": "video"}), "video"
        )
        self.assertFalse(utils.item_requer_ffmpeg({"opcao": 5, "foto": True}))
        self.assertFalse(utils.item_requer_ffmpeg({"opcao": 1, "converter_ae": False}))
        self.assertTrue(utils.item_requer_ffmpeg({"opcao": 1, "converter_ae": True}))
        self.assertTrue(utils.item_requer_ffmpeg({"opcao": 3}))
        self.assertTrue(utils.item_requer_ffmpeg({"opcao": 2}))

    def test_formato_com_fallback(self):
        self.assertEqual(utils.formato_com_fallback("", "best"), "best")
        self.assertEqual(utils.formato_com_fallback("137", "bv+ba/b"), "137/bv+ba/b")
        self.assertEqual(utils.formato_com_fallback("137/best", "fallback"), "137/best")

    def test_ler_entradas_historico_e_serializar(self):
        with tempfile.TemporaryDirectory() as tmp:
            hist = Path(tmp) / "historico.log"
            hist.write_text(
                "2026-12-17 15:00:00 | YouTube | opção 3 | OK | https://youtu.be/abc\n"
                "  Arquivo: C:\\Videos\\abc.mp4\n\n"
                "2026-12-17 15:05:00 | Vimeo | opção 2 | ERRO | https://vimeo.com/123\n",
                encoding="utf-8",
            )
            entradas = utils.ler_entradas_historico(hist)
            self.assertEqual(len(entradas), 2)
            self.assertEqual(entradas[0]["plataforma"], "YouTube")
            self.assertEqual(entradas[0]["arquivo"], "C:\\Videos\\abc.mp4")
            self.assertEqual(entradas[1]["resultado"], "ERRO")

        item_sujo = {
            "link": "https://youtu.be/abc",
            "opcao": 3,
            "status": "baixando",
            "_parciais": (Path("/tmp/x.part"), 123.0, []),
        }
        limpo = utils.serializar_item_fila(item_sujo)
        self.assertEqual(limpo["status"], "pausado")
        self.assertNotIn("_parciais", limpo)

    def test_pontos_retangulo_arredondado_lista_plana(self):
        pontos = utils._pontos_retangulo_arredondado(2, 2, 200, 150, 12)
        self.assertEqual(len(pontos), 24)
        self.assertTrue(all(isinstance(v, (int, float)) for v in pontos))

    def test_formatar_tamanho_bytes_e_precisa_cookies(self):
        self.assertEqual(utils.formatar_tamanho_bytes(None), "-")
        self.assertEqual(utils.formatar_tamanho_bytes(0), "-")
        self.assertEqual(utils.formatar_tamanho_bytes(512), "512 B")
        self.assertEqual(utils.formatar_tamanho_bytes(10 * 1024 * 1024), "10.0 MB")
        self.assertEqual(
            utils.formatar_tamanho_bytes(1.5 * 1024 * 1024 * 1024), "1.50 GB"
        )
        self.assertTrue(
            utils.precisa_cookies_erro("ERROR: Sign in to confirm you're not a bot")
        )
        self.assertFalse(utils.precisa_cookies_erro("Video unavailable"))

    def test_vimeo_video_sem_audio_explicito_adiciona_bestaudio(self):
        import downloader  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            cmd = downloader.montar_comando_ytdlp(
                {
                    "link": "https://vimeo.com/123456",
                    "opcao": 3,
                    "cookies": False,
                    "capitulos": False,
                    "trecho": None,
                    "video": "dash-1080",
                    "audio": "",
                    "video_codec": "avc1.640028",
                    "audio_codec": "",
                    "video_combinado": False,
                },
                Path(tmp),
            )
            idx_f = cmd.index("-f")
            self.assertIn("dash-1080+bestaudio", cmd[idx_f + 1])

    def test_argumentos_base_incluem_aceleracao(self):
        import config  # noqa: E402

        args = config.montar_argumentos_base()
        texto = " ".join(args)
        self.assertIn("--concurrent-fragments 16", texto)
        self.assertIn("--http-chunk-size 10M", texto)
        self.assertIn("--buffer-size 256K", texto)
        self.assertIn("--file-access-retries 10", texto)

    def test_versao_ffmpeg_e_cooldown_updates(self):
        import downloader  # noqa: E402

        self.assertEqual(
            downloader.extrair_versao_ffmpeg(
                "ffmpeg version 7.1.1-essentials_build-www.gyan.dev Copyright"
            ),
            (7, 1, 1),
        )
        self.assertEqual(
            downloader.extrair_versao_ffmpeg("ffprobe version 8.0 Copyright"),
            (8, 0),
        )
        self.assertIsNone(
            downloader.extrair_versao_ffmpeg(
                "ffmpeg version N-118200-g1234567890-20250101"
            )
        )
        self.assertTrue(downloader.versao_eh_mais_nova((7, 1, 1), (7, 1)))
        self.assertTrue(downloader.versao_eh_mais_nova((8, 0), (7, 1, 1)))
        self.assertFalse(downloader.versao_eh_mais_nova((7, 1), (7, 1, 0)))
        self.assertFalse(downloader.versao_eh_mais_nova((7, 0), (7, 1)))
        self.assertTrue(downloader.precisa_verificar_atualizacoes(None, agora=100000))
        self.assertFalse(
            downloader.precisa_verificar_atualizacoes(99000, agora=100000, intervalo=3600)
        )
        self.assertTrue(
            downloader.precisa_verificar_atualizacoes(95000, agora=100000, intervalo=3600)
        )

    def test_salvar_config_preserva_chaves_existentes(self):
        import config  # noqa: E402

        original = config.ARQUIVO_CONFIG
        try:
            with tempfile.TemporaryDirectory() as tmp:
                config.ARQUIVO_CONFIG = Path(tmp) / "config.json"
                config.atualizar_config_campos(ultima_verificacao_updates=12345.0)
                config.salvar_config({"concorrencia": 4})
                dados = config.carregar_config()
                self.assertEqual(dados.get("ultima_verificacao_updates"), 12345.0)
                self.assertEqual(dados.get("concorrencia"), 4)
        finally:
            config.ARQUIVO_CONFIG = original

    def test_cookies_navegador_e_fallback(self):
        import downloader  # noqa: E402

        self.assertEqual(
            utils.montar_args_cookie(navegador="firefox"),
            ["--cookies-from-browser", "firefox"],
        )
        self.assertEqual(
            utils.montar_args_cookie(usar_arquivo=True, arquivo_cookie="/tmp/c.txt"),
            ["--cookies", "/tmp/c.txt"],
        )
        self.assertTrue(utils.precisa_cookies_erro("ERROR: [vimeo] 123: Only available for logged-in users"))
        self.assertTrue(utils.precisa_cookies_erro("HTTP Error 403: Forbidden"))
        self.assertTrue(utils.precisa_cookies_erro("OAuth token missing"))
        self.assertTrue(downloader._erro_acesso_cookie_navegador("Could not copy Chrome cookie database"))

        with tempfile.TemporaryDirectory() as tmp:
            ck = Path(tmp) / "cookies.txt"
            ck.write_text("# Netscape HTTP Cookie File\nexample.com\tTRUE\n", encoding="utf-8")
            fontes_auto = utils.listar_fontes_cookie_fallback(
                ck, origem_preferida="auto", navegadores_detectados=["firefox", "chrome"]
            )
            self.assertEqual([f[0] for f in fontes_auto], ["arquivo", "browser", "browser"])
            self.assertEqual([f[1] for f in fontes_auto], [str(ck), "firefox", "chrome"])

            fontes_ff = utils.listar_fontes_cookie_fallback(
                ck, origem_preferida="brave", navegadores_detectados=["brave", "firefox", "chrome"]
            )
            self.assertEqual(fontes_ff[0][1], "brave")
            self.assertEqual(fontes_ff[1][0], "arquivo")
            self.assertEqual([f[1] for f in fontes_ff[2:]], ["firefox", "chrome"])

            cmd = downloader.montar_comando_ytdlp(
                {
                    "link": "https://vimeo.com/123456",
                    "opcao": 3,
                    "cookies": True,
                    "cookie_origem": "firefox",
                    "capitulos": False,
                    "trecho": None,
                    "video": "",
                    "audio": "",
                },
                Path(tmp),
            )
            self.assertIn("--cookies-from-browser", cmd)
            self.assertEqual(cmd[cmd.index("--cookies-from-browser") + 1], "firefox")

        item = utils.serializar_item_fila(
            {"link": "https://vimeo.com/123456", "cookies": True, "cookie_origem": "firefox"}
        )
        self.assertEqual(item["cookie_origem"], "firefox")

    def test_extrair_pngs_ico(self):
        caminho_ico = PASTA_MODULO / "icone.ico"
        pngs = utils.extrair_pngs_ico(caminho_ico)
        self.assertEqual(len(pngs), 7)
        self.assertTrue(all(p.startswith(b"\x89PNG\r\n\x1a\n") for p in pngs))

    def test_localizar_recurso_embutido_e_streams_seguros(self):
        import config  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            alvo = Path(tmp) / "recurso_teste.ico"
            alvo.write_bytes(b"ok")
            orig_meipass = getattr(sys, "_MEIPASS", None)
            try:
                sys._MEIPASS = tmp
                achado = config.localizar_recurso_embutido("recurso_teste.ico")
                self.assertEqual(achado, alvo)
            finally:
                if orig_meipass is None:
                    if hasattr(sys, "_MEIPASS"):
                        delattr(sys, "_MEIPASS")
                else:
                    sys._MEIPASS = orig_meipass

        orig_out, orig_err = sys.stdout, sys.stderr
        try:
            sys.stdout = None
            sys.stderr = None
            config.garantir_streams_padrao()
            self.assertIsNotNone(sys.stdout)
            self.assertIsNotNone(sys.stderr)
            sys.stdout.write("ok")
            sys.stderr.write("ok")
        finally:
            sys.stdout = orig_out
            sys.stderr = orig_err

    def test_fallback_aria2c_e_seguranca_audio_sem_chave(self):
        import config  # noqa: E402
        import downloader  # noqa: E402

        args_com = [
            "--continue",
            "--downloader",
            "aria2c",
            "--downloader-args",
            "aria2c:-x 16",
            "--buffer-size",
            "256K",
        ]
        self.assertEqual(
            config._remover_args_aria2c(args_com),
            ["--continue", "--buffer-size", "256K"],
        )
        self.assertTrue(
            downloader._erro_acesso_cookie_navegador("Cookie database is locked")
        )
        with tempfile.TemporaryDirectory() as tmp:
            cmd = downloader.montar_comando_ytdlp(
                {"link": "https://youtu.be/abc", "opcao": 2},
                Path(tmp),
                sem_aria2c=True,
            )
            self.assertNotIn("--downloader", cmd)
            self.assertIn("-x", cmd)

    def test_atualizar_ytdlp_nao_roda_pip_quando_frozen(self):
        from unittest.mock import MagicMock, patch
        import downloader  # noqa: E402

        app_fake = MagicMock()
        app_fake.fila_ativa = False
        app_fake._fechando = False
        app_fake._interromper_atualizacao = False
        chamadas = []

        def fake_run(cmd, **_kwargs):
            chamadas.append(cmd)
            res = MagicMock()
            res.returncode = 1
            res.stdout = "You installed yt-dlp with pip"
            res.stderr = ""
            return res

        with patch.object(sys, "frozen", True, create=True), patch.object(
            downloader, "_executar_silencioso", side_effect=fake_run
        ):
            downloader._atualizar_ytdlp_silencioso(app_fake)
        self.assertEqual(len(chamadas), 1)
        self.assertFalse(any("pip" in str(part) for c in chamadas for part in c))

    def test_erro_dpapi_mensagem_amigavel_e_deteccao(self):
        import downloader  # noqa: E402

        erro_dpapi = (
            "ERROR: Failed to decrypt with DPAPI. "
            "See https://github.com/yt-dlp/yt-dlp/issues/10927 for more info"
        )
        self.assertTrue(downloader._erro_acesso_cookie_navegador(erro_dpapi))
        msg = utils.mensagem_erro_amigavel(erro_dpapi)
        self.assertIn("DPAPI", msg)
        self.assertIn("desmarque 'Cookies'", msg)
        self.assertIn("Firefox", msg)

    def test_fallback_sem_cookies_apos_dpapi(self):
        import json
        import queue
        from unittest.mock import MagicMock, patch
        import downloader  # noqa: E402

        comandos = []

        def fake_subprocess_run(cmd, **_kwargs):
            comandos.append(list(cmd))
            res = MagicMock()
            if "--cookies-from-browser" in cmd:
                res.returncode = 1
                res.stdout = ""
                res.stderr = "ERROR: Failed to decrypt with DPAPI. See https://github.com/yt-dlp/yt-dlp/issues/10927"
            else:
                res.returncode = 0
                res.stdout = json.dumps(
                    {
                        "title": "Vídeo teste",
                        "uploader": "Canal",
                        "duration": 60,
                        "formats": [],
                    }
                )
                res.stderr = ""
            return res

        mensagens = queue.Queue()
        orig_cache = downloader._ULTIMA_ORIGEM_COOKIE_OK
        try:
            downloader._ULTIMA_ORIGEM_COOKIE_OK = None
            with patch.object(
                downloader,
                "listar_fontes_cookie_fallback",
                return_value=[("browser", "brave", "Brave (com fallback)")],
            ), patch.object(
                downloader.subprocess, "run", side_effect=fake_subprocess_run
            ):
                downloader.consultar_formatos_link(
                    mensagens,
                    "https://www.youtube.com/watch?v=abc123",
                    usar_cookies=True,
                    origem_cookies="brave",
                )
        finally:
            downloader._ULTIMA_ORIGEM_COOKIE_OK = orig_cache

        self.assertEqual(len(comandos), 2)
        self.assertIn("--cookies-from-browser", comandos[0])
        self.assertNotIn("--cookies-from-browser", comandos[1])
        self.assertNotIn("--cookies", comandos[1])

        eventos = []
        while not mensagens.empty():
            eventos.append(mensagens.get())
        self.assertTrue(any(e[0] == "info_video" for e in eventos))
        self.assertFalse(any(e[0] == "erro_consulta" for e in eventos))
        self.assertFalse(any(e[0] == "cookie_origem_auto" for e in eventos))

    def test_filtrar_formatos_por_modo(self):
        amostra = [
            {"format_id": "137", "vcodec": "avc1.640028", "acodec": "none"},
            {"format_id": "248", "vcodec": "vp9", "acodec": "none"},
            {"format_id": "140", "vcodec": "none", "acodec": "mp4a.40.2"},
            {"format_id": "251", "vcodec": "none", "acodec": "opus"},
            {"format_id": "18", "vcodec": "avc1.42001E", "acodec": "mp4a.40.2"},
            {"format_id": "audio-low", "vcodec": "none", "acodec": "none", "resolution": "audio only"},
        ]
        so_video = utils.filtrar_formatos_por_modo(amostra, 1)
        self.assertEqual([f["format_id"] for f in so_video], ["137", "248"])

        so_audio = utils.filtrar_formatos_por_modo(amostra, 2)
        self.assertEqual([f["format_id"] for f in so_audio], ["140", "251", "audio-low"])

        video_e_audio = utils.filtrar_formatos_por_modo(amostra, 3)
        self.assertEqual(len(video_e_audio), len(amostra))

        cortar = utils.filtrar_formatos_por_modo(amostra, 4)
        self.assertEqual(len(cortar), len(amostra))

    def test_escolha_explicita_cookie_nao_eh_sobrescrita_por_cache(self):
        import downloader  # noqa: E402

        fontes = [
            ("browser", "firefox", "Firefox (com fallback)"),
            ("browser", "brave", "Brave"),
        ]
        orig = downloader._ULTIMA_ORIGEM_COOKIE_OK
        try:
            downloader._ULTIMA_ORIGEM_COOKIE_OK = ("browser", "brave")
            # Escolha explícita deve respeitar a ordem escolhida pelo usuário
            ordenadas_ff = downloader._ordenar_fontes_com_cache(
                fontes, origem_preferida="firefox"
            )
            self.assertEqual(ordenadas_ff[0][1], "firefox")
            # Modo automático aproveita o cache da última fonte que funcionou
            ordenadas_auto = downloader._ordenar_fontes_com_cache(
                fontes, origem_preferida="auto"
            )
            self.assertEqual(ordenadas_auto[0][1], "brave")
            downloader.limpar_cache_cookie_ok()
            self.assertIsNone(downloader._ULTIMA_ORIGEM_COOKIE_OK)
        finally:
            downloader._ULTIMA_ORIGEM_COOKIE_OK = orig

    def test_padrao_auto_e_animacao_hover(self):
        self.assertEqual(utils.OPCOES_ORIGEM_COOKIES[0][0], "auto")
        self.assertEqual(utils.interpolar_hover(0.0, 1.0, passo=0.25), 0.25)
        self.assertEqual(utils.interpolar_hover(0.9, 1.0, passo=0.25), 1.0)
        self.assertEqual(utils.interpolar_hover(0.1, 0.0, passo=0.25), 0.0)
        pad_repouso = utils.calcular_padding_zoom(0.0)
        pad_meio = utils.calcular_padding_zoom(0.5)
        pad_hover = utils.calcular_padding_zoom(1.0)
        pad_press = utils.calcular_padding_zoom(1.0, pressionado=True)
        self.assertGreater(pad_repouso, pad_meio)
        self.assertGreater(pad_meio, pad_hover)
        self.assertGreater(pad_press, pad_hover)
        self.assertLess(pad_press, pad_repouso)

    def test_youtube_bot_check_e_mensagem_combinada_dpapi(self):
        import json
        import queue
        from unittest.mock import MagicMock, patch
        import downloader  # noqa: E402

        erro_comb = (
            "ERRO no download: código de saída 1.\n\n"
            "Detalhes do yt-dlp:\n"
            "ERROR: [youtube] xirSw-VNOSA: Sign in to confirm you're not a bot.\n"
            "Aviso: a leitura dos cookies dos navegadores também foi bloqueada pelo Windows (DPAPI)."
        )
        msg = utils.mensagem_erro_amigavel(erro_comb)
        self.assertIn("cookies.txt", msg)
        self.assertIn("Baixador_App\\cookies.txt", msg)
        self.assertNotIn("desmarque 'Cookies'", msg)

        comandos = []

        def fake_run(cmd, **_kwargs):
            comandos.append(list(cmd))
            res = MagicMock()
            if "--extractor-args" in cmd:
                res.returncode = 0
                res.stdout = json.dumps(
                    {
                        "title": "Música Teste",
                        "uploader": "Canal",
                        "duration": 180,
                        "formats": [],
                    }
                )
                res.stderr = ""
            else:
                res.returncode = 1
                res.stdout = ""
                res.stderr = "ERROR: [youtube] xirSw-VNOSA: Sign in to confirm you're not a bot."
            return res

        mensagens = queue.Queue()
        with patch.object(
            downloader,
            "listar_fontes_cookie_fallback",
            return_value=[],
        ), patch.object(downloader.subprocess, "run", side_effect=fake_run):
            downloader.consultar_formatos_link(
                mensagens,
                "https://youtu.be/xirSw-VNOSA",
                usar_cookies=False,
                origem_cookies="auto",
            )

        self.assertEqual(len(comandos), 2)
        self.assertNotIn("--extractor-args", comandos[0])
        self.assertIn("--extractor-args", comandos[1])
        self.assertIn(downloader.YOUTUBE_EXTRACTOR_ARGS_FALLBACK, comandos[1])

        eventos = []
        while not mensagens.empty():
            eventos.append(mensagens.get())
        self.assertTrue(any(e[0] == "info_video" for e in eventos))
        self.assertFalse(any(e[0] == "erro_consulta" for e in eventos))

    def test_formato_audio_original_inclui_fallback_best(self):
        import config  # noqa: E402
        import downloader  # noqa: E402

        self.assertTrue(config.FORMATO_AUDIO_ORIGINAL.endswith("/best"))
        with tempfile.TemporaryDirectory() as tmp:
            cmd = downloader.montar_comando_ytdlp(
                {"link": "https://exemplo.com/video", "opcao": 2},
                Path(tmp),
            )
            idx_f = cmd.index("-f")
            self.assertEqual(cmd[idx_f + 1], config.FORMATO_AUDIO_ORIGINAL)

    def test_atualizar_ytdlp_manual_estados_e_frozen(self):
        import queue
        from unittest.mock import MagicMock, patch
        import downloader  # noqa: E402

        def executar_com(res_fake, frozen=False, winget_res=None):
            app = MagicMock()
            app.mensagens = queue.Queue()
            chamadas = []

            def fake_run(cmd, **_kwargs):
                chamadas.append(list(cmd))
                if cmd and cmd[0] == "winget" and winget_res is not None:
                    return winget_res
                return res_fake

            with patch.object(sys, "frozen", frozen, create=True), patch.object(
                downloader, "_executar_silencioso", side_effect=fake_run
            ), patch.object(
                downloader, "atualizar_config_campos"
            ), patch.object(
                downloader, "invalidar_cache_argumentos"
            ) as mock_inv, patch.object(
                downloader.shutil,
                "which",
                side_effect=lambda nome: "winget" if nome == "winget" else None,
            ):
                downloader.atualizar_ytdlp_manual(app)
                eventos = []
                while not app.mensagens.empty():
                    eventos.append(app.mensagens.get())
                return chamadas, eventos, mock_inv.called

        # Caso 1: já atualizado
        res_ok = MagicMock(returncode=0, stdout="yt-dlp is up to date (2026.12.01)", stderr="")
        _, ev1, inv1 = executar_com(res_ok)
        self.assertEqual(ev1[-1][0], "update_ytdlp_fim")
        self.assertFalse(ev1[-1][1][2])
        self.assertFalse(inv1)

        # Caso 2: atualizado com sucesso invalida cache
        res_up = MagicMock(returncode=0, stdout="Updated yt-dlp to version 2026.12.22", stderr="")
        _, ev2, inv2 = executar_com(res_up)
        self.assertEqual(ev2[-1][0], "update_ytdlp_fim")
        self.assertFalse(ev2[-1][1][2])
        self.assertTrue(inv2)

        # Caso 3: frozen não chama pip
        res_pip = MagicMock(returncode=1, stdout="You installed yt-dlp with pip", stderr="")
        chamadas3, ev3, _ = executar_com(res_pip, frozen=True)
        self.assertEqual(len(chamadas3), 1)
        self.assertTrue(ev3[-1][1][2])

        # Caso 4: winget em português já atualizado
        res_wg_hint = MagicMock(returncode=1, stdout="Use winget to upgrade", stderr="")
        res_wg_pt = MagicMock(returncode=0, stdout="Nenhuma atualização encontrada.", stderr="")
        _, ev4, inv4 = executar_com(res_wg_hint, winget_res=res_wg_pt)
        self.assertFalse(ev4[-1][1][2])
        self.assertIn("winget", ev4[-1][1][1].lower())
        self.assertFalse(inv4)

    def test_consulta_youtube_tenta_cliente_alt_apos_lock_chrome_e_limpa_null(self):
        import queue
        from unittest.mock import MagicMock, patch
        import downloader  # noqa: E402

        chamadas = []

        def fake_run(cmd, **_kwargs):
            if "--help" in cmd:
                return MagicMock(returncode=0, stdout="", stderr="")
            chamadas.append(list(cmd))
            res = MagicMock()
            if "--extractor-args" in cmd:
                res.returncode = 1
                res.stdout = "null\n"
                res.stderr = "ERROR: [youtube] xirSw-VNOSA: Sign in to confirm you're not a bot."
            elif "--cookies-from-browser" in cmd:
                res.returncode = 1
                res.stdout = ""
                res.stderr = "ERROR: Could not copy Chrome cookie database."
            else:
                res.returncode = 1
                res.stdout = "null\n"
                res.stderr = "ERROR: [youtube] xirSw-VNOSA: Sign in to confirm you're not a bot."
            return res

        mensagens = queue.Queue()
        with patch.object(
            downloader,
            "listar_fontes_cookie_fallback",
            return_value=[("browser", "chrome", "Chrome")],
        ), patch.object(downloader.subprocess, "run", side_effect=fake_run):
            downloader.consultar_formatos_link(
                mensagens,
                "https://youtu.be/xirSw-VNOSA",
                usar_cookies=False,
                origem_cookies="auto",
            )

        self.assertEqual(len(chamadas), 3)
        self.assertNotIn("--cookies-from-browser", chamadas[0])
        self.assertIn("--cookies-from-browser", chamadas[1])
        self.assertIn("--extractor-args", chamadas[2])
        self.assertNotIn("--cookies-from-browser", chamadas[2])

        erros = []
        while not mensagens.empty():
            tipo, val = mensagens.get()
            if tipo == "erro_consulta":
                erros.append(val[1])
        self.assertEqual(len(erros), 1)
        self.assertNotIn("\nnull", erros[0])

    def test_resolver_arquivo_cookie_pasta_pai_no_exe(self):
        from unittest.mock import patch
        import config  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            pasta_proj = Path(tmp)
            pasta_exe = pasta_proj / "Baixador_App"
            pasta_exe.mkdir()
            ck_pai = pasta_proj / "cookies.txt"
            ck_pai.write_text("# Netscape HTTP Cookie File\nexample.com\tTRUE\n", encoding="utf-8")
            with patch.object(sys, "frozen", True, create=True), patch.object(
                config, "PASTA_SCRIPT", pasta_exe
            ), patch.object(
                config, "ARQUIVO_COOKIE", pasta_exe / "cookies.txt"
            ):
                achado = config.resolver_arquivo_cookie()
                self.assertEqual(achado, ck_pai)

    def test_classificar_formato_tabela_audio_vimeo(self):
        self.assertEqual(
            utils.classificar_formato_tabela(
                "hls-akfire_interconnect_quic-audio-medium", "none", "none", "audio only"
            ),
            "audio",
        )
        self.assertEqual(
            utils.classificar_formato_tabela(
                "dash-fastly_skyfire-audio-1", "-", "-", "-"
            ),
            "audio",
        )
        self.assertEqual(
            utils.classificar_formato_tabela("140", "none", "mp4a.40.2", "audio only"),
            "audio",
        )
        self.assertEqual(
            utils.classificar_formato_tabela("137", "avc1.640028", "none", "1920x1080"),
            "video",
        )
        self.assertEqual(
            utils.classificar_formato_tabela("18", "avc1.42001E", "mp4a.40.2", "640x360"),
            "ambos",
        )
        fmt_vimeo = {
            "format_id": "dash-fastly_skyfire-audio-1",
            "vcodec": "none",
            "acodec": None,
            "resolution": "audio only",
        }
        self.assertTrue(utils.eh_formato_audio_separado(fmt_vimeo))

    def test_separador_opcoes_antes_da_url_ytdlp(self):
        import downloader  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            url = "https://www.youtube.com/watch?v=abc123"
            cmd = downloader.montar_comando_ytdlp(
                {"link": url, "opcao": 3},
                Path(tmp),
            )
            self.assertEqual(cmd[-2], "--")
            self.assertEqual(cmd[-1], url)

    def test_erro_acesso_cookie_sem_falso_positivo(self):
        import downloader  # noqa: E402

        self.assertFalse(
            downloader._erro_acesso_cookie_navegador("ERROR: Could not find video 123")
        )
        self.assertTrue(
            downloader._erro_acesso_cookie_navegador(
                "ERROR: could not find firefox cookies database"
            )
        )
        self.assertFalse(
            downloader._erro_acesso_cookie_navegador("Resource is temporarily locked")
        )
        self.assertTrue(
            downloader._erro_acesso_cookie_navegador("Cookie database is locked")
        )

    def test_salvar_config_atomico_sem_arquivo_tmp_residual(self):
        import config  # noqa: E402

        original = config.ARQUIVO_CONFIG
        try:
            with tempfile.TemporaryDirectory() as tmp:
                pasta = Path(tmp)
                config.ARQUIVO_CONFIG = pasta / "config.json"
                self.assertTrue(config.salvar_config({"pasta_saida": "Downloads", "concorrencia": 3}))
                tmps = list(pasta.glob("*.tmp"))
                self.assertEqual(tmps, [])
                self.assertEqual(config.carregar_config()["concorrencia"], 3)
        finally:
            config.ARQUIVO_CONFIG = original

    def test_limpar_arquivos_cancelados_isola_trechos_do_mesmo_video(self):
        import time
        import conversao  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            inicio = time.time() - 5
            alvo = pasta / "Video [abc123] [0100-0200].mp4.part"
            outro = pasta / "Video [abc123] [1000-1100].mp4.part"
            alvo.write_bytes(b"parcial1")
            outro.write_bytes(b"parcial2")
            conversao.limpar_arquivos_cancelados(
                pasta,
                pasta / "Video [abc123] [0100-0200].mp4",
                inicio,
                video_id="abc123",
            )
            self.assertFalse(alvo.exists())
            self.assertTrue(outro.exists())

    def test_referer_validacao_e_comando_ytdlp(self):
        import queue
        from unittest.mock import MagicMock, patch
        import downloader  # noqa: E402

        self.assertEqual(
            utils.normalizar_referer("  https://curso.exemplo.com/aula-1  "),
            "https://curso.exemplo.com/aula-1",
        )
        self.assertEqual(utils.normalizar_referer("javascript:alert(1)"), "")
        self.assertEqual(utils.normalizar_referer("https://site.com\n--exec foo"), "")
        self.assertEqual(utils.normalizar_referer(""), "")

        with tempfile.TemporaryDirectory() as tmp:
            cmd = downloader.montar_comando_ytdlp(
                {
                    "link": "https://vimeo.com/221153933",
                    "opcao": 3,
                    "referer": "https://curso.exemplo.com/aula-1",
                },
                Path(tmp),
            )
            idx = cmd.index("--referer")
            self.assertEqual(cmd[idx + 1], "https://curso.exemplo.com/aula-1")

            cmd_invalido = downloader.montar_comando_ytdlp(
                {"link": "https://vimeo.com/221153933", "opcao": 3, "referer": "ftp://x"},
                Path(tmp),
            )
            self.assertNotIn("--referer", cmd_invalido)

        serializado = utils.serializar_item_fila(
            {"link": "https://vimeo.com/221153933", "referer": "https://curso.exemplo.com"}
        )
        self.assertEqual(serializado["referer"], "https://curso.exemplo.com")

        chamadas = []

        def fake_run(cmd, **_kwargs):
            chamadas.append(list(cmd))
            return MagicMock(
                returncode=1,
                stdout="",
                stderr="ERROR: [vimeo] 221153933: HTTP Error 403: Forbidden",
            )

        mensagens = queue.Queue()
        with patch.object(
            downloader, "listar_fontes_cookie_fallback", return_value=[]
        ), patch.object(downloader.subprocess, "run", side_effect=fake_run):
            downloader.consultar_formatos_link(
                mensagens,
                "https://vimeo.com/221153933",
                usar_cookies=False,
                referer="https://curso.exemplo.com",
            )
        self.assertTrue(chamadas)
        idx = chamadas[0].index("--referer")
        self.assertEqual(chamadas[0][idx + 1], "https://curso.exemplo.com")

    def test_dica_vimeo_403_referer_e_youtube_pot_token(self):
        msg_vimeo = utils.mensagem_erro_amigavel(
            "ERROR: [vimeo] 221153933: HTTP Error 403: Forbidden"
        )
        self.assertIn("Referer", msg_vimeo)

        msg_yt = utils.mensagem_erro_amigavel(
            "ERROR: [youtube] abc: Sign in to confirm you're not a bot."
        )
        self.assertIn("Atualizar yt-dlp", msg_yt)
        self.assertIn("PO Token", msg_yt)

    def test_detectar_provedor_pot_token(self):
        from unittest.mock import MagicMock, patch
        import downloader  # noqa: E402

        dist_fake = MagicMock()
        dist_fake.metadata = {"Name": "bgutil-ytdlp-pot-provider"}
        with patch.object(
            downloader.importlib.metadata, "distributions", return_value=[dist_fake]
        ):
            self.assertEqual(
                downloader.detectar_provedor_pot_token(), "bgutil-ytdlp-pot-provider"
            )

        dist_outra = MagicMock()
        dist_outra.metadata = {"Name": "requests"}
        with patch.object(
            downloader.importlib.metadata, "distributions", return_value=[dist_outra]
        ):
            self.assertIsNone(downloader.detectar_provedor_pot_token())

    def test_converter_para_ae_prores_422_hq_mov(self):
        import queue
        import threading
        from types import SimpleNamespace
        from unittest.mock import MagicMock, patch
        import conversao  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            origem = pasta / "video.webm"
            origem.write_bytes(b"webm-fake")
            app = SimpleNamespace(
                itens=[{"link": "https://exemplo.com/v", "opcao": 3, "conteudo": "ambos"}],
                cancelado=False,
                pausado=False,
                _pausa_contador=0,
                _fila_lock=threading.Lock(),
                _ae_destinos_reservados=set(),
                mensagens=queue.Queue(),
                registrar=lambda _msg: None,
                adicionar_processo=lambda _p: None,
                remover_processo=lambda _p: None,
                encerrar_processo=lambda: None,
            )
            capturado = {}

            def fake_popen(cmd, **_kwargs):
                capturado["cmd"] = list(cmd)
                temp_path = Path(cmd[-1])
                temp_path.write_bytes(b"mov-prores-fake")
                import io
                proc = MagicMock()
                proc.stdout = io.StringIO("out_time_us=1000000\n")
                proc.wait.return_value = 0
                return proc

            with patch.object(
                conversao, "localizar_ferramenta", return_value="ffmpeg"
            ), patch.object(
                conversao,
                "sondar_midia",
                return_value={"video": "vp9", "audio": "opus", "pix_fmt": "yuv420p", "duracao": 2.0},
            ), patch.object(conversao.subprocess, "Popen", side_effect=fake_popen):
                final = conversao.converter_para_ae(app, 0, origem, 0)

            self.assertEqual(final, pasta / "video.mov")
            self.assertTrue(final.exists())
            self.assertFalse(origem.exists())
            cmd = capturado["cmd"]
            self.assertEqual(cmd[cmd.index("-c:v") + 1], "prores_ks")
            self.assertEqual(cmd[cmd.index("-profile:v") + 1], "1")
            self.assertEqual(cmd[cmd.index("-vendor") + 1], "apl0")
            self.assertEqual(cmd[cmd.index("-pix_fmt") + 1], "yuv422p10le")
            self.assertEqual(cmd[cmd.index("-c:a") + 1], "pcm_s24le")
            self.assertIn("0:v:0", cmd)
            self.assertIn("0:a?", cmd)
            self.assertNotIn("-movflags", cmd)
            self.assertNotIn("+faststart", cmd)
            self.assertNotIn("-vf", cmd)
            self.assertTrue(cmd[-1].endswith(".ae-temp.mov"))

    def test_converter_para_ae_pula_se_ja_prores_mov(self):
        import queue
        import threading
        from types import SimpleNamespace
        from unittest.mock import patch
        import conversao  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            origem = Path(tmp) / "pronto.mov"
            origem.write_bytes(b"mov-ok")
            app = SimpleNamespace(
                itens=[{"link": "https://exemplo.com/v", "opcao": 3, "conteudo": "ambos"}],
                cancelado=False,
                pausado=False,
                _pausa_contador=0,
                _fila_lock=threading.Lock(),
                _ae_destinos_reservados=set(),
                mensagens=queue.Queue(),
                registrar=lambda _msg: None,
            )
            with patch.object(
                conversao, "localizar_ferramenta", return_value="ffmpeg"
            ), patch.object(
                conversao,
                "sondar_midia",
                return_value={"video": "prores", "audio": "pcm_s24le", "pix_fmt": "yuv422p10le"},
            ), patch.object(conversao.subprocess, "Popen") as mock_popen:
                final = conversao.converter_para_ae(app, 0, origem, 0)
            self.assertEqual(final, origem)
            mock_popen.assert_not_called()

    def test_auth_browser_netscape_merge_preserva_outros_sites(self):
        from http.cookies import SimpleCookie
        import auth_browser  # noqa: E402

        ck = SimpleCookie()
        ck["SID"] = "valor_fake_teste"
        ck["SID"]["domain"] = ".youtube.com"
        ck["SID"]["path"] = "/"
        ck["SID"]["secure"] = True
        linhas = auth_browser.formatar_cookies_netscape([ck], "https://www.youtube.com/")
        self.assertEqual(len(linhas), 1)
        self.assertTrue(linhas[0].startswith(".youtube.com\tTRUE\t/\tTRUE\t"))

        with tempfile.TemporaryDirectory() as tmp:
            arq = Path(tmp) / "cookies.txt"
            arq.write_text(
                "# Netscape HTTP Cookie File\n.vimeo.com\tTRUE\t/\tTRUE\t9999999999\tvuid\tabc\n",
                encoding="utf-8",
            )
            total = auth_browser.mesclar_cookies_netscape(arq, linhas)
            self.assertEqual(total, 2)
            texto = arq.read_text(encoding="utf-8")
            self.assertIn(".vimeo.com", texto)
            self.assertIn(".youtube.com", texto)

    def test_mover_sem_sobrescrever_e_legenda_sidecar(self):
        import threading
        import downloader  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "Downloads"
            destino.mkdir()
            (destino / "Aula.mp4").write_bytes(b"existente")
            tmp_dir = destino / ".baixador_tmp" / "job1"
            tmp_dir.mkdir(parents=True)
            novo = tmp_dir / "Aula.mp4"
            novo.write_bytes(b"novo")
            leg = tmp_dir / "Aula.pt.srt"
            leg.write_text("1\n00:00:00,000 --> 00:00:01,000\nOi\n", encoding="utf-8")

            final = downloader.mover_sem_sobrescrever(
                novo, destino, lock=threading.Lock(), reservados=set()
            )
            self.assertEqual(final, destino / "Aula (2).mp4")
            self.assertEqual((destino / "Aula.mp4").read_bytes(), b"existente")
            self.assertEqual(final.read_bytes(), b"novo")
            self.assertTrue((destino / "Aula (2).pt.srt").is_file())

    def test_nome_limpo_sem_id_no_template_ytdlp(self):
        import downloader  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            cmd = downloader.montar_comando_ytdlp(
                {"link": "https://vimeo.com/221153933", "opcao": 3},
                Path(tmp),
            )
            tmpl = cmd[cmd.index("-o") + 1]
            self.assertEqual(tmpl, "%(title)s.%(ext)s")
            self.assertNotIn("%(id)s", tmpl)

            cmd_corte = downloader.montar_comando_ytdlp(
                {"link": "https://vimeo.com/221153933", "opcao": 4, "conteudo": "ambos", "trecho": ("01:00", "02:00")},
                Path(tmp),
            )
            tmpl_corte = cmd_corte[cmd_corte.index("-o") + 1]
            self.assertEqual(tmpl_corte, "%(title)s [0100-0200].%(ext)s")

    def test_audio_formatos_legendas_e_capa_embutida(self):
        import downloader  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            cmd_mp3 = downloader.montar_comando_ytdlp(
                {
                    "link": "https://youtu.be/abc",
                    "opcao": 2,
                    "audio_formato": "mp3",
                    "embutir_capa": True,
                },
                Path(tmp),
            )
            self.assertEqual(cmd_mp3[cmd_mp3.index("--audio-format") + 1], "mp3")
            self.assertIn("--audio-quality", cmd_mp3)
            self.assertIn("--embed-thumbnail", cmd_mp3)

            cmd_wav = downloader.montar_comando_ytdlp(
                {
                    "link": "https://youtu.be/abc",
                    "opcao": 2,
                    "audio_formato": "wav",
                    "embutir_capa": True,
                },
                Path(tmp),
            )
            self.assertEqual(cmd_wav[cmd_wav.index("--audio-format") + 1], "wav")
            self.assertNotIn("--embed-thumbnail", cmd_wav)

            cmd_vid = downloader.montar_comando_ytdlp(
                {
                    "link": "https://youtu.be/abc",
                    "opcao": 3,
                    "legendas": True,
                    "embutir_capa": True,
                },
                Path(tmp),
            )
            self.assertIn("--write-subs", cmd_vid)
            self.assertIn("--convert-subs", cmd_vid)
            self.assertIn("--embed-thumbnail", cmd_vid)

            cmd_prores = downloader.montar_comando_ytdlp(
                {
                    "link": "https://youtu.be/abc",
                    "opcao": 3,
                    "converter_ae": True,
                    "embutir_capa": True,
                },
                Path(tmp),
            )
            self.assertNotIn("--embed-thumbnail", cmd_prores)

    def test_serializar_novos_campos_e_normalizar_audio(self):
        self.assertEqual(utils.normalizar_formato_audio("MP3"), "mp3")
        self.assertEqual(utils.normalizar_formato_audio("ogg-invalido"), "wav")
        item = utils.serializar_item_fila(
            {
                "link": "https://youtu.be/abc",
                "audio_formato": "FLAC",
                "legendas": True,
                "embutir_capa": True,
            }
        )
        self.assertEqual(item["audio_formato"], "flac")
        self.assertTrue(item["legendas"])
        self.assertTrue(item["embutir_capa"])

    def test_detectar_status_login_youtube_vimeo_e_expirado(self):
        import time
        import auth_browser  # noqa: E402

        futuro = int(time.time()) + 86400
        passado = int(time.time()) - 86400
        with tempfile.TemporaryDirectory() as tmp:
            arq = Path(tmp) / "cookies.txt"
            self.assertEqual(
                auth_browser.detectar_status_login(arq),
                {"youtube": False, "vimeo": False},
            )
            arq.write_text(
                "# Netscape HTTP Cookie File\n"
                f"#HttpOnly_.youtube.com\tTRUE\t/\tTRUE\t{futuro}\tLOGIN_INFO\tfake_val\n"
                f".vimeo.com\tTRUE\t/\tTRUE\t{futuro}\tvimeo\tfake_vimeo\n"
                f".outro.com\tTRUE\t/\tTRUE\t{futuro}\tsession\tmantido\n",
                encoding="utf-8",
            )
            self.assertEqual(
                auth_browser.detectar_status_login(arq),
                {"youtube": True, "vimeo": True},
            )
            # Limpa apenas YouTube/Vimeo e mantém outro domínio
            self.assertTrue(auth_browser.remover_cookies_sites(arq))
            self.assertEqual(
                auth_browser.detectar_status_login(arq),
                {"youtube": False, "vimeo": False},
            )
            self.assertIn(".outro.com", arq.read_text(encoding="utf-8"))

            # Cookies expirados ou is_logged_in=0 devem retornar False
            arq.write_text(
                "# Netscape HTTP Cookie File\n"
                f".youtube.com\tTRUE\t/\tTRUE\t{passado}\tSID\tfake_exp\n"
                f".vimeo.com\tTRUE\t/\tTRUE\t{futuro}\tis_logged_in\t0\n",
                encoding="utf-8",
            )
            self.assertEqual(
                auth_browser.detectar_status_login(arq),
                {"youtube": False, "vimeo": False},
            )

    def test_auth_browser_ao_fechar_nao_consulta_webview(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        import auth_browser  # noqa: E402

        class EventoFake:
            def __init__(self):
                self.handlers = []

            def __iadd__(self, fn):
                self.handlers.append(fn)
                return self

        chamadas_closing = {"get_cookies": 0, "get_current_url": 0}
        em_closing = {"ativo": False}

        class JanelaFake:
            def __init__(self):
                self.events = SimpleNamespace(
                    loaded=EventoFake(),
                    closing=EventoFake(),
                    closed=EventoFake(),
                )

            def get_current_url(self):
                if em_closing["ativo"]:
                    chamadas_closing["get_current_url"] += 1
                return "https://www.youtube.com/"

            def get_cookies(self):
                if em_closing["ativo"]:
                    chamadas_closing["get_cookies"] += 1
                return [
                    {
                        "domain": ".youtube.com",
                        "path": "/",
                        "secure": True,
                        "expires": 9999999999,
                        "name": "SID",
                        "value": "fake_sid",
                    }
                ]

        janela_fake = JanelaFake()

        def fake_start(**_kwargs):
            for fn in janela_fake.events.closing.handlers:
                em_closing["ativo"] = True
                ok = fn()
                em_closing["ativo"] = False
                assert ok is True

        with tempfile.TemporaryDirectory() as tmp:
            pasta_sessao = Path(tmp) / "sessao"
            arq_cookie = Path(tmp) / "cookies.txt"
            webview_fake = SimpleNamespace(
                create_window=lambda *_a, **_kw: janela_fake,
                start=fake_start,
            )
            with patch.object(auth_browser, "TEM_WEBVIEW", True), patch.object(
                auth_browser, "webview", webview_fake
            ), patch.object(
                auth_browser, "PASTA_SESSAO_LOGIN", pasta_sessao
            ), patch.object(
                auth_browser, "ARQUIVO_COOKIE", arq_cookie
            ):
                cod = auth_browser.executar_janela_login(
                    "https://www.youtube.com/", finalizar_processo=False
                )
        self.assertEqual(chamadas_closing["get_cookies"], 0)
        self.assertEqual(chamadas_closing["get_current_url"], 0)
        self.assertIn(cod, (0, 1))

    def test_i18n_idiomas_principais_e_fallback(self):
        import i18n  # noqa: E402

        codigos = [cod for cod, _ in i18n.IDIOMAS]
        self.assertEqual(codigos, ["pt-BR", "en", "es", "fr", "de"])
        chaves_base = set(i18n.TRADUCOES["pt-BR"].keys())
        for cod in codigos:
            faltando = chaves_base - set(i18n.TRADUCOES[cod].keys())
            self.assertEqual(faltando, set(), f"Chaves faltando em {cod}: {faltando}")
        self.assertEqual(i18n.normalizar_idioma("en-US"), "en")
        self.assertEqual(i18n.normalizar_idioma("desconhecido"), "pt-BR")
        self.assertEqual(i18n.codigo_por_rotulo("Español"), "es")
        anterior = i18n.obter_idioma()
        try:
            i18n.definir_idioma("en")
            self.assertEqual(i18n.t("btn_logado"), "✓ Signed in")
            self.assertEqual(
                i18n.t("lbl_fila_titulo", n=2, itens=i18n.t("lbl_item_plur")),
                "Download queue (2 items)",
            )
            self.assertEqual(i18n.t("chave_inexistente_xyz"), "chave_inexistente_xyz")
        finally:
            i18n.definir_idioma(anterior)

    def test_obter_pasta_dados_fallback_appdata_se_somente_leitura(self):
        import os
        from unittest.mock import patch
        import config  # noqa: E402

        with tempfile.TemporaryDirectory() as tmp:
            pasta_ro = Path(tmp) / "ProgramFiles"
            pasta_ro.mkdir()
            pasta_appdata = Path(tmp) / "AppData"
            pasta_appdata.mkdir()
            with patch.object(sys, "frozen", True, create=True), patch.dict(
                os.environ, {"APPDATA": str(pasta_appdata)}
            ), patch.object(
                Path, "write_text", side_effect=PermissionError("read-only")
            ):
                achado = config.obter_pasta_dados(pasta_ro)
            self.assertEqual(achado, pasta_appdata / "Baixador")

    def test_detectar_status_login_todos_novos_sites(self):
        import time
        import auth_browser  # noqa: E402

        futuro = int(time.time()) + 86400
        with tempfile.TemporaryDirectory() as tmp:
            arq = Path(tmp) / "cookies.txt"
            arq.write_text(
                "# Netscape HTTP Cookie File\n"
                f".tiktok.com\tTRUE\t/\tTRUE\t{futuro}\tsid_guard\tabcdef12345\n"
                f".fake-tiktok.com\tTRUE\t/\tTRUE\t{futuro}\tsessionid\tfake_tt_long\n"
                f".instagram.com\tTRUE\t/\tTRUE\t{futuro}\tds_user_id\t0\n"
                f".instagram.com\tTRUE\t/\tTRUE\t{futuro}\tsessionid\tdeleted\n"
                f".x.com\tTRUE\t/\tTRUE\t{futuro}\tauth_token\t0\n",
                encoding="utf-8",
            )
            self.assertFalse(any(auth_browser.detectar_status_login_todos(arq).values()))

            arq.write_text(
                "# Netscape HTTP Cookie File\n"
                f".tiktok.com\tTRUE\t/\tTRUE\t{futuro}\tsessionid\tfake_tt_real\n"
                f".instagram.com\tTRUE\t/\tTRUE\t{futuro}\tds_user_id\t12345\n"
                f".x.com\tTRUE\t/\tTRUE\t{futuro}\tauth_token\tfake_x_token\n"
                f".exemplo.org\tTRUE\t/\tTRUE\t{futuro}\tpref\tmantido\n",
                encoding="utf-8",
            )
            status = auth_browser.detectar_status_login_todos(arq)
            self.assertTrue(status["tiktok"])
            self.assertTrue(status["instagram"])
            self.assertTrue(status["twitter"])
            self.assertFalse(status["youtube"])
            self.assertFalse(status["vimeo"])
            self.assertTrue(auth_browser.remover_cookies_sites(arq))
            status_pos = auth_browser.detectar_status_login_todos(arq)
            self.assertFalse(any(status_pos.values()))
            self.assertIn(".exemplo.org", arq.read_text(encoding="utf-8"))

    def test_cookie_origem_i18n_e_engrenagem(self):
        import types
        from unittest.mock import patch
        import i18n  # noqa: E402

        anterior = i18n.obter_idioma()
        try:
            i18n.definir_idioma("en")
            self.assertEqual(i18n.t("cookie_auto"), "Automatic (recommended)")
            self.assertEqual(i18n.t("menu_como_mexer"), "How to use")
            i18n.definir_idioma("fr")
            self.assertEqual(i18n.t("cookie_auto"), "Automatique (recommandé)")
            i18n.definir_idioma("de")
            self.assertEqual(i18n.t("cookie_auto"), "Automatisch (empfohlen)")
        finally:
            i18n.definir_idioma(anterior)

        try:
            import ui_tema  # noqa: E402
        except ImportError:
            tk_stub = types.ModuleType("tkinter")
            tk_stub.Canvas = object
            tk_stub.PhotoImage = object
            tk_stub.TclError = Exception
            tk_font = types.ModuleType("tkinter.font")
            tk_ttk = types.ModuleType("tkinter.ttk")
            tk_stub.font = tk_font
            tk_stub.ttk = tk_ttk
            with patch.dict(
                sys.modules,
                {"tkinter": tk_stub, "tkinter.font": tk_font, "tkinter.ttk": tk_ttk},
            ):
                import importlib
                sys.modules.pop("ui_tema", None)
                ui_tema = importlib.import_module("ui_tema")
                sys.modules.pop("ui_tema", None)

        pts0 = ui_tema.BotaoEngrenagem._pontos_engrenagem(17, 17, 8, 5, dentes=6, angulo_deg=0)
        pts30 = ui_tema.BotaoEngrenagem._pontos_engrenagem(17, 17, 8, 5, dentes=6, angulo_deg=30)
        self.assertEqual(len(pts0), 72)
        self.assertNotEqual(pts0, pts30)

        # Valida troca de paleta claro/escuro e presença dos ícones Lucide unificados
        anterior_tema = ui_tema.obter_tema_atual()
        try:
            ui_tema.aplicar_paleta("escuro")
            self.assertEqual(ui_tema.obter_tema_atual(), "escuro")
            self.assertEqual(ui_tema.PALETA["bg"], "#0d1117")
            ui_tema.aplicar_paleta("claro")
            self.assertEqual(ui_tema.obter_tema_atual(), "claro")
            self.assertEqual(ui_tema.PALETA["btn_sec"], "#f6f8fa")
        finally:
            ui_tema.aplicar_paleta(anterior_tema)
        for ico in (
            "history",
            "folder",
            "folder-open",
            "clipboard",
            "x",
            "plus",
            "file-text",
            "list-plus",
            "sliders-horizontal",
            "rotate-cw",
            "trash-2",
            "play",
            "pause",
            "square",
            "refresh-cw",
            "download",
        ):
            self.assertIn(ico, ui_tema._LUCIDE_ICONES)
            for sp in ui_tema._LUCIDE_ICONES[ico]:
                self.assertGreaterEqual(len(ui_tema._amostrar_subpath_svg(sp)), 2)

    def test_verificar_ytdlp_desatualizado_e_erro_site(self):
        import io
        import json
        from unittest.mock import patch
        import downloader  # noqa: E402
        from utils import erro_provavel_site_ou_ytdlp  # noqa: E402

        self.assertTrue(downloader.comparar_versao_ytdlp("2025.12.01", "2026.01.15"))
        self.assertTrue(downloader.comparar_versao_ytdlp("2026.01.15", "2026.01.15.235900"))
        self.assertFalse(downloader.comparar_versao_ytdlp("2026.01.15", "2026.01.15"))
        self.assertFalse(downloader.comparar_versao_ytdlp("2026.02.01", "2026.01.15"))
        self.assertFalse(downloader.comparar_versao_ytdlp(None, "2026.01.15"))

        class _FakeResp(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

        payload = json.dumps({"tag_name": "2026.05.20"}).encode("utf-8")
        with patch.object(
            downloader, "obter_versao_ytdlp", return_value="2026.01.10"
        ), patch.object(
            downloader.urllib.request, "urlopen", return_value=_FakeResp(payload)
        ):
            res = downloader.verificar_ytdlp_desatualizado()
        self.assertTrue(res["desatualizado"])
        self.assertEqual(res["local"], "2026.01.10")
        self.assertEqual(res["remota"], "2026.05.20")
        self.assertIsNone(res["erro"])

        with patch.object(
            downloader, "obter_versao_ytdlp", return_value="2026.05.20"
        ), patch.object(
            downloader.urllib.request, "urlopen", return_value=_FakeResp(payload)
        ):
            res_ok = downloader.verificar_ytdlp_desatualizado()
        self.assertFalse(res_ok["desatualizado"])

        with patch.object(
            downloader, "obter_versao_ytdlp", return_value="2026.01.10"
        ), patch.object(
            downloader.urllib.request, "urlopen", side_effect=OSError("offline")
        ):
            res_off = downloader.verificar_ytdlp_desatualizado()
        self.assertFalse(res_off["desatualizado"])
        self.assertIn("offline", res_off["erro"])

        self.assertTrue(erro_provavel_site_ou_ytdlp("ERROR: Unable to extract player response"))
        self.assertTrue(erro_provavel_site_ou_ytdlp("HTTP Error 403: Forbidden"))
        self.assertTrue(erro_provavel_site_ou_ytdlp("Requested format is not available"))
        self.assertFalse(erro_provavel_site_ou_ytdlp("ffmpeg não foi encontrado"))
        self.assertFalse(erro_provavel_site_ou_ytdlp("yt-dlp não foi encontrado"))

    def test_verificar_e_baixar_atualizacao_app(self):
        import hashlib
        import io
        import json
        import queue
        from types import SimpleNamespace
        from unittest.mock import patch
        import config  # noqa: E402
        import downloader  # noqa: E402

        self.assertEqual(config.VERSAO_APP, "1.0.7")
        self.assertTrue(downloader.comparar_versao_app("1.0.7", "v1.0.8"))
        self.assertTrue(downloader.comparar_versao_app("1.0.7", "v1.0.10"))
        self.assertTrue(downloader.comparar_versao_app("1.0.7", "1.1.0"))
        self.assertFalse(downloader.comparar_versao_app("1.0.7", "v1.0.7"))
        self.assertFalse(downloader.comparar_versao_app("1.0.8", "v1.0.7"))
        self.assertFalse(downloader.comparar_versao_app("invalida", "v1.0.8"))
        self.assertFalse(downloader.comparar_versao_app("1.0.7", ""))

        class _FakeResp(io.BytesIO):
            def __init__(self, data, headers=None):
                super().__init__(data)
                self.headers = headers or {"Content-Length": str(len(data))}

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

        conteudo_exe = b"MZfake-installer-bytes" * 16
        sha_valido = hashlib.sha256(conteudo_exe).hexdigest()
        url_dl_ok = f"{config.PREFIXO_DOWNLOAD_APP}v1.0.8/Baixador_Setup.exe"
        payload = json.dumps(
            {
                "tag_name": "v1.0.8",
                "html_url": "https://github.com/absolute7cris/baixador/releases/tag/v1.0.8",
                "draft": False,
                "prerelease": False,
                "assets": [
                    {
                        "name": "Baixador_Setup.exe",
                        "browser_download_url": url_dl_ok,
                        "size": len(conteudo_exe),
                        "digest": f"sha256:{sha_valido}",
                    }
                ],
            }
        ).encode("utf-8")

        with patch.object(
            downloader.urllib.request, "urlopen", return_value=_FakeResp(payload)
        ):
            info = downloader.verificar_atualizacao_app(versao_local="1.0.7")
        self.assertTrue(info["disponivel"])
        self.assertEqual(info["remota"], "1.0.8")
        self.assertEqual(info["url_instalador"], url_dl_ok)
        self.assertEqual(info["sha256"], sha_valido)

        # Versão igual não deve avisar
        with patch.object(
            downloader.urllib.request, "urlopen", return_value=_FakeResp(payload)
        ):
            self.assertFalse(
                downloader.verificar_atualizacao_app(versao_local="1.0.8")["disponivel"]
            )

        # Draft e prerelease são ignorados
        for flag in ("draft", "prerelease"):
            p_flag = json.dumps({"tag_name": "v1.0.9", flag: True, "assets": []}).encode("utf-8")
            with patch.object(
                downloader.urllib.request, "urlopen", return_value=_FakeResp(p_flag)
            ):
                self.assertFalse(
                    downloader.verificar_atualizacao_app(versao_local="1.0.7")["disponivel"]
                )

        # URL de instalador fora da allowlist do GitHub deve ser rejeitada
        p_mal = json.dumps(
            {
                "tag_name": "v1.0.9",
                "html_url": "https://evil.example/fake",
                "assets": [
                    {
                        "name": "Baixador_Setup.exe",
                        "browser_download_url": "https://evil.example/Baixador_Setup.exe",
                        "size": 100,
                    }
                ],
            }
        ).encode("utf-8")
        with patch.object(
            downloader.urllib.request, "urlopen", return_value=_FakeResp(p_mal)
        ):
            info_mal = downloader.verificar_atualizacao_app(versao_local="1.0.7")
        self.assertEqual(info_mal["url_instalador"], "")
        self.assertEqual(info_mal["url_pagina"], config.URL_APP_RELEASES_PAGE)

        # Offline não explode
        with patch.object(
            downloader.urllib.request, "urlopen", side_effect=OSError("sem rede")
        ):
            info_off = downloader.verificar_atualizacao_app(versao_local="1.0.7")
        self.assertFalse(info_off["disponivel"])
        self.assertIn("sem rede", info_off["erro"])

        # Download com SHA-256 válido
        with tempfile.TemporaryDirectory() as tmp:
            app_ok = SimpleNamespace(_fechando=False, mensagens=queue.Queue())
            with patch.object(
                downloader.urllib.request,
                "urlopen",
                return_value=_FakeResp(conteudo_exe),
            ):
                destino = downloader.baixar_instalador_app(
                    app_ok, info, pasta_destino=Path(tmp)
                )
            self.assertIsNotNone(destino)
            self.assertTrue(destino.exists())
            self.assertEqual(destino.read_bytes(), conteudo_exe)
            evs = []
            while not app_ok.mensagens.empty():
                evs.append(app_ok.mensagens.get())
            self.assertIn(("app_update_progresso", 100), evs)
            self.assertTrue(any(t == "app_update_pronto" for t, _ in evs))

            # Download com SHA-256 inválido deve apagar o .part e emitir erro
            app_err = SimpleNamespace(_fechando=False, mensagens=queue.Queue())
            info_bad = dict(info, sha256="0" * 64)
            with patch.object(
                downloader.urllib.request,
                "urlopen",
                return_value=_FakeResp(conteudo_exe),
            ):
                res_bad = downloader.baixar_instalador_app(
                    app_err, info_bad, pasta_destino=Path(tmp) / "bad"
                )
            self.assertIsNone(res_bad)
            pasta_bad = Path(tmp) / "bad"
            self.assertEqual(list(pasta_bad.glob("*")), [])
            evs_err = []
            while not app_err.mensagens.empty():
                evs_err.append(app_err.mensagens.get())
            self.assertTrue(any(t == "app_update_erro" for t, _ in evs_err))


if __name__ == "__main__":
    unittest.main()
