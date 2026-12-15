"""HTML das páginas do login. Autocontido (CSS embutido, sem JS): a página de
login é servida a quem ainda não entrou, então não pode depender dos assets do
painel, que ficam atrás do login."""

from datetime import datetime, timezone
from html import escape

from .nucleo import PERFIS, ROTULO_PERFIL, SENHA_MINIMA
from . import lote as _lote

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
.grade{display:grid;grid-template-columns:1fr 1.2fr 1.2fr 170px auto;gap:10px;align-items:end}
.email{display:block;color:#8b949e;font-size:12px}
.bloco{border:1px solid #30363d;border-radius:10px;padding:16px 18px;margin:0 0 14px}
.bloco h3{color:#e6edf3;font-size:14px;margin:0 0 4px}
.bloco p{margin:0 0 12px;color:#8b949e;font-size:13px}
.lote{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.lote input[type=file]{width:auto;flex:1;min-width:240px;padding:6px}
a.botao{display:inline-block;text-decoration:none;font-weight:600;border-radius:8px;padding:8px 14px;border:1px solid #30363d;color:#c9d1d9}
a.botao:hover{border-color:#8b949e}
a.botao.primario{border-color:#58a6ff;background:#58a6ff;color:#0d1117}
.msg table{margin:10px 0 4px;font-size:13px}
.msg th,.msg td{padding:5px 8px;border-color:#3fb95055;color:#c9d1d9}
.msg ul{margin:8px 0 0;padding-left:20px}
.msg .lista{max-height:320px;overflow:auto}
.grade label{margin-top:0}
.marca{display:block;width:240px;max-width:80%;height:auto;margin:0 auto 20px}
.marca.pequena{width:150px;margin:0 0 16px}
.centrado{text-align:center}
code.senha{display:inline-block;font-size:17px;color:#e6edf3;background:#0d1117;border:1px solid #30363d;border-radius:6px;padding:4px 10px;margin:6px 0;user-select:all}
@media (max-width:860px){.grade{grid-template-columns:1fr}}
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
            f'<td>{escape(u["nome"])}{_email(u)}</td><td>{perfil}</td><td>{situacao}</td>'
            f'<td>{_quando(u.get("ultimoAcesso"))}</td><td>{acoes}</td></tr>')

    return _pagina("Usuários", f"""
<main class="centro"><div class="cartao largo">
{_logo("marca pequena")}
<div class="topo"><h1>Usuários do painel</h1><span><a href="/">← Voltar ao painel</a> · <a href="/conta">Minha conta</a></span></div>
<p class="sub">Administrador · Visitante vê só a síntese estratégica; Consultor e Administrador veem também a camada operacional (ameaças ao vivo, Brasil, extorsão).</p>
{_mensagem(msg)}
<table><thead><tr><th>Usuário</th><th>Nome</th><th>Perfil</th><th>Situação</th><th>Último acesso</th><th>Ações</th></tr></thead>
<tbody>{"".join(linhas)}</tbody></table>
<h2 id="criar-conta">Criar conta</h2>
<div class="bloco">
<h3>Individual</h3>
<p>Uma pessoa por vez. O perfil já vem como Visitante; mude só se for o caso.</p>
<form method="post" action="/admin" class="grade">
<input type="hidden" name="csrf" value="{escape(csrf)}"><input type="hidden" name="acao" value="criar">
<div><label for="n-usuario">Usuário</label><input id="n-usuario" name="usuario" placeholder="ex.: maria.silva" autocapitalize="none" spellcheck="false" maxlength="32" required></div>
<div><label for="n-nome">Nome completo</label><input id="n-nome" name="nome" placeholder="Maria Silva" maxlength="80" required></div>
<div><label for="n-email">E-mail (opcional)</label><input id="n-email" name="email" type="email" placeholder="maria@empresa.com.br" maxlength="120" autocapitalize="none" spellcheck="false"></div>
<div><label for="n-perfil">Perfil</label><select id="n-perfil" name="perfil">{_opcoes_perfil("visitante")}</select></div>
<div><button type="submit">Criar conta</button></div>
</form>
</div>
<div class="bloco">
<h3>Em lote (planilha .xlsx) · só Visitantes</h3>
<p>1. Baixe o modelo · 2. preencha uma pessoa por linha (Usuário, Nome completo, E-mail opcional) · 3. envie.
Até {_lote.MAX_LINHAS} por planilha; o envio leva cerca de 1 segundo a cada 3 pessoas, aguarde na página.
Se alguma linha tiver problema, nenhuma conta é criada e a tela mostra o que corrigir.</p>
<div class="lote">
<a class="botao" href="/admin/modelo" download>Baixar modelo .xlsx</a>
<form method="post" action="/admin/lote" enctype="multipart/form-data" class="lote">
<input type="hidden" name="csrf" value="{escape(csrf)}">
<input type="file" name="planilha" aria-label="Planilha preenchida (.xlsx)" accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" required>
<button type="submit">Enviar e criar contas</button>
</form>
</div>
</div>
<p class="rodape">A senha inicial é gerada aqui e mostrada uma única vez; a pessoa é obrigada a trocá-la no primeiro acesso.</p>
</div></main>""")


def _email(u):
    return f'<span class="email">{escape(u["email"])}</span>' if u.get("email") else ""


def lote_criado(contas, link):
    linhas = "".join(
        f'<tr><td>{escape(c["usuario"])}</td><td>{escape(c["nome"])}</td><td>{escape(c.get("email") or "")}</td>'
        f'<td><code>{escape(c["senha"])}</code></td></tr>' for c in contas)
    plural = "conta de visitante criada" if len(contas) == 1 else "contas de visitante criadas"
    return ("ok", f"<strong>{len(contas)} {plural}.</strong> As senhas temporárias aparecem só agora; "
                  "a troca é obrigatória no primeiro acesso.<br>"
                  f'<a class="botao primario" href="{escape(link)}" download>Baixar credenciais (.xlsx)</a> '
                  '<span class="email">o link vale uma vez, por 15 minutos</span>'
                  f'<div class="lista"><table><thead><tr><th>Usuário</th><th>Nome</th><th>E-mail</th>'
                  f'<th>Senha temporária</th></tr></thead><tbody>{linhas}</tbody></table></div>')


def lote_recusado(erros, maximo=50):
    itens = "".join(f"<li>{escape(e)}</li>" for e in erros[:maximo])
    if len(erros) > maximo:
        itens += f"<li>… e mais {len(erros) - maximo} problema(s).</li>"
    return ("erro", "<strong>Nenhuma conta foi criada.</strong> Corrija a planilha e envie de novo:"
                    f'<div class="lista"><ul>{itens}</ul></div>')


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


def envio_grande_demais():
    return _pagina("Arquivo grande demais", """
<main class="centro"><div class="cartao">
<h1>Arquivo grande demais</h1>
<p class="sub">A planilha passa de 1 MB. Use o modelo desta tela, com até {} pessoas, sem imagens.</p>
<a href="/admin#criar-conta">← Voltar a Usuários</a>
</div></main>""".format(_lote.MAX_LINHAS))


def erro_formulario():
    return _pagina("Formulário expirado", """
<main class="centro"><div class="cartao">
<h1>Formulário expirado</h1>
<p class="sub">A página ficou aberta tempo demais ou veio de outro lugar. Abra de novo e tente outra vez.</p>
<a href="/login">Voltar ao login</a>
</div></main>""")
