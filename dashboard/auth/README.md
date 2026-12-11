# Login do painel (score.cecyber.com)

Serviço Python, só biblioteca padrão, que decide quem entra no painel e o que cada perfil abre. Fica em
`127.0.0.1:8090` na VM 41, atrás do nginx (`auth_request`). Desenho e decisões em
[`docs/superpowers/specs/2026-12-11-login-e-perfis-design.md`](../../docs/superpowers/specs/2026-12-11-login-e-perfis-design.md).

| Perfil | Vê | Administra usuários |
| :-- | :-- | :-- |
| **admin** | tudo | sim (`/admin`) |
| **consultor** | tudo | não |
| **visitante** | só a síntese estratégica: Visão Geral, Financeiro, Comparativo, Tendências, Recomendações, Fontes & Método | não |

A regra vale **no servidor**: o visitante recebe 403 em `/data/` (camada operacional). A interface só esconde as abas.

## Arquivos

| Arquivo | O que é |
| :-- | :-- |
| `nucleo.py` | senha (PBKDF2), sessão (cookie assinado), perfis, bloqueio por tentativas, cadastro |
| `paginas.py` | telas de login, minha conta e administração (HTML autocontido, sem JS) |
| `servidor.py` | HTTP + linha de comando |
| `systemd/panorama-auth.service` | unidade do serviço |
| `../deploy/nginx-score.conf` | cópia versionada do servidor :8080 do nginx |
| `test_*.py` | `python3 -m unittest discover -s auth -t .` (em `dashboard/`) |

O logo da tela de login é `public/marca/cecyber-claro.png`: variante para fundo escuro gerada do logo oficial
(cinza `#706F6F` → branco, teal `#1898A5` mantido).

## Operação (na VM: `ssh ttx`, depois `cd ~/panorama-repo/dashboard`)

O jeito normal é a tela **Usuários** (`/admin`). A linha de comando serve para o primeiro admin e para emergência:

```bash
python3 -m auth listar
python3 -m auth criar-usuario maria.silva --perfil consultor --nome "Maria Silva"   # imprime a senha temporária
sudo systemctl status panorama-auth
sudo journalctl -u panorama-auth -n 50        # logins, falhas, bloqueios e ações de admin
```

Senha esquecida: um admin usa **Redefinir senha** em `/admin`. Sem nenhum admin com acesso, crie outro pela
linha de comando.

Dados em `/var/lib/panorama-auth/` (700): `usuarios.json` (hashes, nunca senhas) e `segredo` (chave das
sessões). **Apagar o `segredo` derruba todas as sessões**; apagar o `usuarios.json` apaga todos os usuários.

## Desligar o login (rollback)

```bash
sudo rm /etc/nginx/sites-enabled/score
sudo cp /etc/nginx/sites-available/ttx.bak-2026-12-11 /etc/nginx/sites-available/ttx
sudo nginx -t && sudo systemctl reload nginx
```

## Cuidados

- A sessão dura 7 dias. Trocar senha, mudar perfil, desativar ou "Encerrar sessões" derrubam as sessões abertas
  da pessoa na hora (contador `geracao` no cadastro).
- 5 senhas erradas para o mesmo usuário, ou 20 do mesmo IP, em 15 min bloqueiam por 15 min. O bloqueio fica na
  memória: reiniciar o serviço o zera.
- O deploy noturno reinicia o serviço quando `dashboard/auth/` muda, e o smoke test entra com uma sessão técnica
  de 2 minutos (`python3 -m auth token-tecnico`). Ele também avisa no log se o painel responder sem login.
