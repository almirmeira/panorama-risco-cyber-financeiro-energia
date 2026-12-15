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
import re
import secrets
import sys
import time
import urllib.parse
from html import escape
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import lote
from . import nucleo as n
from . import paginas
from . import planilha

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
# Cadastro em lote: o .xlsx de 100 linhas tem ~10 KB; 1 MB é folga, e é o
# client_max_body_size do nginx nessa rota. Hashes em 2 threads (a VM tem 2 CPUs):
# medido na VM 41 em 2026-12-15, 0,54 s por senha, 100 senhas em ~30 s.
LOTE_CORPO_MAXIMO = 1024 * 1024
LOTE_PARALELOS = 2
# Planilha de credenciais: fica na memória, baixa uma vez, só pelo admin que criou.
CREDENCIAIS_VALIDADE_S = 15 * 60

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
        self.lote = threading.Lock()                 # um lote por vez
        self.credenciais = {}                        # id -> (admin, expira, bytes, nome do arquivo)
        self.credenciais_trava = threading.Lock()
        super().__init__(endereco, Handler)

    def _purgar_credenciais(self, agora):
        for k in [k for k, v in self.credenciais.items() if v[1] < agora]:
            del self.credenciais[k]

    def guardar_credenciais(self, admin, conteudo, nome_arquivo, agora=None):
        agora = time.time() if agora is None else agora
        ident = secrets.token_urlsafe(24)
        with self.credenciais_trava:
            self._purgar_credenciais(agora)
            self.credenciais[ident] = (admin, agora + CREDENCIAIS_VALIDADE_S, conteudo, nome_arquivo)
        return ident

    def retirar_credenciais(self, admin, ident, agora=None):
        """Entrega uma vez; outro admin, link vencido ou já usado -> None."""
        agora = time.time() if agora is None else agora
        with self.credenciais_trava:
            self._purgar_credenciais(agora)
            item = self.credenciais.get(ident or "")
            if not item or item[0] != admin:
                return None
            del self.credenciais[ident]
        return None if item[1] < agora else item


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

    _LIMITE = re.compile(r'boundary="?([0-9A-Za-z\'()+_,./:=?-]{1,70})"?', re.I)
    MAX_PARTES = 8
    MAX_CABECALHO_PARTE = 2048

    def _multipart(self, maximo):
        """Corpo multipart/form-data -> (campos, arquivos) ou None (resposta já enviada).
        arquivos: {nome do campo: (nome do arquivo, bytes)}.

        Leitura própria e com tetos (até 8 partes, cabeçalho de parte até 2 KB):
        o email.parser da stdlib gastava 11 a 16 s de CPU com 900 KB de partes
        vazias ou parâmetros repetidos, e estourava a pilha com parênteses
        aninhados (revisão de 2026-12-15)."""
        tipo = self.headers.get("Content-Type", "")
        try:
            tamanho = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            tamanho = -1
        if tamanho < 0 or tamanho > maximo:
            self.close_connection = True
            self._responder(413, paginas.envio_grande_demais())
            return None
        corpo = self.rfile.read(tamanho)
        limite = self._LIMITE.search(tipo) if tipo.lower().startswith("multipart/form-data") else None
        if not limite:
            self._responder(400, paginas.erro_formulario())
            return None
        delimitador = b"--" + limite.group(1).encode("ascii")
        pedacos = corpo.split(b"\r\n" + delimitador)
        # O primeiro delimitador não tem CRLF antes; o que vem antes dele é preâmbulo.
        if not pedacos[0].startswith(delimitador) or len(pedacos) > self.MAX_PARTES + 1:
            self._responder(400, paginas.erro_formulario())
            return None
        pedacos[0] = pedacos[0][len(delimitador):]
        campos, arquivos = {}, {}
        for pedaco in pedacos:
            if pedaco.startswith(b"--"):
                break                                   # delimitador final
            cab, sep, dados = pedaco.partition(b"\r\n\r\n")
            if not sep or len(cab) > self.MAX_CABECALHO_PARTE or not cab.startswith(b"\r\n"):
                self._responder(400, paginas.erro_formulario())
                return None
            disposicao = ""
            for linha in cab.decode("utf-8", "replace").split("\r\n"):
                nome_cab, _, valor = linha.partition(":")
                if nome_cab.strip().lower() == "content-disposition":
                    disposicao = valor
            nome = re.search(r'(?:^|;)\s*name="([^"]{1,64})"', disposicao)
            arquivo = re.search(r'(?:^|;)\s*filename="([^"]{0,255})"', disposicao)
            if not nome or nome.group(1) in campos or nome.group(1) in arquivos:
                continue
            if arquivo:
                arquivos[nome.group(1)] = (arquivo.group(1), dados)
            else:
                campos[nome.group(1)] = dados.decode("utf-8", "replace")
        return campos, arquivos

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
            "/admin/modelo": self.get_admin_modelo,
            "/admin/credenciais": self.get_admin_credenciais,
            "/api/sessao": self.get_api_sessao,
        }.get(caminho)
        if not rota:
            return self._responder(404, "Não encontrado.", "text/plain; charset=utf-8")
        rota(urllib.parse.parse_qs(consulta))

    def do_POST(self):
        if self.path.partition("?")[0] == "/admin/lote":
            return self.post_admin_lote()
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
                arm.criar(alvo, form.get("nome", ""), form.get("perfil", ""), senha,
                          email=form.get("email", ""))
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

    # -- cadastro em lote ---------------------------------------------------
    def _baixar(self, conteudo, nome_arquivo):
        self._responder(200, conteudo, planilha.TIPO_XLSX, cabecalhos=[
            ("Content-Disposition", f'attachment; filename="{nome_arquivo}"')])

    def get_admin_modelo(self, _q):
        if self._exigir_admin():
            self._baixar(lote.modelo(), "modelo-cadastro-visitantes.xlsx")

    def get_admin_credenciais(self, q):
        sessao = self._exigir_admin()
        if not sessao:
            return
        if self.command == "HEAD":
            # HEAD de antivírus ou gerenciador de download não pode gastar o link único.
            return self._responder(405, cabecalhos=[("Allow", "GET")])
        item = self.s.retirar_credenciais(sessao["usuario"], (q.get("c") or [""])[0])
        if not item:
            return self._tela_admin(sessao, 410, ("erro", "Este link de credenciais já foi usado ou venceu "
                                                          "(vale uma vez, por 15 minutos). As senhas não ficam "
                                                          "guardadas: use “Redefinir senha” para gerar novas."))
        log(f"admin {sessao['usuario']!r}: baixou a planilha de credenciais {item[3]}")
        self._baixar(item[2], item[3])

    def post_admin_lote(self):
        sessao = self._exigir_admin()
        if not sessao:
            self.close_connection = True       # corpo não lido
            return
        recebido = self._multipart(LOTE_CORPO_MAXIMO)
        if recebido is None:
            return
        campos, arquivos = recebido
        if not self._csrf_ok(campos):
            return self._responder(400, paginas.erro_formulario())
        _, dados = arquivos.get("planilha", ("", b""))
        if not dados:
            return self._tela_admin(sessao, 400, ("erro", "Escolha a planilha .xlsx preenchida antes de enviar."))
        if not self.s.lote.acquire(blocking=False):
            return self._tela_admin(sessao, 429, ("erro", "Outro cadastro em lote está em andamento. "
                                                          "Aguarde alguns segundos e envie de novo."))
        try:
            try:
                contas, erros = lote.analisar(dados, self.s.armazem.listar())
            except Exception as e:  # noqa: BLE001 — defeito inesperado do arquivo não pode virar 502
                log(f"admin {sessao['usuario']!r}: lote ilegível ({type(e).__name__})")
                contas, erros = [], ["Não consegui ler a planilha. Baixe o modelo de novo, preencha e envie."]
            if erros:
                log(f"admin {sessao['usuario']!r}: lote recusado ({len(erros)} problema(s))")
                return self._tela_admin(sessao, 400, paginas.lote_recusado(erros))
            for c in contas:
                c["senha"] = n.gerar_senha_temporaria()
            try:
                self.s.armazem.criar_varios(contas, "visitante", paralelos=LOTE_PARALELOS)
            except n.ErroUsuario as e:
                return self._tela_admin(sessao, 400, paginas.lote_recusado([str(e)]))
        finally:
            self.s.lote.release()
        nome_arquivo = time.strftime("credenciais-visitantes-%Y%m%d-%H%M.xlsx", time.gmtime())
        ident = self.s.guardar_credenciais(sessao["usuario"], lote.credenciais(contas), nome_arquivo)
        log(f"admin {sessao['usuario']!r}: lote criou {len(contas)} visitante(s): "
            + ", ".join(c["usuario"] for c in contas))
        self._tela_admin(sessao, 200, paginas.lote_criado(contas, "/admin/credenciais?c=" + ident))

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
