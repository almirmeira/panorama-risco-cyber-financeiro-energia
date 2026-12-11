#!/usr/bin/env bash
# aplicar.sh — hardening da VM 41 (score.cecyber.com), por etapas e idempotente.
# Medir antes e depois com verificar.sh. Uso: sudo ./aplicar.sh <etapa>
#   sistema | ssh | firewall | pam | auditd | aide | nginx | docker | atualizar
#
# Etapas que podem trancar o acesso (ssh, firewall, pam) armam um RETORNO
# automático em 10 min (systemd-run) que restaura o backup. Depois de provar,
# por uma conexão SSH NOVA, que o acesso continua, desarme:
#   sudo systemctl stop retorno-<etapa>.timer
# Regras da casa (memória de incidentes): nunca editar common-auth à mão (só
# pam-auth-update); não mexer em PasswordAuthentication; sessão canário aberta.
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
ARQ="$AQUI/arquivos"
DEPLOY="$(dirname "$AQUI")"
BK="/root/hardening-backups/$(date +%Y%m%d-%H%M%S)"
log() { printf '%s | %s\n' "$(date '+%F %T')" "$*"; }
backup() { mkdir -p "$BK"; for f in "$@"; do [ -e "$f" ] && cp -a --parents "$f" "$BK/"; done; return 0; }
armar_retorno() { # etapa comando
  systemctl stop "retorno-$1.timer" 2>/dev/null || true
  systemd-run --quiet --unit="retorno-$1" --on-active=10m /bin/sh -c "$2"
  log "RETORNO armado para daqui a 10 min (retorno-$1). Prove o acesso por conexão nova e desarme:"
  log "    sudo systemctl stop retorno-$1.timer"
}
[ "$(id -u)" = 0 ] || { echo "rode com sudo"; exit 1; }

etapa_sistema() {
  backup /etc/login.defs /etc/fstab /etc/issue /etc/issue.net
  install -m 644 "$ARQ/60-cis-sysctl.conf" /etc/sysctl.d/60-cis.conf
  install -m 644 "$ARQ/60-cis-modprobe.conf" /etc/modprobe.d/60-cis.conf
  install -m 644 "$ARQ/60-cis-limits.conf" /etc/security/limits.d/60-cis.conf
  install -m 644 "$ARQ/issue.net" /etc/issue.net && install -m 644 "$ARQ/issue.net" /etc/issue
  chmod 600 /etc/crontab && chmod 700 /etc/cron.hourly /etc/cron.daily /etc/cron.weekly /etc/cron.monthly /etc/cron.d
  chmod 600 /etc/ssh/sshd_config
  install -d -m 755 /etc/systemd/journald.conf.d && install -m 644 "$ARQ/60-cis-journald.conf" /etc/systemd/journald.conf.d/60-cis.conf
  systemctl restart systemd-journald
  # Vale para contas novas. O almir NÃO recebe validade de senha: entra só por
  # chave, e senha vencida faria o sshd exigir troca e travar a automação.
  sed -i -E 's/^PASS_MAX_DAYS.*/PASS_MAX_DAYS\t365/; s/^PASS_MIN_DAYS.*/PASS_MIN_DAYS\t1/; s/^UMASK.*/UMASK\t\t027/' /etc/login.defs
  install -m 440 "$ARQ/60-cis-sudoers" /etc/sudoers.d/60-cis && visudo -cq || { rm -f /etc/sudoers.d/60-cis; log "sudoers inválido, removido"; return 1; }
  # apport: além de ser o relator de falhas, ele recoloca fs.suid_dumpable=2 a cada boot.
  for s in ModemManager udisks2 upower multipathd multipathd.socket apport; do systemctl disable --now "$s" 2>/dev/null || true; systemctl mask "$s" 2>/dev/null || true; done
  grep -qE '^\S+\s+/dev/shm\s' /etc/fstab || echo 'tmpfs /dev/shm tmpfs defaults,rw,nosuid,nodev,noexec,relatime 0 0' >> /etc/fstab
  mount -o remount /dev/shm
  sysctl -q --system
  # /tmp em tmpfs: ativado no próximo boot (montar agora esconderia arquivos em uso).
  install -m 644 "$ARQ/tmp.mount" /etc/systemd/system/tmp.mount && systemctl daemon-reload && systemctl enable tmp.mount
  log "sistema ok (/tmp em tmpfs vale após o reboot)"
}

etapa_ssh() {
  backup /etc/ssh/sshd_config.d
  install -m 600 "$ARQ/00-cis-sshd.conf" /etc/ssh/sshd_config.d/00-cis.conf
  if ! sshd -t; then rm -f /etc/ssh/sshd_config.d/00-cis.conf; log "sshd -t falhou, revertido"; return 1; fi
  armar_retorno ssh "rm -f /etc/ssh/sshd_config.d/00-cis.conf; systemctl reload ssh"
  systemctl reload ssh
  log "ssh recarregado; a sessão atual continua (o sshd não derruba conexões abertas)"
}

etapa_firewall() {
  iptables-save > "$BK.iptables.antes" 2>/dev/null || { mkdir -p "$(dirname "$BK")"; iptables-save > "$BK.iptables.antes"; }
  "$DEPLOY/hardening/firewall.sh"
  armar_retorno firewall "iptables -D INPUT -j HOST-IN; iptables -F HOST-IN; iptables -X HOST-IN; netfilter-persistent save"
}

etapa_pam() {
  backup /etc/pam.d /usr/share/pam-configs /etc/security/faillock.conf
  DEBIAN_FRONTEND=noninteractive apt-get install -y -q libpam-pwquality pamtester >/dev/null
  install -d -m 755 /etc/security/pwquality.conf.d && install -m 644 "$ARQ/60-cis-pwquality.conf" /etc/security/pwquality.conf.d/60-cis.conf
  install -m 644 "$ARQ/60-cis-faillock.conf" /etc/security/faillock.conf
  install -m 644 "$ARQ/pam-config-faillock" /usr/share/pam-configs/faillock
  install -m 644 "$ARQ/pam-config-faillock_notify" /usr/share/pam-configs/faillock_notify
  armar_retorno pam "rm -rf /etc/pam.d && cp -a $BK/etc/pam.d /etc/pam.d; rm -f /usr/share/pam-configs/faillock /usr/share/pam-configs/faillock_notify"
  DEBIAN_FRONTEND=noninteractive pam-auth-update --enable faillock faillock_notify pwquality --package
  # Prova com uma conta descartável: senha certa entra, 5 erradas trancam, a certa passa a falhar.
  local u=pamteste$$ s='Senha-de-Teste-9x!Q'
  useradd -M -s /usr/sbin/nologin "$u" && echo "$u:$s" | chpasswd
  echo "$s" | pamtester login "$u" authenticate >/dev/null 2>&1 && log "pam: senha certa entra" || { log "pam: SENHA CERTA FALHOU"; userdel "$u"; return 1; }
  for _ in 1 2 3 4 5; do echo errada | pamtester login "$u" authenticate >/dev/null 2>&1 || true; done
  if echo "$s" | pamtester login "$u" authenticate >/dev/null 2>&1; then log "pam: faillock NÃO trancou"; else log "pam: faillock trancou após 5 erros (ok)"; fi
  faillock --user "$u" --reset; userdel "$u"
}

etapa_auditd() {
  backup /etc/audit/rules.d
  # Vigilância de caminho repetida (mesmo caminho em outro arquivo, qualquer
  # chave) dá "Rule exists": o auditctl para ali e o "-e 2" do fim nunca é lido.
  local outros; outros=$(find /etc/audit/rules.d -name '*.rules' ! -name 50-cis.rules ! -name 99-finalize.rules -exec cat {} + 2>/dev/null)
  "$DEPLOY/hardening/regras-auditd.sh" | while IFS= read -r l; do
    if [[ "$l" == "-w "* ]]; then
      caminho=$(awk '{print $2}' <<<"$l"); caminho=${caminho%/}
      grep -qE -- "^-w ${caminho}/? " <<<"$outros" && continue
    fi
    printf '%s\n' "$l"
  done > /etc/audit/rules.d/50-cis.rules
  printf -- '-e 2\n' > /etc/audit/rules.d/99-finalize.rules
  augenrules --check >/dev/null 2>&1 || true
  augenrules --load
  if auditctl -R /etc/audit/audit.rules 2>&1 | grep -q "error in line"; then
    log "auditd: ERRO ao carregar — $(auditctl -R /etc/audit/audit.rules 2>&1 | grep 'error in line')"
  fi
  log "auditd: $(auditctl -l | wc -l) regras; modo $(auditctl -s | awk '/^enabled/{print $2}') (2 = imutável até o reboot)"
}

etapa_aide() {
  DEBIAN_FRONTEND=noninteractive apt-get install -y -q aide aide-common >/dev/null
  install -m 644 "$ARQ/aide-exclusoes.conf" /etc/aide/aide.conf.d/99_panorama_exclusoes
  systemctl enable dailyaidecheck.timer >/dev/null 2>&1 || true
  # A base inicial leva minutos: roda em segundo plano.
  systemd-run --quiet --unit=aide-init /bin/sh -c 'aideinit -y -f >/var/log/aide-init.log 2>&1'
  log "aide: base inicial em construção (journalctl -u aide-init)"
}

etapa_nginx() {
  backup /etc/nginx
  install -m 644 "$DEPLOY/nginx-hardening.conf" /etc/nginx/conf.d/00-hardening.conf
  install -m 644 "$DEPLOY/nginx-cabecalhos.conf" /etc/nginx/snippets/cabecalhos-seguranca.conf
  install -m 644 "$DEPLOY/nginx-csp.conf" /etc/nginx/snippets/csp-painel.conf
  install -m 644 "$DEPLOY/nginx-score.conf" /etc/nginx/sites-available/score
  # Diretiva repetida no mesmo contexto http derruba o nginx -t: comenta no
  # nginx.conf toda diretiva que o 00-hardening.conf passa a definir.
  for d in $(grep -oE '^[a-z_]+' "$DEPLOY/nginx-hardening.conf" | sort -u); do
    sed -i -E "s/^(\s*)($d\s)/\1# (CIS, ver conf.d\/00-hardening.conf) \2/" /etc/nginx/nginx.conf
  done
  rm -f /etc/nginx/sites-enabled/default
  if nginx -t 2>/dev/null; then systemctl reload nginx; log "nginx recarregado"
  else nginx -t || true; rm -rf /etc/nginx && cp -a "$BK/etc/nginx" /etc/nginx; log "nginx -t falhou, revertido"; return 1; fi
}

etapa_docker() {
  backup /etc/docker
  install -m 644 "$ARQ/daemon.json" /etc/docker/daemon.json
  # SIGHUP: live-restore e os padrões de log são relidos sem reiniciar
  # contêineres. Recriar os do MISP perderia o patch aplicado na camada gravável.
  systemctl reload docker
  sleep 2; log "docker: live-restore=$(docker info -f '{{.LiveRestoreEnabled}}'), contêineres: $(docker ps -q | wc -l)"
}

etapa_atualizar() {
  DEBIAN_FRONTEND=noninteractive apt-get update -q >/dev/null
  DEBIAN_FRONTEND=noninteractive apt-get -y -q -o Dpkg::Options::=--force-confold -o Dpkg::Options::=--force-confdef full-upgrade
  [ -f /var/run/reboot-required ] && log "REBOOT NECESSÁRIO: $(cat /var/run/reboot-required.pkgs 2>/dev/null | tr '\n' ' ')" || true
}

"etapa_${1:?informe a etapa}"
