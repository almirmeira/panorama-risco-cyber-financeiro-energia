"""Servidor de login de ponta a ponta, numa porta efêmera. Rodar em dashboard/:
python3 -m unittest discover -s auth -t . -v"""

import contextlib
import http.client
import io
import json
import os
import re
import tempfile
import threading
import time
import unittest
import urllib.parse

from auth import lote
from auth import nucleo as n
from auth import planilha
from auth import servidor as srv

SESSAO = srv.COOKIE_SESSAO
CSRF_LOGIN = srv.COOKIE_LOGIN


def setUpModule():
    n.ITERACOES = 1000
    srv.log = lambda msg: None


class Base(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.servidor = srv.criar_servidor("127.0.0.1", 0, d.name)
        t = threading.Thread(target=self.servidor.serve_forever, daemon=True)
        t.start()
        self.addCleanup(self.servidor.server_close)
        self.addCleanup(self.servidor.shutdown)
        self.porta = self.servidor.server_address[1]
        self.arm = self.servidor.armazem
        self.arm.criar("adm", "Admin", "admin", "senha do admin 1", trocar_senha=False)
        self.arm.criar("con", "Consultor", "consultor", "senha do consultor", trocar_senha=False)
        self.arm.criar("vis", "Visitante", "visitante", "senha do visitante", trocar_senha=True)

    # -- cliente mínimo ----------------------------------------------------
    def req(self, metodo, caminho, cookies=None, form=None, cabecalhos=None, corpo=None):
        c = http.client.HTTPConnection("127.0.0.1", self.porta, timeout=10)
        h = dict(cabecalhos or {})
        if cookies:
            h["Cookie"] = "; ".join(f"{k}={v}" for k, v in cookies.items())
        if form is not None:
            corpo = urllib.parse.urlencode(form).encode()
            h["Content-Type"] = "application/x-www-form-urlencoded"
        c.request(metodo, caminho, body=corpo, headers=h)
        r = c.getresponse()
        texto = r.read().decode("utf-8", "replace")
        definidos = {}
        for k, v in r.getheaders():
            if k.lower() == "set-cookie":
                nome, _, resto = v.partition("=")
                definidos[nome] = resto.split(";", 1)[0]
                definidos[nome + "#attrs"] = v
        c.close()
        return r.status, dict((k.lower(), v) for k, v in r.getheaders()), texto, definidos

    def entrar(self, usuario, senha, volta="/"):
        _, _, html, ck = self.req("GET", "/login")
        csrf = re.search(r'name="csrf" value="([^"]+)"', html).group(1)
        self.assertEqual(ck[CSRF_LOGIN], csrf)
        return self.req("POST", "/login", cookies={CSRF_LOGIN: csrf},
                        form={"usuario": usuario, "senha": senha, "csrf": csrf, "volta": volta})

    def sessao(self, usuario, senha):
        status, h, _, ck = self.entrar(usuario, senha)
        self.assertEqual(status, 303, h)
        return {SESSAO: ck[SESSAO]}

    def verificar(self, cookies, uri="/"):
        return self.req("GET", "/verificar", cookies=cookies, cabecalhos={"X-Original-URI": uri})[0]

    def csrf(self, cookies):
        return json.loads(self.req("GET", "/api/sessao", cookies=cookies)[2])["csrf"]


class SemSessao(Base):
    def test_verificar_recusa(self):
        self.assertEqual(self.verificar(None), 401)
        self.assertEqual(self.verificar({SESSAO: "lixo.lixo"}), 401)

    def test_redireciona_para_o_login_guardando_o_destino(self):
        s, h, _, _ = self.req("GET", "/redirecionar-login", cabecalhos={"X-Original-URI": "/x?a=1&b=2"})
        self.assertEqual(s, 302)
        self.assertEqual(h["location"], "/login?volta=%2Fx%3Fa%3D1%26b%3D2")

    def test_destino_externo_vira_raiz(self):
        s, h, _, _ = self.req("GET", "/redirecionar-login", cabecalhos={"X-Original-URI": "//evil.com"})
        self.assertEqual(h["location"], "/login?volta=%2F")

    def test_api_sessao_401(self):
        self.assertEqual(self.req("GET", "/api/sessao")[0], 401)

    def test_cabecalhos_de_seguranca(self):
        _, h, html, ck = self.req("GET", "/login")
        self.assertIn("frame-ancestors 'none'", h["content-security-policy"])
        self.assertIn("no-store", h["cache-control"])
        self.assertEqual(h["x-content-type-options"], "nosniff")
        for atributo in ("Secure", "HttpOnly", "SameSite=Lax", "Path=/"):
            self.assertIn(atributo, ck[CSRF_LOGIN + "#attrs"])

    def test_logo_na_tela_de_login(self):
        self.assertIn('src="/marca/cecyber-claro.png" alt="CECyber"', self.req("GET", "/login")[2])

    def test_rota_desconhecida(self):
        self.assertEqual(self.req("GET", "/qualquer")[0], 404)

    def test_corpo_grande_demais(self):
        s = self.req("POST", "/login", corpo=b"x" * 70_000,
                     cabecalhos={"Content-Type": "application/x-www-form-urlencoded"})[0]
        self.assertEqual(s, 413)


class Login(Base):
    def test_sem_csrf_ou_csrf_trocado(self):
        s = self.req("POST", "/login", form={"usuario": "con", "senha": "senha do consultor"})[0]
        self.assertEqual(s, 400)
        s = self.req("POST", "/login", cookies={CSRF_LOGIN: "a" * 40},
                     form={"usuario": "con", "senha": "senha do consultor", "csrf": "b" * 40})[0]
        self.assertEqual(s, 400)

    def test_senha_errada_e_usuario_inexistente_dao_a_mesma_resposta(self):
        s1, _, h1, ck1 = self.entrar("con", "senha errada aqui")
        s2, _, h2, ck2 = self.entrar("ninguem", "senha errada aqui")
        self.assertEqual((s1, s2), (401, 401))
        self.assertIn("Usuário ou senha inválidos", h1)
        self.assertIn("Usuário ou senha inválidos", h2)
        self.assertNotIn(SESSAO, ck1)
        self.assertNotIn(SESSAO, ck2)

    def test_bloqueio_apos_falhas(self):
        for _ in range(srv.MAX_FALHAS_USUARIO):
            self.entrar("con", "senha errada aqui")
        s, _, html, ck = self.entrar("con", "senha do consultor")
        self.assertEqual(s, 429)
        self.assertIn("Muitas tentativas", html)
        self.assertNotIn(SESSAO, ck)

    def test_entra_e_volta_ao_destino(self):
        s, h, _, ck = self.entrar("con", "senha do consultor", volta="/?aba=fontes")
        self.assertEqual((s, h["location"]), (303, "/?aba=fontes"))
        for atributo in ("Secure", "HttpOnly", "SameSite=Lax", "Path=/", "Max-Age="):
            self.assertIn(atributo, ck[SESSAO + "#attrs"])
        self.assertIsNotNone(self.arm.obter("con")["ultimoAcesso"])

    def test_volta_externa_e_ignorada(self):
        _, h, _, _ = self.entrar("con", "senha do consultor", volta="https://evil.com")
        self.assertEqual(h["location"], "/")

    def test_desativado_nao_entra(self):
        self.arm.definir_ativo("con", False)
        self.assertEqual(self.entrar("con", "senha do consultor")[0], 401)

    def test_ja_logado_vai_direto(self):
        ck = self.sessao("con", "senha do consultor")
        s, h, _, _ = self.req("GET", "/login?volta=/x", cookies=ck)
        self.assertEqual((s, h["location"]), (302, "/x"))


class Endurecimento(Base):
    """Achados da revisão de segurança de 2026-12-11."""

    def test_rajada_em_paralelo_nao_fura_o_limite(self):
        _, _, html, ck = self.req("GET", "/login")
        csrf = re.search(r'name="csrf" value="([^"]+)"', html).group(1)
        resultados = []

        def tentar():
            try:
                resultados.append(self.req("POST", "/login", cookies={CSRF_LOGIN: csrf},
                                           form={"usuario": "con", "senha": "errada errada", "csrf": csrf})[0])
            except OSError as e:          # conexão recusada também é resultado
                resultados.append(f"erro: {e}")
        ts = [threading.Thread(target=tentar) for _ in range(30)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        avaliadas = sum(1 for r in resultados if r == 401)
        self.assertLessEqual(avaliadas, srv.MAX_FALHAS_USUARIO)
        self.assertEqual(len(resultados), 30)
        self.assertEqual([r for r in resultados if isinstance(r, str)], [], "conexões recusadas sob rajada")

    def test_rajada_de_verificacoes_como_uma_pagina_carregando(self):
        ck = self.sessao("con", "senha do consultor")
        resultados = []

        def verificar():
            try:
                resultados.append(self.verificar(ck, "/assets/x.js"))
            except OSError as e:
                resultados.append(f"erro: {e}")
        ts = [threading.Thread(target=verificar) for _ in range(80)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        self.assertEqual(resultados, [200] * 80)

    def test_outro_ip_nao_tranca_o_usuario(self):
        for _ in range(srv.MAX_FALHAS_USUARIO + 1):
            self.entrar_de("203.0.113.9", "con", "senha errada aqui")
        self.assertEqual(self.entrar_de("198.51.100.7", "con", "senha do consultor")[0], 303)

    def entrar_de(self, ip, usuario, senha):
        _, _, html, _ = self.req("GET", "/login")
        csrf = re.search(r'name="csrf" value="([^"]+)"', html).group(1)
        return self.req("POST", "/login", cookies={CSRF_LOGIN: csrf}, cabecalhos={"X-Real-IP": ip},
                        form={"usuario": usuario, "senha": senha, "csrf": csrf})

    def test_cookie_com_espaco_nao_troca_a_sessao(self):
        vis = self.arm
        vis.definir_senha("vis", "senha do visitante 2")
        cv = self.sessao("vis", "senha do visitante 2")[SESSAO]
        cc = self.sessao("con", "senha do consultor")[SESSAO]
        h = {"Cookie": f"{SESSAO}={cv}; tema=x {SESSAO}={cc}", "X-Original-URI": "/data/x.json"}
        self.assertEqual(self.req("GET", "/verificar", cabecalhos=h)[0], 403)

    def test_cookie_com_aspas_de_outro_sistema_nao_derruba_a_sessao(self):
        cc = self.sessao("con", "senha do consultor")[SESSAO]
        h = {"Cookie": f'prefs={{"tema":"escuro"}}; {SESSAO}={cc}', "X-Original-URI": "/"}
        self.assertEqual(self.req("GET", "/verificar", cabecalhos=h)[0], 200)

    def test_conta_limita_tentativas_da_senha_atual(self):
        ck = self.sessao("con", "senha do consultor")
        csrf = self.csrf(ck)
        for _ in range(srv.MAX_FALHAS_USUARIO):
            self.req("POST", "/conta", cookies=ck, form={"csrf": csrf, "atual": "chute chute",
                                                         "nova": "outra senha bem boa", "confirmacao": "outra senha bem boa"})
        s = self.req("POST", "/conta", cookies=ck, form={"csrf": csrf, "atual": "senha do consultor",
                                                         "nova": "outra senha bem boa", "confirmacao": "outra senha bem boa"})[0]
        self.assertEqual(s, 429)

    def test_sair_invalida_o_cookie_no_servidor(self):
        ck = self.sessao("con", "senha do consultor")
        self.req("POST", "/sair", cookies=ck, form={"csrf": self.csrf(ck)})
        self.assertEqual(self.verificar(ck), 401)

    def test_volta_e_csrf_fora_do_ascii_nao_derrubam(self):
        self.assertEqual(n.caminho_volta_seguro("/%E3%80%82"), "/")
        self.assertEqual(n.caminho_volta_seguro("/ação"), "/")
        s = self.req("POST", "/login", cookies={CSRF_LOGIN: "abc"},
                     form={"usuario": "con", "senha": "x", "csrf": "ção"})[0]
        self.assertEqual(s, 400)


class Perfis(Base):
    def test_consultor(self):
        ck = self.sessao("con", "senha do consultor")
        self.assertEqual(self.verificar(ck, "/"), 200)
        self.assertEqual(self.verificar(ck, "/data/threat-live.json?t=1"), 200)
        self.assertEqual(self.req("GET", "/admin", cookies=ck)[0], 403)
        dados = json.loads(self.req("GET", "/api/sessao", cookies=ck)[2])
        self.assertEqual((dados["usuario"], dados["perfil"]), ("con", "consultor"))

    def test_visitante_troca_a_senha_e_nao_ve_dados_ao_vivo(self):
        s, h, _, ck = self.entrar("vis", "senha do visitante")
        self.assertEqual((s, h["location"]), (303, "/conta"))
        ck = {SESSAO: ck[SESSAO]}
        # Com a troca pendente, o painel continua fechado.
        self.assertEqual(self.verificar(ck), 401)
        self.assertEqual(self.req("GET", "/redirecionar-login", cookies=ck,
                                  cabecalhos={"X-Original-URI": "/"})[1]["location"], "/conta")
        self.assertEqual(self.req("GET", "/api/sessao", cookies=ck)[0], 401)

        _, _, html, _ = self.req("GET", "/conta", cookies=ck)
        csrf = re.search(r'name="csrf" value="([^"]+)"', html).group(1)
        ruim = self.req("POST", "/conta", cookies=ck, form={
            "csrf": csrf, "atual": "senha do visitante", "nova": "curta", "confirmacao": "curta"})
        self.assertEqual(ruim[0], 400)
        s, h, _, novo = self.req("POST", "/conta", cookies=ck, form={
            "csrf": csrf, "atual": "senha do visitante",
            "nova": "outra senha bem boa", "confirmacao": "outra senha bem boa"})
        self.assertEqual((s, h["location"]), (303, "/"))
        novo = {SESSAO: novo[SESSAO]}
        self.assertEqual(self.verificar(ck), 401)            # cookie antigo morreu
        self.assertEqual(self.verificar(novo, "/"), 200)
        self.assertEqual(self.verificar(novo, "/data/threat-live.json"), 403)
        self.assertEqual(self.verificar(novo, "//data/threat-live.json"), 403)
        self.assertEqual(self.verificar(novo, "/%64ata/threat-live.json"), 403)

    def test_conta_exige_senha_atual(self):
        ck = self.sessao("con", "senha do consultor")
        s = self.req("POST", "/conta", cookies=ck, form={
            "csrf": self.csrf(ck), "atual": "nao e esta", "nova": "outra senha bem boa",
            "confirmacao": "outra senha bem boa"})[0]
        self.assertEqual(s, 400)
        self.assertTrue(n.conferir_senha("senha do consultor", self.arm.obter("con")["hash"]))

    def test_sair(self):
        ck = self.sessao("con", "senha do consultor")
        self.assertEqual(self.req("POST", "/sair", cookies=ck, form={"csrf": "x"})[0], 400)
        s, h, _, novo = self.req("POST", "/sair", cookies=ck, form={"csrf": self.csrf(ck)})
        self.assertEqual((s, h["location"]), (303, "/login"))
        self.assertIn("Max-Age=0", novo[SESSAO + "#attrs"])

    def test_token_tecnico_do_deploy(self):
        tok = n.emitir_token_tecnico(self.servidor.segredo)
        self.assertEqual(self.verificar({SESSAO: tok}, "/"), 200)
        # Serve para conferir o painel, não para abrir telas de conta.
        self.assertIn(self.req("GET", "/admin", cookies={SESSAO: tok})[0], (302, 403))
        self.assertEqual(self.req("GET", "/conta", cookies={SESSAO: tok})[0], 302)


class ComAdmin(Base):
    def setUp(self):
        super().setUp()
        self.ck = self.sessao("adm", "senha do admin 1")
        self.token = self.csrf(self.ck)

    def acao(self, **form):
        return self.req("POST", "/admin", cookies=self.ck, form={"csrf": self.token, **form})


class Admin(ComAdmin):

    def test_lista(self):
        s, _, html, _ = self.req("GET", "/admin", cookies=self.ck)
        self.assertEqual(s, 200)
        for u in ("adm", "con", "vis"):
            self.assertIn(f"<strong>{u}</strong>", html)

    def test_sem_csrf(self):
        s = self.req("POST", "/admin", cookies=self.ck, form={"acao": "criar", "usuario": "x1", "perfil": "admin"})[0]
        self.assertEqual(s, 400)
        self.assertIsNone(self.arm.obter("x1"))

    def test_cria_com_senha_temporaria_que_funciona(self):
        s, _, html, _ = self.acao(acao="criar", usuario="maria", nome="Maria <b>", perfil="consultor")
        self.assertEqual(s, 200)
        senha = re.search(r'<code class="senha">([^<]+)</code>', html).group(1)
        self.assertNotIn("<b>", html.split("<tbody>")[1])          # nome escapado
        self.assertEqual(self.entrar("maria", senha)[1]["location"], "/conta")

    def test_usuario_invalido(self):
        s, _, html, _ = self.acao(acao="criar", usuario="Maria Silva", nome="", perfil="consultor")
        self.assertEqual(s, 400)
        self.assertIn("Usuário inválido", html)

    def test_desativar_derruba_a_sessao(self):
        outro = self.sessao("con", "senha do consultor")
        self.acao(acao="desativar", usuario="con")
        self.assertEqual(self.verificar(outro), 401)
        self.acao(acao="reativar", usuario="con")
        self.assertTrue(self.arm.obter("con")["ativo"])

    def test_perfil_vale_na_hora(self):
        outro = self.sessao("con", "senha do consultor")
        self.acao(acao="perfil", usuario="con", perfil="visitante")
        self.assertEqual(self.arm.obter("con")["perfil"], "visitante")
        self.assertEqual(self.verificar(outro), 401)       # sessão antiga encerrada

    def test_redefinir_senha(self):
        _, _, html, _ = self.acao(acao="senha", usuario="con")
        senha = re.search(r'<code class="senha">([^<]+)</code>', html).group(1)
        self.assertEqual(self.entrar("con", "senha do consultor")[0], 401)
        self.assertEqual(self.entrar("con", senha)[1]["location"], "/conta")

    def test_nao_mexe_na_propria_conta(self):
        s = self.acao(acao="desativar", usuario="adm")[0]
        self.assertEqual(s, 400)
        self.assertTrue(self.arm.obter("adm")["ativo"])

    def test_acao_desconhecida(self):
        self.assertEqual(self.acao(acao="apagar-tudo", usuario="con")[0], 400)


def multipart(campos, arquivos):
    limite = "----limite" + "x" * 12
    partes = []
    for k, v in campos.items():
        partes.append(f'--{limite}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    for k, (nome, dados) in arquivos.items():
        partes.append(f'--{limite}\r\nContent-Disposition: form-data; name="{k}"; filename="{nome}"\r\n'
                      f'Content-Type: application/octet-stream\r\n\r\n'.encode() + dados + b"\r\n")
    partes.append(f"--{limite}--\r\n".encode())
    return b"".join(partes), {"Content-Type": f"multipart/form-data; boundary={limite}"}


class CriarConta(ComAdmin):
    def enviar(self, dados, cookies=None, csrf=None):
        corpo, h = multipart({"csrf": self.token if csrf is None else csrf}, {"planilha": ("lista.xlsx", dados)})
        return self.req("POST", "/admin/lote", cookies=cookies or self.ck, corpo=corpo, cabecalhos=h)

    def planilha(self, *linhas):
        return planilha.escrever_xlsx([("Visitantes", {"linhas": [list(lote.CABECALHOS), *linhas]})])

    def test_tela_tem_criar_conta_individual_e_em_lote(self):
        html = self.req("GET", "/admin", cookies=self.ck)[2]
        self.assertIn('id="criar-conta"', html)
        self.assertIn('href="/admin/modelo"', html)
        self.assertIn('action="/admin/lote" enctype="multipart/form-data"', html)
        self.assertIn('<option value="visitante" selected>', html)
        self.assertIn('name="email"', html)

    def test_individual_com_email(self):
        s, _, html, _ = self.acao(acao="criar", usuario="ana", nome="Ana Lima", email=" Ana@X.com ", perfil="visitante")
        self.assertEqual(s, 200)
        self.assertEqual(self.arm.obter("ana")["email"], "ana@x.com")
        self.assertIn('<span class="email">ana@x.com</span>', html)
        s, _, html, _ = self.acao(acao="criar", usuario="bia", nome="Bia", email="bia@", perfil="visitante")
        self.assertEqual(s, 400)
        self.assertIsNone(self.arm.obter("bia"))

    def test_modelo(self):
        s, h, _, _ = self.req("GET", "/admin/modelo", cookies=self.ck)
        self.assertEqual(s, 200)
        self.assertEqual(h["content-type"], planilha.TIPO_XLSX)
        self.assertIn('attachment; filename="modelo-cadastro-visitantes.xlsx"', h["content-disposition"])
        self.assertIn("no-store", h["cache-control"])

    def test_so_admin(self):
        self.assertEqual(self.req("GET", "/admin/modelo")[0], 302)
        con = self.sessao("con", "senha do consultor")
        self.assertEqual(self.req("GET", "/admin/modelo", cookies=con)[0], 403)
        self.assertEqual(self.enviar(self.planilha(["x1", "X"]), cookies=con)[0], 403)
        self.assertIsNone(self.arm.obter("x1"))

    def test_sem_csrf(self):
        self.assertEqual(self.enviar(self.planilha(["x1", "X"]), csrf="errado")[0], 400)
        self.assertIsNone(self.arm.obter("x1"))

    def test_lote_cria_visitantes_e_entrega_credenciais_uma_vez(self):
        s, _, html, _ = self.enviar(self.planilha(["Ana.Lima", "Ana Lima", "ana@x.com"], ["bia", "Bia <b>", ""]))
        self.assertEqual(s, 200, html)
        self.assertIn("2 contas de visitante criadas", html)
        for u in ("ana.lima", "bia"):
            self.assertEqual(self.arm.obter(u)["perfil"], "visitante")
            self.assertTrue(self.arm.obter(u)["trocarSenha"])
        self.assertNotIn("Bia <b>", html)
        senha = re.search(r"<td>ana\.lima</td>.*?<code>([^<]+)</code>", html).group(1)
        self.assertEqual(self.entrar("ana.lima", senha)[1]["location"], "/conta")

        link = re.search(r'href="(/admin/credenciais\?c=[^"]+)"', html).group(1)
        outro = self.arm
        outro.criar("adm2", "Outro admin", "admin", "senha do admin 2", trocar_senha=False)
        self.assertEqual(self.req("GET", link, cookies=self.sessao("adm2", "senha do admin 2"))[0], 410)
        s, h, _, _ = self.req("GET", link, cookies=self.ck)
        self.assertEqual((s, h["content-type"]), (200, planilha.TIPO_XLSX))
        self.assertIn("credenciais-visitantes-", h["content-disposition"])
        self.assertEqual(self.req("GET", link, cookies=self.ck)[0], 410)      # só uma vez

    def test_conteudo_da_planilha_de_credenciais(self):
        _, _, html, _ = self.enviar(self.planilha(["ana", "Ana", "ana@x.com"]))
        senha = re.search(r"<code>([^<]+)</code>", html).group(1)
        link = re.search(r'href="(/admin/credenciais\?c=[^"]+)"', html).group(1)
        c = http.client.HTTPConnection("127.0.0.1", self.porta, timeout=10)
        c.request("GET", link, headers={"Cookie": f"{SESSAO}={self.ck[SESSAO]}"})
        dados = c.getresponse().read()
        c.close()
        self.assertEqual(planilha.ler_primeira_aba(dados)[1][1][:4], ["ana", "Ana", "ana@x.com", senha])

    def test_lote_com_problema_nao_cria_nada(self):
        s, _, html, _ = self.enviar(self.planilha(["boa", "Boa"], ["con", "Já existe"], ["Má Linha", "X"]))
        self.assertEqual(s, 400)
        self.assertIn("Nenhuma conta foi criada", html)
        self.assertIn("Linha 3: o usuário “con” já existe", html)
        self.assertIn("Linha 4:", html)
        self.assertIsNone(self.arm.obter("boa"))
        self.assertEqual(self.arm.obter("con")["perfil"], "consultor")

    def test_arquivo_que_nao_e_planilha(self):
        s, _, html, _ = self.enviar(b"usuario;nome\nana;Ana")
        self.assertEqual(s, 400)
        self.assertIn("não é uma planilha .xlsx", html)

    def test_sem_arquivo(self):
        corpo, h = multipart({"csrf": self.token}, {})
        s, _, html, _ = self.req("POST", "/admin/lote", cookies=self.ck, corpo=corpo, cabecalhos=h)
        self.assertEqual(s, 400)
        self.assertIn("Escolha a planilha", html)

    def test_corpo_grande_demais(self):
        # Declara mais de 1 MB sem enviar tudo: o servidor recusa pelo cabeçalho, sem
        # ler o corpo (enviar o megabyte inteiro corre contra o fechamento: broken pipe).
        corpo, h = multipart({"csrf": self.token}, {"planilha": ("x.xlsx", b"x" * 100)})
        h["Content-Length"] = str(srv.LOTE_CORPO_MAXIMO + 1)
        s, _, html, _ = self.req("POST", "/admin/lote", cookies=self.ck, corpo=corpo, cabecalhos=h)
        self.assertEqual(s, 413)
        self.assertIn("passa de 1 MB", html)

    def test_head_nao_gasta_o_link_unico(self):
        _, _, html, _ = self.enviar(self.planilha(["ana", "Ana", ""]))
        link = re.search(r'href="(/admin/credenciais\?c=[^"]+)"', html).group(1)
        self.assertEqual(self.req("HEAD", link, cookies=self.ck)[0], 405)
        self.assertEqual(self.req("GET", link, cookies=self.ck)[0], 200)

    def test_credenciais_vencidas_saem_da_memoria(self):
        self.servidor.guardar_credenciais("adm", b"x", "a.xlsx", agora=0)
        self.servidor.retirar_credenciais("adm", "outro")
        self.assertEqual(self.servidor.credenciais, {})

    def test_multipart_hostil_responde_rapido(self):
        lim = "abc"
        muitas = (f"--{lim}\r\nContent-Disposition: form-data; name=\"x\"\r\n\r\n\r\n" * 15_000
                  + f"--{lim}--\r\n").encode()
        parenteses = (f'--{lim}\r\nContent-Disposition: form-data; name="csrf"; a={"(" * 5000}\r\n\r\n'
                      f'{self.token}\r\n--{lim}--\r\n').encode()
        cabecalho = f'--{lim}\r\nContent-Disposition: form-data; name="x"; {"a=b; " * 60000}\r\n\r\nv\r\n--{lim}--\r\n'
        for corpo in (muitas, parenteses, cabecalho.encode()[:srv.LOTE_CORPO_MAXIMO]):
            t = time.time()
            s = self.req("POST", "/admin/lote", cookies=self.ck, corpo=corpo,
                         cabecalhos={"Content-Type": f"multipart/form-data; boundary={lim}"})[0]
            self.assertEqual(s, 400)
            self.assertLess(time.time() - t, 1)

    def test_lote_ilegivel_vira_400_e_nao_derruba(self):
        corrompido = self.planilha(["ana", "Ana"]).replace(b"PK\x01\x02", b"PK\x09\x09", 1)
        s, _, html, _ = self.enviar(corrompido)
        self.assertEqual(s, 400)
        self.assertEqual(self.enviar(self.planilha(["bia", "Bia"]))[0], 200)

    def test_nao_e_multipart(self):
        s = self.req("POST", "/admin/lote", cookies=self.ck, form={"csrf": self.token})[0]
        self.assertEqual(s, 400)


class CLI(unittest.TestCase):
    def test_criar_usuario_e_token(self):
        with tempfile.TemporaryDirectory() as d:
            with contextlib.redirect_stdout(io.StringIO()):
                senha = srv.cli(["--dados", d, "criar-usuario", "ana", "--perfil", "admin", "--nome", "Ana"])
                tok = srv.cli(["--dados", d, "token-tecnico"])
            arm = n.Armazem(os.path.join(d, "usuarios.json"))
            self.assertTrue(n.conferir_senha(senha, arm.obter("ana")["hash"]))
            segredo = n.carregar_segredo(os.path.join(d, "segredo"))
            self.assertEqual(n.resolver_sessao(segredo, arm, tok)["perfil"], "consultor")


if __name__ == "__main__":
    unittest.main()
