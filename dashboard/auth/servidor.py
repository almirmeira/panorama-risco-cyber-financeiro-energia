"""Serviço de login do painel (atrás do nginx, só em 127.0.0.1).

O nginx pergunta a este serviço, a cada requisição do painel, se a sessão vale
(`auth_request /verificar`). O painel em si continua estático; este serviço só
decide quem entra e o que cada perfil pode abrir, e serve as telas de login,
minha conta e administração.

Uso:
    python3 -m auth servir [--porta 8090]
    python3 -m auth criar-usuario USUARIO --perfil admin|consultor|visitante [--nome "Nome"]
    python3 -m auth listar
    python3 -m auth token-tecnico          # sessão de 2 min para o smoke test do deploy
Todos aceitam --dados DIR (padrão /var/lib/panorama-auth).
"""

import argparse
import json
import os
import secrets
import sys
import time
import urllib.parse
from html import escape
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import nucleo as n
from . import paginas

DADOS_PADRAO = "/var/lib/panorama-auth"
# __Host-: o navegador só aceita o cookie com Secure, Path=/ e sem Domain, o que
# impede um subdomínio de cecyber.com de plantar ou sobrescrever a sessão.
COOKIE_SESSAO = "__Host-panorama_sessao"
COOKIE_LOGIN = "__Host-panorama_login"
CORPO_MAXIMO = 16 * 1024
MAX_FALHAS_USUARIO = 5
MAX_FALHAS_IP = 20
JANELA_S = BLOQUEIO_S = 15 * 60
# PBKDF2 custa ~0,3 s de CPU; sem teto, uma rajada enfileira dezenas e o login
# de quem é legítimo leva quase um minuto.
PBKDF2_SIMULTANEOS = 4

CSP = ("default-src 'none'; style-src 'unsafe-inline'; img-src 'self'; form-action 'self'; "
       "frame-ancestors 'none'; base-uri 'none'")


def log(msg):
    print(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} | {msg}", file=sys.stderr, flush=True)


class Servidor(ThreadingHTTPServer):
    daemon_threads = True
    # Fila de conexões do listen(). O padrão do socketserver é 5, e cada página
    # do painel dispara dezenas de /verificar em paralelo (um por arquivo):
    # com 5, conexões eram recusadas sob rajada (achado por teste intermitente).
    request_queue_size = 128

    def __init__(self, endereco, dados):
        self.armazem = n.Armazem(os.path.join(dados, "usuarios.json"))
        self.segredo = n.carregar_segredo(os.path.join(dados, "segredo"))
        self.por_usuario = n.Limitador(MAX_FALHAS_USUARIO, JANELA_S, BLOQUEIO_S)
        self.por_ip = n.Limitador(MAX_FALHAS_IP, JANELA_S, BLOQUEIO_S)
        self.por_conta = n.Limitador(MAX_FALHAS_USUARIO, JANELA_S, BLOQUEIO_S)
        self.pbkdf2 = threading.BoundedSemaphore(PBKDF2_SIMULTANEOS)
        super().__init__(endereco, Handler)


def criar_servidor(host, porta, dados):
    return Servidor((host, porta), dados)


class Handler(BaseHTTPRequestHandler):
    server_version = "panorama-auth"
    sys_version = ""

    def log_message(self, *args):   # o /verificar roda a cada asset; o log útil é o de login
        pass

    # -- utilidades ---------------------------------------------------------
    @property
    def s(self):
        return self.server

    def _cookies(self):
        """Leitura simples, separando só por ';'. O SimpleCookie do Python trata
        espaço como separador e para de ler ao ver aspas: um cookie de outro
        sistema de *.cecyber.com com o valor "x __Host-panorama_sessao=<outro>"
        trocava a sessão, e um JSON entre aspas derrubava todas. Vale a primeira
        ocorrência de cada nome."""
        d = {}
        for parte in ";".join(self.headers.get_all("Cookie") or []).split(";"):
            nome, sep, valor = parte.strip().partition("=")
            if sep and nome not in d:
                d[nome] = valor.strip()
        return d

    def _token(self):
        return self._cookies().get(COOKIE_SESSAO)

    def _sessao(self):
        return n.resolver_sessao(self.s.segredo, self.s.armazem, self._token())

    def _ip(self):
        return self.headers.get("X-Real-IP") or self.client_address[0]

    def _cookie(self, nome, valor, max_age):
        return (f"{nome}={valor}; Path=/; Max-Age={max_age}; Secure; HttpOnly; SameSite=Lax")

    def _responder(self, status, corpo=b"", tipo="text/html; charset=utf-8", cabecalhos=(), cookies=()):
        if isinstance(corpo, str):
            corpo = corpo.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        for k, v in cabecalhos:
            self.send_header(k, v)
        for c in cookies:
            self.send_header("Set-Cookie", c)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(corpo)

    def _redirecionar(self, destino, status=302, cookies=()):
        self._responder(status, cabecalhos=[("Location", destino)], cookies=cookies)

    def _formulario(self):
        try:
            tamanho = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            tamanho = -1
        if tamanho < 0 or tamanho > CORPO_MAXIMO:
            self.close_connection = True
            self._responder(413, "Formulário grande demais.", "text/plain; charset=utf-8")
            return None
        bruto = self.rfile.read(tamanho).decode("utf-8", "replace")
        return {k: v[0] for k, v in urllib.parse.parse_qs(bruto, keep_blank_values=True).items()}

    def _csrf_ok(self, form):
        return n.csrf_confere(self.s.segredo, self._token(), form.get("csrf", ""))

    # -- roteamento ---------------------------------------------------------
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        caminho, _, consulta = self.path.partition("?")
        rota = {
            "/verificar": self.get_verificar,
            "/redirecionar-login": self.get_redirecionar,
            "/login": self.get_login,
            "/conta": self.get_conta,
            "/admin": self.get_admin,
            "/api/sessao": self.get_api_sessao,
        }.get(caminho)
        if not rota:
            return self._responder(404, "Não encontrado.", "text/plain; charset=utf-8")
        rota(urllib.parse.parse_qs(consulta))

    def do_POST(self):
        rota = {"/login": self.post_login, "/sair": self.post_sair,
                "/conta": self.post_conta, "/admin": self.post_admin}.get(self.path.partition("?")[0])
        if not rota:
            return self._responder(404, "Não encontrado.", "text/plain; charset=utf-8")
        form = self._formulario()
        if form is not None:
            rota(form)

    # -- nginx --------------------------------------------------------------
    def get_verificar(self, _q):
        """auth_request: 200 entra, 401 sem sessão, 403 perfil sem acesso."""
        sessao = self._sessao()
        if not sessao or sessao["trocarSenha"]:
            return self._responder(401)
        if not n.autorizar(sessao["perfil"], self.headers.get("X-Original-URI", "/")):
            return self._responder(403)
        self._responder(200, cabecalhos=[("X-Panorama-Usuario", sessao["usuario"])])

    def get_redirecionar(self, _q):
        sessao = self._sessao()
        if sessao and sessao["trocarSenha"]:
            return self._redirecionar("/conta")
        volta = n.caminho_volta_seguro(self.headers.get("X-Original-URI", "/"))
        self._redirecionar("/login?volta=" + urllib.parse.quote(volta, safe=""))

    # -- login --------------------------------------------------------------
    def _tela_login(self, status, volta, usuario="", msg=None):
        csrf = secrets.token_urlsafe(30)
        self._responder(status, paginas.login(csrf, volta, usuario, msg),
                        cookies=[self._cookie(COOKIE_LOGIN, csrf, 3600)])

    def get_login(self, q):
        volta = n.caminho_volta_seguro((q.get("volta") or ["/"])[0])
        sessao = self._sessao()
        if sessao:
            return self._redirecionar("/conta" if sessao["trocarSenha"] else volta)
        self._tela_login(200, volta)

    def post_login(self, form):
        volta = n.caminho_volta_seguro(form.get("volta"))
        esperado = self._cookies().get(COOKIE_LOGIN, "")
        if not esperado or not n.iguais(esperado, form.get("csrf", "")):
            return self._responder(400, paginas.erro_formulario())

        usuario = form.get("usuario", "").strip().lower()[:64]
        senha = form.get("senha", "")
        # Chave por usuário E origem: só por usuário, qualquer um na internet
        # trancava o admin para sempre com 5 tentativas a cada 15 min.
        chave_u, chave_ip = f"u:{usuario}|{self._ip()}", f"ip:{self._ip()}"
        espera = self.s.por_ip.tentar(chave_ip) or self.s.por_usuario.tentar(chave_u)
        if espera:
            log(f"login BLOQUEADO usuario={usuario!r} ip={self._ip()}")
            minutos = max(1, round(espera / 60))
            return self._tela_login(429, volta, usuario, ("erro", f"Muitas tentativas. Tente de novo em {minutos} min."))
        if not self.s.pbkdf2.acquire(blocking=False):
            return self._tela_login(429, volta, usuario, ("erro", "Servidor ocupado. Tente de novo em instantes."))
        try:
            u = self.s.armazem.obter(usuario)
            if u and u["ativo"]:
                ok = n.conferir_senha(senha, u["hash"])
            else:
                n.gastar_tempo_como_se_conferisse(senha)
                ok = False
        finally:
            self.s.pbkdf2.release()
        if not ok:
            log(f"login FALHOU usuario={usuario!r} ip={self._ip()}")
            return self._tela_login(401, volta, usuario, ("erro", "Usuário ou senha inválidos."))

        self.s.por_usuario.limpar(chave_u)
        self.s.por_ip.devolver(chave_ip)
        self.s.armazem.registrar_acesso(usuario)
        log(f"login ok usuario={usuario!r} perfil={u['perfil']} ip={self._ip()}")
        token = n.emitir_token(self.s.segredo, usuario, u["geracao"])
        self._redirecionar("/conta" if u["trocarSenha"] else volta, 303, cookies=[
            self._cookie(COOKIE_SESSAO, token, n.DURACAO_SESSAO),
            self._cookie(COOKIE_LOGIN, "", 0)])

    def post_sair(self, form):
        if not self._csrf_ok(form):
            return self._responder(400, paginas.erro_formulario())
        sessao = self._sessao()
        if sessao and not sessao.get("tecnico"):
            # Apagar só o cookie do navegador deixaria uma cópia dele valendo
            # por até 7 dias. Encerra as sessões da pessoa no servidor.
            self.s.armazem.encerrar_sessoes(sessao["usuario"])
            log(f"saiu usuario={sessao['usuario']!r}")
        self._redirecionar("/login", 303, cookies=[self._cookie(COOKIE_SESSAO, "", 0)])

    # -- minha conta --------------------------------------------------------
    def _exigir_sessao(self, volta):
        sessao = self._sessao()
        if not sessao or sessao.get("tecnico"):
            self._redirecionar("/login?volta=" + urllib.parse.quote(volta, safe=""))
            return None
        return sessao

    def get_conta(self, _q):
        sessao = self._exigir_sessao("/conta")
        if sessao:
            self._responder(200, paginas.conta(sessao, n.csrf_da_sessao(self.s.segredo, self._token())))

    def post_conta(self, form):
        sessao = self._exigir_sessao("/conta")
        if not sessao:
            return
        if not self._csrf_ok(form):
            return self._responder(400, paginas.erro_formulario())
        csrf = n.csrf_da_sessao(self.s.segredo, self._token())

        def recusar(texto):
            self._responder(400, paginas.conta(sessao, csrf, ("erro", texto)))

        usuario = sessao["usuario"]
        atual, nova = form.get("atual", ""), form.get("nova", "")
        # Quem copiou um cookie não pode usar esta tela para adivinhar a senha.
        chave = f"conta:{usuario}"
        if self.s.por_conta.tentar(chave):
            log(f"troca de senha BLOQUEADA usuario={usuario!r} ip={self._ip()}")
            return self._responder(429, paginas.conta(sessao, csrf, ("erro", "Muitas tentativas. Tente de novo mais tarde.")))
        if not n.conferir_senha(atual, self.s.armazem.obter(usuario)["hash"]):
            log(f"troca de senha recusada (senha atual errada) usuario={usuario!r}")
            return recusar("A senha atual não confere.")
        self.s.por_conta.limpar(chave)
        if nova != form.get("confirmacao", ""):
            return recusar("A senha nova e a repetição não são iguais.")
        if nova == atual:
            return recusar("A senha nova precisa ser diferente da atual.")
        problema = n.validar_nova_senha(nova, usuario)
        if problema:
            return recusar(problema)
        self.s.armazem.definir_senha(usuario, nova)
        log(f"senha trocada usuario={usuario!r}")
        token = n.emitir_token(self.s.segredo, usuario, self.s.armazem.obter(usuario)["geracao"])
        self._redirecionar("/", 303, cookies=[self._cookie(COOKIE_SESSAO, token, n.DURACAO_SESSAO)])

    # -- administração ------------------------------------------------------
    def _exigir_admin(self):
        sessao = self._exigir_sessao("/admin")
        if not sessao:
            return None
        if sessao["trocarSenha"]:
            self._redirecionar("/conta")
            return None
        if sessao["perfil"] != "admin":
            self._responder(403, paginas.proibido())
            return None
        return sessao

    def _tela_admin(self, sessao, status=200, msg=None):
        csrf = n.csrf_da_sessao(self.s.segredo, self._token())
        self._responder(status, paginas.admin(sessao, csrf, self.s.armazem.listar(), msg))

    def get_admin(self, _q):
        sessao = self._exigir_admin()
        if sessao:
            self._tela_admin(sessao)

    def post_admin(self, form):
        sessao = self._exigir_admin()
        if not sessao:
            return
        if not self._csrf_ok(form):
            return self._responder(400, paginas.erro_formulario())
        acao = form.get("acao", "")
        alvo = form.get("usuario", "").strip().lower()
        arm = self.s.armazem
        try:
            if acao != "criar" and alvo == sessao["usuario"]:
                raise n.ErroUsuario("Para a sua própria conta, use “Minha conta”.")
            if acao == "criar":
                senha = n.gerar_senha_temporaria()
                arm.criar(alvo, form.get("nome", ""), form.get("perfil", ""), senha)
                msg = paginas.senha_gerada(alvo, senha, "Usuário criado.")
            elif acao == "senha":
                senha = n.gerar_senha_temporaria()
                arm.definir_senha(alvo, senha, trocar_senha=True)
                msg = paginas.senha_gerada(alvo, senha, "Senha redefinida e sessões encerradas.")
            elif acao == "perfil":
                arm.definir_perfil(alvo, form.get("perfil", ""))
                msg = ("ok", f"Perfil de {alvo} alterado para {n.ROTULO_PERFIL[form['perfil']]}; "
                             "as sessões abertas foram encerradas.")
            elif acao in ("desativar", "reativar"):
                arm.definir_ativo(alvo, acao == "reativar")
                msg = ("ok", f"Usuário {alvo} {'reativado' if acao == 'reativar' else 'desativado'}.")
            elif acao == "sessoes":
                arm.encerrar_sessoes(alvo)
                msg = ("ok", f"Sessões de {alvo} encerradas.")
            else:
                raise n.ErroUsuario("Ação desconhecida.")
        except n.ErroUsuario as e:
            return self._tela_admin(sessao, 400, ("erro", escape(str(e))))
        log(f"admin {sessao['usuario']!r}: {acao} {alvo!r}")
        self._tela_admin(sessao, 200, msg)

    # -- painel -------------------------------------------------------------
    def get_api_sessao(self, _q):
        sessao = self._sessao()
        if not sessao or sessao["trocarSenha"]:
            return self._responder(401, b'{"erro":"sem sessao"}', "application/json")
        corpo = {
            "usuario": sessao["usuario"], "nome": sessao["nome"], "perfil": sessao["perfil"],
            "rotuloPerfil": n.ROTULO_PERFIL[sessao["perfil"]],
            "csrf": n.csrf_da_sessao(self.s.segredo, self._token()),
        }
        self._responder(200, json.dumps(corpo, ensure_ascii=False), "application/json; charset=utf-8")


# --------------------------------------------------------------------------
# Linha de comando
# --------------------------------------------------------------------------

def cli(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m auth")
    ap.add_argument("--dados", default=DADOS_PADRAO)
    sub = ap.add_subparsers(dest="comando", required=True)
    p = sub.add_parser("servir")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--porta", type=int, default=8090)
    p = sub.add_parser("criar-usuario")
    p.add_argument("usuario")
    p.add_argument("--perfil", required=True, choices=n.PERFIS)
    p.add_argument("--nome", default="")
    sub.add_parser("listar")
    sub.add_parser("token-tecnico")
    a = ap.parse_args(argv)

    if a.comando == "servir":
        servidor = criar_servidor(a.host, a.porta, a.dados)
        log(f"panorama-auth ouvindo em {a.host}:{a.porta}, dados em {a.dados}")
        servidor.serve_forever()
        return None
    if a.comando == "criar-usuario":
        senha = n.gerar_senha_temporaria()
        n.Armazem(os.path.join(a.dados, "usuarios.json")).criar(a.usuario, a.nome, a.perfil, senha)
        print(senha)
        return senha
    if a.comando == "listar":
        for u in n.Armazem(os.path.join(a.dados, "usuarios.json")).listar():
            print(f"{u['usuario']:<20} {u['perfil']:<10} {'ativo' if u['ativo'] else 'desativado':<11} "
                  f"último acesso: {u.get('ultimoAcesso') or 'nunca'}")
        return None
    token = n.emitir_token_tecnico(n.carregar_segredo(os.path.join(a.dados, "segredo")))
    print(token)
    return token
