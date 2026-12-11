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
import unittest
import urllib.parse

from auth import nucleo as n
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


class Admin(Base):
    def setUp(self):
        super().setUp()
        self.ck = self.sessao("adm", "senha do admin 1")
        self.token = self.csrf(self.ck)

    def acao(self, **form):
        return self.req("POST", "/admin", cookies=self.ck, form={"csrf": self.token, **form})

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
