# Benchmark de segurança e hardening — score.cecyber.com

**Data:** 11/12/2026 · **Escopo:** painel `score.cecyber.com` (aplicação e serviço de login), nginx, Docker e
sistema operacional da VM 41 (Ubuntu 24.04.4) · **Referências:** OWASP Top 10:2025, OWASP API Security Top 10:2023,
CIS Ubuntu Linux 24.04 LTS (nível 1, servidor), CIS NGINX, CIS Docker · **Fora do escopo por decisão do usuário:** MFA.

## Resumo

| | Antes | Depois |
| :-- | --: | --: |
| Controles medidos em conformidade | 27 | **104** |
| Falhas | 72 | **1** |
| Exceções justificadas | 4 | 4 |
| Checagens | 103 | 109 |

A medição é do script versionado [`dashboard/deploy/hardening/verificar.sh`](../../dashboard/deploy/hardening/verificar.sh),
rodado na VM antes e depois. Ele cobre um **subconjunto representativo** dos controles automatizáveis do CIS
(109 checagens; 6 entraram durante o trabalho, como o `apport` e a vigilância de caminhos do auditd), não as ≈300 recomendações do benchmark completo. A única falha restante são 13 pacotes retidos pela liberação gradual do Ubuntu. Saídas completas em [`evidencias/`](evidencias/). Os itens não cobertos estão listados no fim.

**Os três achados mais graves:**
1. **A VM estava sem firewall de entrada.** O `ufw` foi desinstalado em 23/10/2026 por conflito de pacote ao instalar
   o `iptables-persistent`, e as cadeias vazias que ficaram davam a impressão contrária. As portas 22, 80, 8080 e
   8081 aceitavam conexão de qualquer origem.
2. **No serviço de login recém-publicado**, a revisão adversarial achou três falhas de severidade média: o limite de
   tentativas era contornável com requisições em paralelo (40 senhas testadas com limite de 5); qualquer pessoa na
   internet trancava a conta `admin` por tempo indeterminado; e o leitor de cookies do Python permitia trocar a sessão a partir de
   um subdomínio. As três foram corrigidas, com teste que reproduz cada uma.
3. **O painel não enviava nenhum cabeçalho de segurança** (CSP, HSTS, anti-clickjacking) e o nginx aceitava TLS 1.0
   e 1.1 nos demais sites e revelava a versão.

## OWASP Top 10:2025 (aplicação web)

| Categoria | Situação | Evidência | Residual |
| :-- | :-- | :-- | :-- |
| A01 Broken Access Control | **Atende** | Login imposto no servidor (`auth_request` em toda requisição); visitante recebe 403 em `/data/`; admin exigido em `/admin`. 40 variantes de caminho (`%64ata`, `//`, `/./`, `../`, `;`, `%00`…) testadas contra o nginx real: nenhuma vazou | — |
| A02 Security Misconfiguration | **Atende** | CSP, HSTS, `X-Frame-Options`, `nosniff`, `Referrer-Policy`, `Permissions-Policy`, COOP/CORP; `server_tokens off`; site padrão removido; métodos restritos a GET (e POST nas telas de login); CORS `*` removido de `/data/` | CSP precisa de `style-src 'unsafe-inline'` por causa do ECharts |
| A03 Software Supply Chain Failures | **Parcial** | `npm audit`: 0 vulnerabilidades; `npm ci --ignore-scripts` (nenhum postinstall roda); lockfile; serviço de login só com biblioteca padrão; sem CDN; deploy por chave somente leitura | Sem SBOM e sem assinatura de commits |
| A04 Cryptographic Failures | **Atende** | PBKDF2-SHA256 com 600 mil iterações e sal por usuário; sessão assinada com HMAC-SHA256; só TLS 1.2/1.3 com cifras AEAD; `ssl_session_tickets off`; chave do HMAC com permissão 600 | Certificado da origem é autoassinado (trecho interno túnel→nginx) |
| A05 Injection | **Atende** | Não há banco SQL nem chamada de shell com entrada do usuário; HTML com `escape` em todo dado externo; CSP com `default-src 'none'` nas telas de login | — |
| A06 Insecure Design | **Atende** | Perfis com menor privilégio; regra do "último admin ativo"; revogação de sessão por geração; token técnico do deploy limitado a 2 min e sem acesso às telas de conta | — |
| A07 Authentication Failures | **Parcial** | Bloqueio por usuário+IP (5) e por IP (20) contado **antes** da conferência; teto de 4 PBKDF2 simultâneos; mesma resposta e mesmo tempo para usuário inexistente; senha mínima de 12; troca obrigatória da senha inicial; **Sair invalida a sessão no servidor**; cookie `__Host-`, `HttpOnly`, `SameSite=Lax` | **MFA fora do escopo** por decisão; sem checagem contra senhas vazadas |
| A08 Software or Data Integrity Failures | **Atende** | Deploy só da `main`, com smoke test autenticado e rollback automático; AIDE com base de integridade e checagem diária; auditd imutável | Commits sem assinatura |
| A09 Logging & Alerting Failures | **Parcial** | Logins, falhas, bloqueios e ações de admin no journald; auditd com as regras do CIS; `sudo` com log próprio; deploy falha (e registra) se o painel abrir sem login | **Não há alerta ativo**: o painel ficou 51 dias em coleta parcial sem ninguém ver |
| A10 Mishandling of Exceptional Conditions | **Atende** | Com o serviço de login fora do ar, o painel responde 500 sem servir nada (falha fechada, testado); texto não-ASCII não derruba mais o login; ingestão preserva o último JSON bom | — |

## OWASP API Security Top 10:2023

APIs do sistema: `/api/sessao`, `/data/threat-live.json`, `/verificar` (interna) e os formulários de `/login`, `/conta`, `/admin`.

| Categoria | Situação | Evidência |
| :-- | :-- | :-- |
| API1 Broken Object Level Authorization | **Atende** | Não há objeto por usuário; o único objeto de dados (`/data/`) é liberado por perfil no servidor |
| API2 Broken Authentication | **Parcial** | Igual ao A07; MFA fora do escopo |
| API3 Broken Object Property Level Authorization | **Atende** | `/api/sessao` devolve só usuário, nome, perfil e token anti-CSRF; hash e geração nunca saem do servidor |
| API4 Unrestricted Resource Consumption | **Atende** | `limit_req` geral (30 r/s) e de login (10/min por IP), `limit_conn`, corpo máximo de 1 MB (32 KB nas telas de login), timeouts de 10 s, teto de PBKDF2, fila de conexões 128 |
| API5 Broken Function Level Authorization | **Atende** | Funções de administração exigem perfil admin no servidor; consultor e visitante recebem 403 |
| API6 Unrestricted Access to Sensitive Business Flows | **Atende** | O fluxo sensível é o login: limites e bloqueio atômicos |
| API7 Server Side Request Forgery | **Não se aplica** | Nenhuma URL vinda do usuário é buscada; a ingestão só fala com fontes fixas |
| API8 Security Misconfiguration | **Atende** | CORS `*` removido, métodos restritos, cabeçalhos, `no-store` no JSON e nas respostas de login |
| API9 Improper Inventory Management | **Atende** | Rotas documentadas em `dashboard/auth/README.md`; `/verificar` só em 127.0.0.1 e marcada `internal` no nginx |
| API10 Unsafe Consumption of APIs | **Parcial** | Ingestão confere erro no corpo de respostas HTTP 200 (ThreatFox, ransomware.live), filtra TLP, publica IoC em *defang*, usa timeout. Residual: TLS sem verificação para o MISP local (certificado autoassinado) |

## CIS — o que foi aplicado

| Benchmark | Aplicado |
| :-- | :-- |
| **Ubuntu 24.04 L1** | Firewall de entrada com negação final, persistido; sysctl de rede e kernel (redirects, martians, `suid_dumpable=0`); módulos de sistema de arquivos e USB bloqueados; `/tmp` em tmpfs e `/dev/shm` com `nodev,nosuid,noexec`; sem core dumps; `apport` desligado; serviços desnecessários mascarados (ModemManager, udisks2, upower, multipathd); SSH (MaxAuthTries 4, LoginGraceTime 60, sem X11, MACs e algoritmos de troca de chave fortes, banner, ClientAlive, MaxStartups); `sudo` com `use_pty` e log; `pwquality` (14 caracteres, 4 classes) e `faillock` (5 tentativas, 15 min) via `pam-auth-update`; validade de senha e `umask 027` para contas novas; permissões do cron e do `sshd_config`; journald persistente; auditd com as regras do CIS e modo imutável; AIDE; 74 pacotes atualizados e kernel novo (reboot feito) |
| **NGINX** | `server_tokens off`; TLS 1.2/1.3 com cifras ECDHE+AEAD; cache de sessão sem tickets; timeouts e limites de corpo/cabeçalho; `limit_req` e `limit_conn`; site padrão removido (porta 80 fechada); métodos restritos; cabeçalhos de segurança |
| **Docker** | `live-restore` (provado: o Docker foi atualizado sem derrubar o MISP); rotação de log para contêineres novos; portas do MISP contidas na `DOCKER-USER` |

## Exceções (decisões, não esquecimentos)

| Controle | Por que fica | Compensação |
| :-- | :-- | :-- |
| `net.ipv4.ip_forward=0` | O Docker (MISP) precisa de roteamento | Firewall de entrada e `DOCKER-USER` |
| `AllowTcpForwarding no` | O acesso ao MISP é por túnel SSH | SSH só de rede privada e só com chave |
| `sudo` com senha | Deploy e ingestão usam `sudo -n` em automação | Log do `sudo` e auditd sobre sudoers |
| Docker `no-new-privileges` global | O MISP troca de usuário dentro do contêiner | Contêineres sem porta exposta fora da gestão |
| Validade de senha no usuário `almir` | Entra só por chave; senha vencida travaria a automação | `PasswordAuthentication no` (já estava; não foi mexido, por decisão anterior do usuário) |
| 13 pacotes não atualizados | Liberação gradual (*phased updates*) do próprio Ubuntu | `unattended-upgrades` instala quando liberar |

## O que este benchmark não cobre

- **CIS fora da amostra:** partições próprias para `/var`, `/var/log`, `/var/log/audit` e `/home` (exigem
  reparticionar); senha do GRUB (VM com console pelo Proxmox); controles de nível 2.
- **Outros sistemas da VM:** o TTX v2 (porta 8081) ganhou o TLS e o `server_tokens` globais, mas não os cabeçalhos
  nem a CSP do painel; o MISP não foi auditado por dentro.
- **Cloudflare:** não há acesso daqui. Conferir que não existe regra "Cache Everything" para `score.cecyber.com` e
  avaliar WAF e *rate limiting* na borda.

## Pendências recomendadas, por prioridade

1. **Alerta ativo** (A09): o sentinela com Telegram desenhado em setembro, que ficou pausado. Hoje só o log registra
   falhas, inclusive as do AIDE.
2. **Contas nomeadas:** trocar as contas genéricas `admin`, `consultor` e `visitante` por pessoas.
3. **MFA**, quando entrar no escopo.
4. Checagem de senha contra listas de vazamento e SBOM do build.

## Como reproduzir

```bash
ssh ttx && cd ~/panorama-repo/dashboard/deploy/hardening
sudo ./verificar.sh
```

Testes da aplicação (em `dashboard/`): `python3 -m unittest discover -s auth -t .` (65 testes, incluindo um para cada
achado da revisão), `node --test tests/*.test.mjs` e o teste de tela por perfil (`tests/tela-por-perfil.jsx`).
