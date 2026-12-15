"""Cadastro de visitantes em lote: modelo .xlsx, leitura da planilha preenchida
e planilha de credenciais geradas.

Regra do lote: TUDO OU NADA. Qualquer linha com problema e nenhuma conta é
criada; a tela lista cada problema com o número da linha no Excel. Criar metade
e pedir para o admin descobrir qual metade é pior do que recusar tudo.

O lote só cria VISITANTES. Promover alguém a consultor ou admin continua sendo
um ato individual na tabela de usuários: uma planilha não deve poder criar
administradores.
"""

import re
import time
import unicodedata

from . import nucleo as n
from . import planilha

MAX_LINHAS = 100
ENDERECO_PAINEL = "https://score.cecyber.com"

CABECALHOS = ("Usuário", "Nome completo", "E-mail")
# Cabeçalho reconhecido sem acento, caixa ou pontuação: "usuario", "USUÁRIO", "e-mail", "Email"...
_SINONIMOS = {
    "usuario": "usuario", "login": "usuario", "usuariologin": "usuario",
    "nome": "nome", "nomecompleto": "nome",
    "email": "email", "emailopcional": "email",
}


def _chave(texto):
    t = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", t)


def modelo():
    """Bytes do modelo: aba "Visitantes" (só o cabeçalho) e aba "Instruções"."""
    instrucoes = [
        ("Como cadastrar visitantes em lote", planilha.ESTILO_TITULO),
        "",
        "1. Preencha a aba “Visitantes”: uma pessoa por linha, a partir da linha 2. Não mude o cabeçalho.",
        "2. Salve como .xlsx (Pasta de Trabalho do Excel) e envie em Usuários → Criar conta → Em lote.",
        "3. Todas as contas são criadas com o perfil Visitante (síntese estratégica, sem a camada operacional).",
        "4. Cada pessoa recebe uma senha temporária, mostrada uma única vez na tela e numa planilha de "
        "credenciais para baixar. A troca é obrigatória no primeiro acesso.",
        "",
        ("Colunas", planilha.ESTILO_TITULO),
        "Usuário (obrigatório): de 2 a 32 caracteres; letras minúsculas sem acento, números, ponto, hífen "
        "ou sublinhado; começa com letra ou número. Ex.: maria.silva",
        "Nome completo (obrigatório): como aparece na tela de usuários. Ex.: Maria Silva",
        "E-mail (opcional): para identificar a pessoa. Ex.: maria.silva@empresa.com.br",
        "",
        ("Regras", planilha.ESTILO_TITULO),
        f"Até {MAX_LINHAS} pessoas por planilha.",
        "Usuário e e-mail não podem se repetir na planilha nem já existir no painel.",
        "Se alguma linha tiver problema, NENHUMA conta é criada: a tela lista as linhas a corrigir.",
        "Letras maiúsculas e espaços nas pontas do usuário são corrigidos automaticamente.",
    ]
    return planilha.escrever_xlsx([
        ("Visitantes", {
            "linhas": [[(c, planilha.ESTILO_CABECALHO) for c in CABECALHOS]],
            "larguras": [24, 40, 40],
            "estiloColuna": planilha.ESTILO_TEXTO,
            "congelar": True,
        }),
        ("Instruções", {
            "linhas": [[(l, planilha.ESTILO_QUEBRA) if isinstance(l, str) else l] for l in instrucoes],
            "larguras": [120],
        }),
    ])


def _achar_cabecalho(linhas):
    """Procura nas 10 primeiras linhas a que tem Usuário e Nome. Devolve
    (índice na lista, {campo: coluna}) ou (None, None)."""
    for i, (_, valores) in enumerate(linhas[:10]):
        mapa = {}
        for col, v in enumerate(valores):
            campo = _SINONIMOS.get(_chave(v))
            if campo and campo not in mapa:
                mapa[campo] = col
        if "usuario" in mapa and "nome" in mapa:
            return i, mapa
    return None, None


def analisar(dados, existentes):
    """Planilha enviada -> (contas, erros).

    contas: [{"linha", "usuario", "nome", "email"}] — só faz sentido usar se
    `erros` vier vazio. erros: ["Linha 4: ...", ...].
    existentes: lista de usuários já cadastrados (dicts do Armazem.listar)."""
    try:
        linhas = planilha.ler_primeira_aba(dados)
    except planilha.ErroPlanilha as e:
        return [], [str(e)]
    i, mapa = _achar_cabecalho(linhas)
    if i is None:
        return [], ["Não encontrei o cabeçalho “Usuário | Nome completo | E-mail” na primeira aba. "
                    "Use o modelo baixado nesta tela."]
    dados_linhas = linhas[i + 1:]
    if not dados_linhas:
        return [], ["A planilha não tem nenhuma pessoa abaixo do cabeçalho."]
    if len(dados_linhas) > MAX_LINHAS:
        return [], [f"A planilha tem {len(dados_linhas)} pessoas; o limite é {MAX_LINHAS} por envio. "
                    "Divida em mais de uma planilha."]

    usuarios_existentes = {u["usuario"] for u in existentes}
    emails_existentes = {n.normalizar_email(u.get("email")): u["usuario"] for u in existentes if u.get("email")}
    contas, erros = [], []
    vistos_usuario, vistos_email = {}, {}

    def campo(valores, nome):
        col = mapa.get(nome)
        return (valores[col] if col is not None and col < len(valores) else "") or ""

    for numero, valores in dados_linhas:
        usuario = campo(valores, "usuario").strip().lower()
        nome = n.limpar_nome(campo(valores, "nome"))
        email = n.normalizar_email(campo(valores, "email"))
        problemas = []
        if not usuario:
            problemas.append("falta o usuário")
        elif not n.USUARIO_VALIDO.match(usuario):
            problemas.append(f"usuário “{usuario[:40]}” inválido (2 a 32 letras minúsculas sem acento, "
                             "números, ponto, hífen ou sublinhado)")
        elif usuario in usuarios_existentes:
            problemas.append(f"o usuário “{usuario}” já existe no painel")
        elif usuario in vistos_usuario:
            problemas.append(f"o usuário “{usuario}” se repete (linha {vistos_usuario[usuario]})")
        if not nome:
            problemas.append("falta o nome completo")
        if email:
            if n.validar_email(email):
                problemas.append(f"e-mail “{email[:60]}” inválido")
            elif email in emails_existentes:
                problemas.append(f"o e-mail “{email}” já está cadastrado para “{emails_existentes[email]}”")
            elif email in vistos_email:
                problemas.append(f"o e-mail “{email}” se repete (linha {vistos_email[email]})")
        if usuario:
            vistos_usuario.setdefault(usuario, numero)
        if email:
            vistos_email.setdefault(email, numero)
        if problemas:
            erros.append(f"Linha {numero}: " + "; ".join(problemas) + ".")
        else:
            contas.append({"linha": numero, "usuario": usuario, "nome": nome, "email": email})
    return contas, erros


def credenciais(contas, agora=None):
    """Planilha com as senhas temporárias geradas (para o admin encaminhar)."""
    quando = time.strftime("%d/%m/%Y %H:%M UTC", time.gmtime(agora))
    cab = ("Usuário", "Nome completo", "E-mail", "Senha temporária", "Endereço")
    linhas = [[(c, planilha.ESTILO_CABECALHO) for c in cab]]
    for c in contas:
        linhas.append([c["usuario"], c["nome"], c.get("email", ""), c["senha"], ENDERECO_PAINEL])
    aviso = [
        [(f"Credenciais geradas em {quando}", planilha.ESTILO_TITULO)],
        [("Perfil de todas as contas: Visitante.", planilha.ESTILO_QUEBRA)],
        [("A senha temporária vale até o primeiro acesso, quando a troca é obrigatória.", planilha.ESTILO_QUEBRA)],
        [("Envie a cada pessoa só a linha dela e apague este arquivo depois de distribuir as senhas.",
          planilha.ESTILO_QUEBRA)],
    ]
    return planilha.escrever_xlsx([
        ("Credenciais", {"linhas": linhas, "larguras": [24, 36, 36, 28, 30],
                         "estiloColuna": planilha.ESTILO_TEXTO, "congelar": True}),
        ("Leia-me", {"linhas": aviso, "larguras": [110]}),
    ])
