# Hardening da VM 41 (score.cecyber.com)

Relatório do benchmark e das decisões:
[`docs/seguranca/2026-12-11-benchmark-hardening.md`](../../../docs/seguranca/2026-12-11-benchmark-hardening.md).

| Arquivo | O que é |
| :-- | :-- |
| `verificar.sh` | **mede** (só leitura): CIS Ubuntu 24.04 L1, CIS NGINX, CIS Docker, cabeçalhos e TLS do painel |
| `aplicar.sh` | **aplica**, por etapa e de forma idempotente |
| `firewall.sh` | filtro de entrada (cadeia `HOST-IN`), persistido pelo `netfilter-persistent` |
| `regras-auditd.sh` | gera as regras do auditd do CIS |
| `arquivos/` | sysctl, sshd, sudoers, journald, pwquality, faillock, modprobe, tmp.mount, AIDE, Docker |
| `../nginx-*.conf` | hardening global do nginx, cabeçalhos OWASP, CSP do painel e o servidor do painel |

```bash
ssh ttx
cd ~/panorama-repo/dashboard/deploy/hardening
sudo ./verificar.sh                  # benchmark; termina com OK= FALHA= EXCEÇÃO=
sudo ./aplicar.sh <etapa>            # sistema | ssh | firewall | pam | auditd | aide | nginx | docker | atualizar
```

**Etapas que podem trancar o acesso** (`ssh`, `firewall`, `pam`) armam um retorno automático em 10 min. Prove o
acesso por uma conexão SSH **nova** e só então desarme: `sudo systemctl stop retorno-<etapa>.timer`. Mantenha uma
sessão canário aberta enquanto isso.

## O que mudou no jeito de operar

- **Firewall:** só o túnel Cloudflare (192.168.20.3) e a gestão (10.0.200.0/24, 172.16.90.0/24) chegam às portas
  8080/8081; SSH só de rede privada; a porta 80 não é mais servida. Nova origem? Edite `firewall.sh` e rode a etapa.
  **Não instale o `ufw`**: ele conflita com o `iptables-persistent`, e foi essa troca que deixou a VM sem filtro
  entre 23/10 e 11/12/2026.
- **auditd em modo imutável (`-e 2`):** mudar regra exige reboot.
- **`/tmp` com `noexec`:** ferramenta que tente executar algo de `/tmp` falha; use `/var/tmp` ou o diretório do projeto.
- **`umask 027`** para logins novos: o deploy fixa `umask 022` e as permissões do `rsync` para o nginx conseguir ler.
- **Senhas locais:** mínimo de 14 caracteres e 4 classes; 5 erros trancam por 15 min (`faillock --user X --reset`
  destrava). O acesso do `almir` é por chave e não passa por isso.
- **Docker com `live-restore`:** atualizar o Docker não derruba o MISP. Os limites de log só valem para contêineres
  **recriados**. Não recrie o `misp-core` sem reaplicar o patch do PHP2Shell (ver memória do MISP).
