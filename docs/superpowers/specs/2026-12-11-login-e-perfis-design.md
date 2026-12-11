# Login e perfis de acesso — score.cecyber.com

Data: 2026-12-11 · Pedido do usuário: "incluir login e senha" com **3 perfis: admin, consultor e visitante**,
usuários nomeados (2 a 10 pessoas), tela de login própria do painel.

## Decisões

| Tema | Decisão | Por quê |
| :-- | :-- | :-- |
| Onde o login é imposto | **No servidor** (nginx `auth_request`), nunca só no React | O bundle JS carrega o `dashboard.json` inteiro; uma trava só na interface se contorna abrindo o arquivo |
| Quem confere a sessão | Serviço Python **só com biblioteca padrão**, `127.0.0.1:8090`, systemd `panorama-auth` | Mesmo padrão da ingestão: sem dependência externa, testável com `unittest` |
| Senha | PBKDF2-SHA256, 600 mil iterações, sal por usuário; mínimo 12 caracteres | Recomendação OWASP 2023 para PBKDF2 sem dependência |
| Sessão | Cookie `__Host-panorama_sessao` assinado com HMAC (Secure, HttpOnly, SameSite=Lax), validade 7 dias | Sem estado de sessão a perder em restart; o deploy também consegue emitir um token técnico para o smoke test |
| Revogação | Cada usuário tem um contador `geracao`; trocar senha, perfil ou desativar incrementa e derruba as sessões dele | Cookie assinado não pode ser "apagado" no servidor; o contador resolve |
| CSRF | Token derivado da sessão em todo POST; no login, *double submit* com cookie próprio | Formulários POST com cookie de sessão |
| Força bruta | 5 falhas por usuário ou 20 por IP em 15 min ⇒ bloqueio de 15 min | Lista pequena de usuários; o IP real chega pelo `real_ip` do túnel Cloudflare |
| Primeira senha | Gerada aleatoriamente, entregue uma vez, **troca obrigatória** no primeiro acesso | Ninguém fica com senha que outra pessoa conhece |

## Perfis

| Perfil | Abas | Dados ao vivo (`/data/`) | Administração |
| :-- | :-- | :-- | :-- |
| **admin** | todas | sim | `/admin`: criar usuário, mudar perfil, desativar/reativar, redefinir senha, encerrar sessões |
| **consultor** | todas | sim | não |
| **visitante** | Visão Geral, Financeiro, Comparativo, Tendências, Recomendações, Fontes & Método | **não (403)** | não |

O visitante não vê a camada operacional (Ameaças ao Vivo, Brasil, Extorsão & Exploração) porque ela traz
indicadores de ataque e **empresas brasileiras nomeadas** como vítimas reivindicadas; a síntese estratégica é
o material de apresentação. A restrição vale no servidor (403 em `/data/`), e a interface apenas esconde as abas.

Todos os perfis têm `/conta` (trocar a própria senha) e "Sair". Regra de segurança: o sistema recusa
remover, desativar ou rebaixar o **último admin ativo**.

## Fluxo

```
navegador ──► Cloudflare ──► túnel ──► nginx :8080
                                         │ auth_request /_auth ──► panorama-auth :8090 (/verificar)
                                         │    200 → serve o painel / 401 → /login?volta=… / 403 → proibido
                                         └ /login /sair /conta /admin /api/sessao ──► panorama-auth
```

- `/verificar` recebe `X-Original-URI`, valida o cookie e decide por perfil: `/data/` exige admin ou consultor.
- Sem sessão: página → 302 para `/login?volta=<caminho>` (montado pelo serviço, com codificação correta e só
  caminhos internos); `/data/` → 401 sem redirecionar.
- `/api/sessao` devolve `{usuario, nome, perfil, csrf}` para o painel filtrar as abas e montar o menu.
- Favicons ficam abertos (a tela de login os usa).

## Armazenamento

`/var/lib/panorama-auth/` (dono `almir`, modo 700): `usuarios.json` (600) e `segredo` (600, 32 bytes, chave
do HMAC). O serviço relê o `usuarios.json` quando ele muda e grava com escrita atômica. A CLI
(`python3 -m auth ...`) serve para criar o primeiro admin e para emergências.

## Mudanças no que existe

- **nginx** (`/etc/nginx/sites-available/ttx`, servidor :8080): `auth_request`, rotas do serviço, sem
  `Access-Control-Allow-Origin: *` em `/data/`, e `Cache-Control: private` nos assets para o Cloudflare não
  servir o bundle a quem não entrou. Cópia versionada em `dashboard/deploy/nginx-score.conf`.
- **deploy-vm41.sh**: o smoke test passa a usar um token técnico de 2 minutos emitido pela CLI e confere que
  `/` sem sessão redireciona para o login; reinicia `panorama-auth` quando `dashboard/auth/` mudou.
- **Painel**: hook `useSessao`, abas filtradas por perfil (`src/perfis.js`, função pura), menu do usuário no
  cabeçalho; para o visitante a pílula "Ameaças ao vivo" some.

## Testes

- `dashboard/auth/test_*.py` (unittest, sem rede): senha, token, revogação, autorização por caminho,
  `volta` só interno, bloqueio por tentativas, CSRF, último admin, e um servidor HTTP real em porta
  efêmera percorrendo login → painel → troca de senha → admin.
- `node --test` para `perfis.js`.
- Na VM, ponta a ponta pelo nginx com `curl`: sem sessão, visitante, consultor e admin.

## Contas iniciais

`admin`, `consultor` e `visitante`, uma por perfil, com senha aleatória e troca obrigatória no primeiro acesso.

## Fora do escopo

Recuperação de senha por e-mail, autenticação em dois fatores, trilha de auditoria em tela (o journald
registra logins e falhas).
