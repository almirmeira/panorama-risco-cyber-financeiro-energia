"""Núcleo do login do painel: senha, sessão, perfis e cadastro.

Tudo aqui é lógica pura (sem HTTP) para ser testável sem rede. Só biblioteca
padrão, como o resto do lado servidor do projeto.
"""

import base64
import contextlib
import fcntl
import hashlib
import hmac
import json
import os
import posixpath
import re
import secrets
import tempfile
import threading
import time
import unicodedata
import urllib.parse

PERFIS = ("admin", "consultor", "visitante")
ROTULO_PERFIL = {"admin": "Administrador", "consultor": "Consultor", "visitante": "Visitante"}

# Perfis que leem a camada operacional (/data/threat-live.json). O visitante
# fica de fora: ela traz indicadores de ataque e empresas brasileiras nomeadas
# como vítimas reivindicadas. A síntese estratégica vai para todos.
PERFIS_DADOS_AO_VIVO = ("admin", "consultor")

ITERACOES = 600_000            # OWASP 2023 para PBKDF2-HMAC-SHA256
SENHA_MINIMA = 12
DURACAO_SESSAO = 7 * 24 * 3600
DURACAO_TECNICO = 120          # token do smoke test do deploy
TECNICO_MAXIMO = 300
USUARIO_VALIDO = re.compile(r"^[a-z0-9][a-z0-9._-]{1,31}$")
EMAIL_VALIDO = re.compile(r"^[^@\s<>\"',;]+@[^@\s<>\"',;]+\.[^@\s<>\"',;]{2,}$")
EMAIL_MAXIMO = 120
NOME_MAXIMO = 80


class ErroUsuario(ValueError):
    """Erro com mensagem que pode ir para a tela."""


# --------------------------------------------------------------------------
# Senha
# --------------------------------------------------------------------------

def gerar_hash(senha):
    sal = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", senha.encode(), sal, ITERACOES)
    return f"pbkdf2_sha256${ITERACOES}${_b64(sal)}${_b64(dk)}"


def conferir_senha(senha, guardado):
    try:
        algoritmo, iteracoes, sal, dk = guardado.split("$")
        if algoritmo != "pbkdf2_sha256":
            return False
        calculado = hashlib.pbkdf2_hmac("sha256", senha.encode(), _d64(sal), int(iteracoes))
        return hmac.compare_digest(calculado, _d64(dk))
    except (AttributeError, ValueError, TypeError):
        return False


# Hash de uma senha qualquer, para gastar o mesmo tempo quando o usuário não
# existe. Sem isso, a demora da resposta diria quais logins são válidos.
_HASH_FICTICIO = None


def gastar_tempo_como_se_conferisse(senha):
    global _HASH_FICTICIO
    if _HASH_FICTICIO is None:
        _HASH_FICTICIO = gerar_hash(secrets.token_hex(8))
    conferir_senha(senha, _HASH_FICTICIO)


def validar_nova_senha(senha, usuario):
    if len(senha) < SENHA_MINIMA:
        return f"A senha precisa ter pelo menos {SENHA_MINIMA} caracteres."
    if usuario and usuario.lower() in senha.lower():
        return "A senha não pode conter o nome de usuário."
    return None


def gerar_senha_temporaria():
    # Sem caracteres que se confundem ao ditar ou copiar (0/O, 1/l/I).
    alfabeto = "abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    blocos = ["".join(secrets.choice(alfabeto) for _ in range(5)) for _ in range(4)]
    return "-".join(blocos)


# --------------------------------------------------------------------------
# Token de sessão (cookie assinado)
# --------------------------------------------------------------------------

def _b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def _d64(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _assinar(segredo, corpo):
    return _b64(hmac.new(segredo, corpo.encode(), hashlib.sha256).digest())


def _emitir(segredo, carga):
    corpo = _b64(json.dumps(carga, separators=(",", ":"), sort_keys=True).encode())
    return f"{corpo}.{_assinar(segredo, corpo)}"


def emitir_token(segredo, usuario, geracao, agora=None, duracao=DURACAO_SESSAO):
    agora = int(time.time() if agora is None else agora)
    return _emitir(segredo, {"u": usuario, "g": geracao, "exp": agora + duracao})


def emitir_token_tecnico(segredo, agora=None):
    """Sessão de 2 minutos para o smoke test do deploy conferir o painel servido."""
    agora = int(time.time() if agora is None else agora)
    return _emitir(segredo, {"t": 1, "iat": agora, "exp": agora + DURACAO_TECNICO})


def ler_token(segredo, token, agora=None):
    agora = time.time() if agora is None else agora
    try:
        corpo, assinatura = token.split(".")
        if not hmac.compare_digest(assinatura, _assinar(segredo, corpo)):
            return None
        carga = json.loads(_d64(corpo))
    except (AttributeError, ValueError, TypeError):
        return None
    if not isinstance(carga, dict) or not isinstance(carga.get("exp"), int) or carga["exp"] < agora:
        return None
    return carga


def csrf_da_sessao(segredo, token):
    return hmac.new(segredo, b"csrf|" + token.encode(), hashlib.sha256).hexdigest()[:40]


def iguais(a, b):
    """Comparação em tempo constante que não explode com texto fora do ASCII
    (hmac.compare_digest lança TypeError com str não-ASCII)."""
    return hmac.compare_digest((a or "").encode("utf-8"), (b or "").encode("utf-8"))


def csrf_confere(segredo, token, recebido):
    return bool(token and recebido) and iguais(csrf_da_sessao(segredo, token), recebido)


def resolver_sessao(segredo, armazem, token, agora=None):
    """Cookie -> sessão válida ({usuario, nome, perfil, trocarSenha}) ou None.

    O cookie só diz QUEM é; o perfil e a situação vêm sempre do cadastro, então
    mudar perfil, desativar ou trocar a senha vale na próxima requisição.
    """
    carga = ler_token(segredo, token, agora) if token else None
    if not carga:
        return None
    if carga.get("t") == 1:
        if carga["exp"] - carga.get("iat", 0) > TECNICO_MAXIMO:
            return None
        return {"usuario": "_tecnico", "nome": "Verificação do deploy", "perfil": "consultor",
                "trocarSenha": False, "tecnico": True}
    u = armazem.obter(carga.get("u", ""))
    if not u or not u["ativo"] or u["geracao"] != carga.get("g"):
        return None
    return {"usuario": carga["u"], "nome": u["nome"], "perfil": u["perfil"],
            "trocarSenha": u["trocarSenha"]}


# --------------------------------------------------------------------------
# Autorização por caminho
# --------------------------------------------------------------------------

def _normalizar(caminho):
    """Mesma leitura que o nginx faz do caminho: decodifica %xx, junta barras e
    resolve ./.. — senão /%64ata/ ou //data/ passariam pela regra e seriam
    servidos como /data/."""
    p = urllib.parse.unquote((caminho or "/").split("?", 1)[0].split("#", 1)[0])
    p = re.sub(r"/+", "/", p.replace("\\", "/"))
    p = posixpath.normpath(p)
    return p if p.startswith("/") else "/" + p


def autorizar(perfil, caminho):
    if perfil not in PERFIS:
        return False
    p = _normalizar(caminho)
    if p == "/data" or p.startswith("/data/"):
        return perfil in PERFIS_DADOS_AO_VIVO
    return True


def caminho_volta_seguro(volta):
    """Destino depois do login: só caminho interno, nunca outro site."""
    if not volta or not isinstance(volta, str) or not volta.startswith("/"):
        return "/"
    # Vai para o cabeçalho Location, que só aceita ASCII.
    if not volta.isascii() or not urllib.parse.unquote(volta).isascii():
        return "/"
    if any(c in volta for c in "\r\n\t\\") or volta.startswith("//"):
        return "/"
    decodificado = urllib.parse.unquote(volta)
    if decodificado.startswith("//") or "\\" in decodificado or any(ord(c) < 32 for c in decodificado):
        return "/"
    if _normalizar(volta) in ("/login", "/sair") or _normalizar(volta).startswith("/login/"):
        return "/"
    return volta


# --------------------------------------------------------------------------
# Tentativas de login
# --------------------------------------------------------------------------

class Limitador:
    def __init__(self, maximo, janela, bloqueio):
        self.maximo, self.janela, self.bloqueio = maximo, janela, bloqueio
        self._falhas = {}
        self._ate = {}
        self._trava = threading.Lock()

    def bloqueado(self, chave, agora=None):
        agora = time.time() if agora is None else agora
        with self._trava:
            restante = self._ate.get(chave, 0) - agora
            if restante <= 0:
                self._ate.pop(chave, None)
                return 0
            return int(restante) + 1

    def tentar(self, chave, agora=None):
        """Conta a tentativa ANTES de conferir a senha, sob a mesma trava.

        Consultar e só registrar a falha depois do PBKDF2 (~0,3 s) deixava uma
        rajada em paralelo inteira passar pela consulta antes da primeira falha
        ser anotada: 40 senhas testadas com limite de 5. Devolve 0 se pode
        tentar, ou os segundos de bloqueio restantes."""
        agora = time.time() if agora is None else agora
        with self._trava:
            restante = self._ate.get(chave, 0) - agora
            if restante > 0:
                return int(restante) + 1
            recentes = [t for t in self._falhas.get(chave, []) if agora - t < self.janela]
            if len(recentes) >= self.maximo:
                self._ate[chave] = agora + self.bloqueio
                self._falhas[chave] = []
                return int(self.bloqueio) + 1
            recentes.append(agora)
            self._falhas[chave] = recentes
            return 0

    def devolver(self, chave):
        """Tentativa que deu certo não conta contra a origem."""
        with self._trava:
            if self._falhas.get(chave):
                self._falhas[chave].pop()

    def registrar_falha(self, chave, agora=None):
        agora = time.time() if agora is None else agora
        with self._trava:
            recentes = [t for t in self._falhas.get(chave, []) if agora - t < self.janela]
            recentes.append(agora)
            self._falhas[chave] = recentes
            if len(recentes) >= self.maximo:
                self._ate[chave] = agora + self.bloqueio
                self._falhas[chave] = []

    def limpar(self, chave):
        with self._trava:
            self._falhas.pop(chave, None)
            self._ate.pop(chave, None)


# --------------------------------------------------------------------------
# Cadastro de usuários
# --------------------------------------------------------------------------

class Armazem:
    """usuarios.json com escrita atômica e releitura quando outro processo grava
    (a CLI de emergência e o serviço podem mexer no mesmo arquivo)."""

    def __init__(self, caminho):
        self.caminho = caminho
        self._trava = threading.RLock()
        self._dados = {"usuarios": {}}
        self._assinatura = None

    def _recarregar(self):
        try:
            st = os.stat(self.caminho)
        except FileNotFoundError:
            self._dados, self._assinatura = {"usuarios": {}}, None
            return
        assinatura = (st.st_ino, st.st_mtime_ns, st.st_size)
        if assinatura != self._assinatura:
            with open(self.caminho, encoding="utf-8") as fh:
                self._dados = json.load(fh)
            self._assinatura = assinatura

    def _gravar(self):
        pasta = os.path.dirname(self.caminho) or "."
        os.makedirs(pasta, mode=0o700, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=pasta, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(self._dados, fh, ensure_ascii=False, indent=1, sort_keys=True)
            os.chmod(tmp, 0o600)
            os.replace(tmp, self.caminho)
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise
        st = os.stat(self.caminho)
        self._assinatura = (st.st_ino, st.st_mtime_ns, st.st_size)

    @contextlib.contextmanager
    def _exclusivo(self):
        """Trava entre processos: a CLI e o serviço podem gravar ao mesmo tempo,
        e sem isto a última escrita apagaria a outra (um "Desativar" desfeito em
        silêncio, com a geração voltando e as sessões revivendo)."""
        pasta = os.path.dirname(self.caminho) or "."
        os.makedirs(pasta, mode=0o700, exist_ok=True)
        with self._trava, open(self.caminho + ".lock", "a") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            try:
                self._recarregar()
                yield
            finally:
                fcntl.flock(fh, fcntl.LOCK_UN)

    def obter(self, usuario):
        with self._trava:
            self._recarregar()
            u = self._dados["usuarios"].get(usuario)
            return dict(u) if u else None

    def listar(self):
        with self._trava:
            self._recarregar()
            return [{"usuario": k, **v} for k, v in sorted(self._dados["usuarios"].items())]

    def _alterar(self, usuario, **campos):
        with self._exclusivo():
            u = self._dados["usuarios"].get(usuario)
            if not u:
                raise ErroUsuario("Usuário não encontrado.")
            novo = {**u, **campos}
            if u["perfil"] == "admin" and u["ativo"] and not (novo["perfil"] == "admin" and novo["ativo"]):
                admins = [k for k, v in self._dados["usuarios"].items()
                          if v["perfil"] == "admin" and v["ativo"]]
                if admins == [usuario]:
                    raise ErroUsuario("Este é o último administrador ativo; crie outro antes.")
            novo["geracao"] = u["geracao"] + 1
            self._dados["usuarios"][usuario] = novo
            self._gravar()

    def criar(self, usuario, nome, perfil, senha, trocar_senha=True, email=""):
        self.criar_varios([{"usuario": usuario, "nome": nome, "email": email, "senha": senha}],
                          perfil, trocar_senha)

    def criar_varios(self, contas, perfil, trocar_senha=True, paralelos=1):
        """Cria todas as contas ou nenhuma, numa única gravação.

        contas: [{"usuario", "nome", "email", "senha"}]. Os hashes (a parte cara,
        ~0,3 s cada) são calculados antes da trava, em `paralelos` threads (o
        PBKDF2 do hashlib solta o GIL); a checagem de duplicidade é refeita
        dentro da trava, porque outro admin ou a CLI podem ter criado alguém
        no meio do caminho."""
        if perfil not in PERFIS:
            raise ErroUsuario("Perfil inválido.")
        limpas, vistos = [], set()
        for c in contas:
            usuario = c["usuario"]
            if not USUARIO_VALIDO.match(usuario or ""):
                raise ErroUsuario("Usuário inválido: use de 2 a 32 letras minúsculas, números, ponto, hífen ou sublinhado.")
            if usuario in vistos:
                raise ErroUsuario(f"Usuário repetido: {usuario}.")
            vistos.add(usuario)
            email = normalizar_email(c.get("email"))
            if validar_email(email):
                raise ErroUsuario(f"E-mail inválido: {email}.")
            limpas.append({"usuario": usuario, "nome": limpar_nome(c.get("nome")) or usuario,
                           "email": email, "senha": c["senha"]})
        if paralelos > 1 and len(limpas) > 1:
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=paralelos) as ex:
                hashes = list(ex.map(gerar_hash, [c["senha"] for c in limpas]))
        else:
            hashes = [gerar_hash(c["senha"]) for c in limpas]
        with self._exclusivo():
            existentes = [c["usuario"] for c in limpas if c["usuario"] in self._dados["usuarios"]]
            if existentes:
                raise ErroUsuario("Já existe um usuário com esse nome: " + ", ".join(existentes) + ".")
            # E-mail também é único; conferido aqui, sob a trava, para valer
            # contra a criação individual e contra outro lote ao mesmo tempo.
            por_email = {v.get("email"): k for k, v in self._dados["usuarios"].items() if v.get("email")}
            novos = {}
            for c in limpas:
                e = c["email"]
                if not e:
                    continue
                if e in por_email:
                    raise ErroUsuario(f"O e-mail {e} já está cadastrado para {por_email[e]}.")
                if e in novos:
                    raise ErroUsuario(f"E-mail repetido: {e}.")
                novos[e] = c["usuario"]
            agora = _agora_iso()
            for c, h in zip(limpas, hashes):
                self._dados["usuarios"][c["usuario"]] = {
                    "nome": c["nome"], "email": c["email"], "perfil": perfil, "hash": h, "ativo": True,
                    "trocarSenha": trocar_senha, "geracao": 1,
                    "criadoEm": agora, "ultimoAcesso": None,
                }
            self._gravar()

    def definir_senha(self, usuario, senha, trocar_senha=False):
        self._alterar(usuario, hash=gerar_hash(senha), trocarSenha=trocar_senha)

    def definir_perfil(self, usuario, perfil):
        if perfil not in PERFIS:
            raise ErroUsuario("Perfil inválido.")
        self._alterar(usuario, perfil=perfil)

    def definir_ativo(self, usuario, ativo):
        self._alterar(usuario, ativo=bool(ativo))

    def encerrar_sessoes(self, usuario):
        self._alterar(usuario)

    def registrar_acesso(self, usuario):
        """Não mexe na geração: entrar não derruba as outras sessões da pessoa."""
        with self._exclusivo():
            if usuario in self._dados["usuarios"]:
                self._dados["usuarios"][usuario]["ultimoAcesso"] = _agora_iso()
                self._gravar()


def limpar_nome(nome):
    """Nome para exibição: sem caracteres de controle (C0/C1) nem de formatação
    invisível (bidi U+202E, largura zero), que deixariam forjar o nome exibido
    na tabela do admin; espaços colapsados; até 80."""
    nome = "".join(" " if unicodedata.category(ch) == "Cc" else ch
                   for ch in str(nome or "") if unicodedata.category(ch) != "Cf")
    return re.sub(r"\s+", " ", nome).strip()[:NOME_MAXIMO]


def normalizar_email(email):
    return str(email or "").strip().lower()


def validar_email(email):
    """None se vazio ou válido; senão, a mensagem."""
    email = normalizar_email(email)
    if not email:
        return None
    if len(email) > EMAIL_MAXIMO or not EMAIL_VALIDO.match(email):
        return "E-mail inválido."
    return None


def _agora_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def carregar_segredo(caminho):
    """Chave do HMAC; criada na primeira execução (32 bytes, modo 600)."""
    try:
        with open(caminho, "rb") as fh:
            s = fh.read()
        if len(s) >= 32:
            return s
    except FileNotFoundError:
        pass
    os.makedirs(os.path.dirname(caminho) or ".", mode=0o700, exist_ok=True)
    s = secrets.token_bytes(32)
    fd = os.open(caminho, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as fh:
        fh.write(s)
    return s
