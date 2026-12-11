"""HTML das páginas do login. Autocontido (CSS embutido, sem JS): a página de
login é servida a quem ainda não entrou, então não pode depender dos assets do
painel, que ficam atrás do login."""

from datetime import datetime, timezone
from html import escape

from .nucleo import PERFIS, ROTULO_PERFIL, SENHA_MINIMA

try:
    from zoneinfo import ZoneInfo
    _SP = ZoneInfo("America/Sao_Paulo")
except Exception:  # noqa: BLE001 — sem base de fusos, mostra em UTC
    _SP = None

# Paleta canônica do painel (src/theme.js).
CSS = """
*{box-sizing:border-box}
body{margin:0;background:#0d1117;color:#c9d1d9;font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:#58a6ff}
.centro{min-height:100vh;display:flex;align-items:center;justify-content:center;padding:24px}
.cartao{background:#161b22;border:1px solid #30363d;border-radius:12px;padding:28px 32px;width:100%;max-width:420px}
.largo{max-width:1080px}
h1{color:#e6edf3;font-size:20px;margin:0 0 4px}
h2{color:#e6edf3;font-size:16px;margin:24px 0 10px}
.sub{color:#8b949e;font-size:13px;margin:0 0 22px}
label{display:block;color:#e6edf3;font-size:13px;font-weight:600;margin:14px 0 6px}
input,select{width:100%;padding:9px 11px;background:#0d1117;color:#e6edf3;border:1px solid #30363d;border-radius:8px;font:inherit}
input:focus,select:focus{outline:2px solid #58a6ff;outline-offset:1px;border-color:#58a6ff}
button{cursor:pointer;font:inherit;font-weight:600;border-radius:8px;padding:9px 16px;border:1px solid #58a6ff;background:#58a6ff;color:#0d1117}
button.sec{background:transparent;color:#c9d1d9;border-color:#30363d;padding:5px 10px;font-size:13px;font-weight:500}
button.sec:hover{border-color:#8b949e}
button.perigo{color:#f85149;border-color:#f8514966}
.cheio{width:100%;margin-top:22px}
.msg{border-radius:8px;padding:10px 12px;margin:0 0 16px;font-size:14px;border:1px solid}
.erro{background:#f851491a;border-color:#f85149;color:#ffa198}
.ok{background:#3fb9501a;border-color:#3fb950;color:#7ee787}
.aviso{background:#e3b3411a;border-color:#e3b341;color:#e3b341}
.rodape{color:#8b949e;font-size:12px;margin:22px 0 0}
.topo{display:flex;justify-content:space-between;align-items:baseline;gap:12px;flex-wrap:wrap}
table{width:100%;border-collapse:collapse;font-size:14px}
th,td{text-align:left;padding:9px 8px;border-bottom:1px solid #30363d;vertical-align:middle}
th{color:#8b949e;font-weight:600;font-size:12px;text-transform:uppercase;letter-spacing:.4px}
td form{display:inline-flex;gap:6px;margin:0 4px 4px 0}
td select{width:auto;padding:4px 6px;font-size:13px}
.inativo{color:#8b949e}
.grade{display:grid;grid-template-columns:1fr 1fr 180px auto;gap:10px;align-items:end}
.grade label{margin-top:0}
.marca{display:block;width:240px;max-width:80%;height:auto;margin:0 auto 20px}
.marca.pequena{width:150px;margin:0 0 16px}
.centrado{text-align:center}
code.senha{display:inline-block;font-size:17px;color:#e6edf3;background:#0d1117;border:1px solid #30363d;border-radius:6px;padding:4px 10px;margin:6px 0;user-select:all}
@media (max-width:720px){.grade{grid-template-columns:1fr}}
"""

TITULO = "Panorama de Risco Cibernético"
# Servido pelo nginx sem exigir login (a tela de login precisa dele). Variante
# para fundo escuro, gerada do logo oficial: "CE" branco, teal #1898A5.
LOGO = "/marca/cecyber-claro.png"


def _logo(classe="marca"):
    return f'<img class="{classe}" src="{LOGO}" alt="CECyber" width="720" height="298">'


def _pagina(titulo, corpo):
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#0d1117">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<title>{escape(titulo)} · {TITULO}</title>
<style>{CSS}</style></head>
<body>{corpo}</body></html>"""


def _mensagem(msg):
    if not msg:
        return ""
    tipo, texto = msg
    return f'<div class="msg {tipo}" role="{"alert" if tipo == "erro" else "status"}">{texto}</div>'


def login(csrf, volta="/", usuario="", msg=None):
    return _pagina("Entrar", f"""
<main class="centro"><div class="cartao">
{_logo()}
<h1 class="centrado">{TITULO}</h1>
<p class="sub centrado">Setor Financeiro</p>
{_mensagem(msg)}
<form method="post" action="/login" autocomplete="on">
<input type="hidden" name="csrf" value="{escape(csrf)}">
<input type="hidden" name="volta" value="{escape(volta)}">
<label for="usuario">Usuário</label>
<input id="usuario" name="usuario" value="{escape(usuario)}" autocomplete="username" autocapitalize="none" spellcheck="false" required autofocus>
<label for="senha">Senha</label>
<input id="senha" name="senha" type="password" autocomplete="current-password" required>
<button class="cheio" type="submit">Entrar</button>
</form>
<p class="rodape">Acesso restrito. Fale com o administrador para obter acesso.</p>
</div></main>""")


def conta(sessao, csrf, msg=None):
    obrigatoria = sessao["trocarSenha"]
    aviso = ("aviso", "Esta é a sua primeira entrada ou sua senha foi redefinida. "
                      "Escolha uma senha nova para continuar.") if obrigatoria and not msg else msg
    voltar = "" if obrigatoria else '<a href="/">← Voltar ao painel</a>'
    return _pagina("Minha conta", f"""
<main class="centro"><div class="cartao">
{_logo("marca pequena")}
<div class="topo"><h1>Minha conta</h1>{voltar}</div>
<p class="sub">{escape(sessao["nome"])} · {escape(sessao["usuario"])} · {ROTULO_PERFIL.get(sessao["perfil"], "")}</p>
{_mensagem(aviso)}
<form method="post" action="/conta">
<input type="hidden" name="csrf" value="{escape(csrf)}">
<input type="text" name="usuario" value="{escape(sessao["usuario"])}" autocomplete="username" hidden>
<label for="atual">Senha atual</label>
<input id="atual" name="atual" type="password" autocomplete="current-password" required>
<label for="nova">Senha nova (mínimo {SENHA_MINIMA} caracteres)</label>
<input id="nova" name="nova" type="password" autocomplete="new-password" minlength="{SENHA_MINIMA}" required>
<label for="confirmacao">Repita a senha nova</label>
<input id="confirmacao" name="confirmacao" type="password" autocomplete="new-password" minlength="{SENHA_MINIMA}" required>
<button class="cheio" type="submit">Trocar senha</button>
</form>
<form method="post" action="/sair"><input type="hidden" name="csrf" value="{escape(csrf)}">
<button class="sec cheio" type="submit">Sair</button></form>
</div></main>""")


def _quando(iso):
    if not iso:
        return "nunca"
    try:
        dt = datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        return dt.astimezone(_SP).strftime("%d/%m/%Y %H:%M") if _SP else dt.strftime("%d/%m/%Y %H:%M UTC")
    except ValueError:
        return escape(iso)


def _opcoes_perfil(atual=None):
    return "".join(
        f'<option value="{p}"{" selected" if p == atual else ""}>{ROTULO_PERFIL[p]}</option>' for p in PERFIS)


def admin(sessao, csrf, usuarios, msg=None):
    def acao(u, nome_acao, rotulo, extra="", classe="sec"):
        return (f'<form method="post" action="/admin"><input type="hidden" name="csrf" value="{escape(csrf)}">'
                f'<input type="hidden" name="usuario" value="{escape(u)}">'
                f'<input type="hidden" name="acao" value="{nome_acao}">{extra}'
                f'<button class="{classe}" type="submit">{rotulo}</button></form>')

    linhas = []
    for u in usuarios:
        proprio = u["usuario"] == sessao["usuario"]
        if proprio:
            acoes = '<span class="inativo">sua conta: use “Minha conta”</span>'
            perfil = ROTULO_PERFIL[u["perfil"]]
        else:
            perfil = acao(u["usuario"], "perfil", "Alterar",
                          f'<select name="perfil" aria-label="Perfil de {escape(u["usuario"])}">'
                          f'{_opcoes_perfil(u["perfil"])}</select>')
            acoes = (acao(u["usuario"], "senha", "Redefinir senha")
                     + acao(u["usuario"], "sessoes", "Encerrar sessões")
                     + (acao(u["usuario"], "desativar", "Desativar", classe="sec perigo") if u["ativo"]
                        else acao(u["usuario"], "reativar", "Reativar")))
        situacao = "ativo" if u["ativo"] else '<span class="inativo">desativado</span>'
        if u["ativo"] and u["trocarSenha"]:
            situacao += ' <span class="inativo">· troca de senha pendente</span>'
        linhas.append(
            f'<tr{" class=inativo" if not u["ativo"] else ""}><td><strong>{escape(u["usuario"])}</strong></td>'
            f'<td>{escape(u["nome"])}</td><td>{perfil}</td><td>{situacao}</td>'
            f'<td>{_quando(u.get("ultimoAcesso"))}</td><td>{acoes}</td></tr>')

    return _pagina("Usuários", f"""
<main class="centro"><div class="cartao largo">
{_logo("marca pequena")}
<div class="topo"><h1>Usuários do painel</h1><span><a href="/">← Voltar ao painel</a> · <a href="/conta">Minha conta</a></span></div>
<p class="sub">Administrador · Visitante vê só a síntese estratégica; Consultor e Administrador veem também a camada operacional (ameaças ao vivo, Brasil, extorsão).</p>
{_mensagem(msg)}
<table><thead><tr><th>Usuário</th><th>Nome</th><th>Perfil</th><th>Situação</th><th>Último acesso</th><th>Ações</th></tr></thead>
<tbody>{"".join(linhas)}</tbody></table>
<h2>Novo usuário</h2>
<form method="post" action="/admin" class="grade">
<input type="hidden" name="csrf" value="{escape(csrf)}"><input type="hidden" name="acao" value="criar">
<div><label for="n-usuario">Usuário</label><input id="n-usuario" name="usuario" placeholder="ex.: maria.silva" autocapitalize="none" spellcheck="false" required></div>
<div><label for="n-nome">Nome</label><input id="n-nome" name="nome" placeholder="Maria Silva"></div>
<div><label for="n-perfil">Perfil</label><select id="n-perfil" name="perfil">{_opcoes_perfil("visitante")}</select></div>
<div><button type="submit">Criar</button></div>
</form>
<p class="rodape">A senha inicial é gerada aqui e mostrada uma única vez; a pessoa é obrigada a trocá-la no primeiro acesso.</p>
</div></main>""")


def senha_gerada(usuario, senha, contexto):
    return ("ok", f"{contexto} Senha temporária de <strong>{escape(usuario)}</strong> "
                  f"(aparece só agora; a troca é obrigatória no primeiro acesso):<br>"
                  f'<code class="senha">{escape(senha)}</code>')


def proibido():
    return _pagina("Sem permissão", """
<main class="centro"><div class="cartao">
<h1>Sem permissão</h1>
<p class="sub">Seu perfil não dá acesso a esta área.</p>
<a href="/">← Voltar ao painel</a>
</div></main>""")


def erro_formulario():
    return _pagina("Formulário expirado", """
<main class="centro"><div class="cartao">
<h1>Formulário expirado</h1>
<p class="sub">A página ficou aberta tempo demais ou veio de outro lugar. Abra de novo e tente outra vez.</p>
<a href="/login">Voltar ao login</a>
</div></main>""")
