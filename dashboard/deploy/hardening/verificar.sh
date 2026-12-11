#!/usr/bin/env bash
# verificar.sh — benchmark da VM 41 (score.cecyber.com): controles do CIS Ubuntu
# 24.04 L1 Server, CIS NGINX, CIS Docker e cabeçalhos/TLS do painel (OWASP).
# Só leitura. Uso: sudo ./verificar.sh [--tsv]
# Saída: ID | OK/FALHA/EXCEÇÃO | controle | evidência
set -u
TSV=0; [ "${1:-}" = "--tsv" ] && TSV=1
OK=0; FALHA=0; EXC=0
r() { # id status controle evidencia
  case "$2" in OK) OK=$((OK+1));; FALHA) FALHA=$((FALHA+1));; *) EXC=$((EXC+1));; esac
  if [ $TSV -eq 1 ]; then printf '%s\t%s\t%s\t%s\n' "$1" "$2" "$3" "$4"
  else printf '%-8s %-7s %-58s %s\n' "$1" "$2" "$3" "$4"; fi
}
chk() { # id controle evidencia comando-de-teste [EXCEÇÃO-se-falhar]
  if eval "$4" >/dev/null 2>&1; then r "$1" OK "$2" "$3"; else r "$1" "${5:-FALHA}" "$2" "$3"; fi
}
sc() { sysctl -n "$1" 2>/dev/null; }
sshv() { sshd -T 2>/dev/null | awk -v k="$1" '$1==k{print $2}'; }
mnt() { findmnt -no OPTIONS "$1" 2>/dev/null; }
URL=https://127.0.0.1:8080

# --- 1. Sistema de arquivos ---------------------------------------------------
for m in cramfs freevxfs hfs hfsplus jffs2 udf usb-storage; do
  chk "1.1.1-$m" "módulo $m desabilitado" "$(modprobe -n -v $m 2>&1 | tail -1)" "modprobe -n -v $m 2>&1 | grep -qE 'install /bin/(false|true)'"
done
chk 1.1.2 "/tmp em partição própria com nodev,nosuid,noexec" "$(mnt /tmp || echo 'sem montagem própria')" "mnt /tmp | grep -q nodev && mnt /tmp | grep -q nosuid && mnt /tmp | grep -q noexec"
chk 1.1.3 "/dev/shm com nodev,nosuid,noexec" "$(mnt /dev/shm)" "mnt /dev/shm | grep -q nodev && mnt /dev/shm | grep -q nosuid && mnt /dev/shm | grep -q noexec"
# --- 1.2 Atualizações ----------------------------------------------------------
PEND=$(apt list --upgradable 2>/dev/null | grep -c upgradable)
chk 1.2.1 "sem atualizações pendentes" "$PEND pacotes" "[ $PEND -eq 0 ]"
chk 1.2.2 "atualização automática de segurança ligada" "$(grep -h Unattended /etc/apt/apt.conf.d/20auto-upgrades 2>/dev/null)" "grep -q 'Unattended-Upgrade \"1\"' /etc/apt/apt.conf.d/20auto-upgrades"
# --- 1.3 AppArmor / 1.4 boot / 1.5 processos -------------------------------------
chk 1.3.1 "AppArmor carregado" "$(aa-status 2>/dev/null | sed -n 2p)" "aa-status --enabled"
chk 1.5.1 "ASLR completo (randomize_va_space=2)" "$(sc kernel.randomize_va_space)" "[ \"$(sc kernel.randomize_va_space)\" = 2 ]"
chk 1.5.2 "ptrace restrito (yama>=1)" "$(sc kernel.yama.ptrace_scope)" "[ \"$(sc kernel.yama.ptrace_scope)\" -ge 1 ]"
chk 1.5.3 "core dump de setuid desligado (fs.suid_dumpable=0)" "$(sc fs.suid_dumpable)" "[ \"$(sc fs.suid_dumpable)\" = 0 ]"
chk 1.5.4 "core dumps limitados (hard core 0)" "$(grep -hs 'hard *core' /etc/security/limits.conf /etc/security/limits.d/* | head -1)" "grep -hqsE '^\*\s+hard\s+core\s+0' /etc/security/limits.conf /etc/security/limits.d/*"
chk 1.5.5 "relatório automático de erros (apport) desligado" "$(systemctl is-enabled apport 2>&1)" "! systemctl is-enabled -q apport 2>/dev/null"
chk 1.6.1 "aviso legal em /etc/issue.net" "$(head -c 60 /etc/issue.net 2>/dev/null | tr '\n' ' ')" "grep -qi 'autorizado' /etc/issue.net"
# --- 2. Serviços ---------------------------------------------------------------
for s in ModemManager udisks2 upower multipathd fwupd avahi-daemon cups rpcbind; do
  chk "2.1-$s" "serviço desnecessário $s parado" "$(systemctl is-active $s 2>/dev/null)" "! systemctl is-active -q $s"
done
chk 2.2.1 "sincronização de horário ativa" "$(timedatectl show -p NTPSynchronized --value)" "[ \"$(timedatectl show -p NTPSynchronized --value)\" = yes ]"
chk 2.3.1 "cron: /etc/crontab 600 root" "$(stat -c '%a %U' /etc/crontab)" "[ \"$(stat -c '%a' /etc/crontab)\" = 600 ]"
for d in cron.hourly cron.daily cron.weekly cron.monthly cron.d; do
  chk "2.3-$d" "cron: /etc/$d 700" "$(stat -c '%a' /etc/$d)" "[ \"$(stat -c '%a' /etc/$d)\" = 700 ]"
done
# --- 3. Rede -------------------------------------------------------------------
for k in net.ipv4.conf.all.send_redirects net.ipv4.conf.default.send_redirects net.ipv4.conf.all.accept_redirects net.ipv4.conf.default.accept_redirects net.ipv4.conf.all.secure_redirects net.ipv4.conf.default.secure_redirects net.ipv4.conf.all.accept_source_route; do
  chk "3.3-${k##*.conf.}" "$k=0" "$(sc $k)" "[ \"$(sc $k)\" = 0 ]"
done
chk 3.3.log "log de pacotes marcianos (log_martians=1)" "$(sc net.ipv4.conf.all.log_martians)" "[ \"$(sc net.ipv4.conf.all.log_martians)\" = 1 ]"
chk 3.3.syn "SYN cookies" "$(sc net.ipv4.tcp_syncookies)" "[ \"$(sc net.ipv4.tcp_syncookies)\" = 1 ]"
chk 3.3.rp "filtro de rota reversa (rp_filter>=1)" "$(sc net.ipv4.conf.all.rp_filter)" "[ \"$(sc net.ipv4.conf.all.rp_filter)\" -ge 1 ]"
chk 3.3.fwd "roteamento IPv4 desligado" "ip_forward=$(sc net.ipv4.ip_forward) (exigido pelo Docker)" "[ \"$(sc net.ipv4.ip_forward)\" = 0 ]" EXCEÇÃO
chk 3.4.1 "IPv6 desligado ou filtrado" "$(grep -o 'ipv6.disable=1' /proc/cmdline)" "grep -q 'ipv6.disable=1' /proc/cmdline"
chk 3.5.1 "firewall de entrada com negação por padrão" "$(iptables -S HOST-IN 2>/dev/null | tail -1 || echo 'sem cadeia HOST-IN')" "iptables -S INPUT | grep -q 'HOST-IN' && iptables -S HOST-IN | tail -1 | grep -q 'DROP'"
chk 3.5.2 "regras de firewall persistidas" "$(systemctl is-enabled netfilter-persistent 2>/dev/null)" "systemctl is-enabled -q netfilter-persistent && grep -q HOST-IN /etc/iptables/rules.v4"
chk 3.5.3 "portas do Docker contidas (DOCKER-USER)" "$(iptables -S DOCKER-USER | grep -c DROP) regras DROP" "iptables -S DOCKER-USER | grep -q DROP"
# --- 4/5. Acesso, autenticação ------------------------------------------------
chk 5.1.1 "sshd_config 600 root" "$(stat -c '%a %U' /etc/ssh/sshd_config)" "[ \"$(stat -c '%a' /etc/ssh/sshd_config)\" = 600 ]"
chk 5.1.2 "SSH: root não entra" "$(sshv permitrootlogin)" "[ \"$(sshv permitrootlogin)\" = no ]"
chk 5.1.3 "SSH: MaxAuthTries <= 4" "$(sshv maxauthtries)" "[ \"$(sshv maxauthtries)\" -le 4 ]"
chk 5.1.4 "SSH: X11Forwarding no" "$(sshv x11forwarding)" "[ \"$(sshv x11forwarding)\" = no ]"
chk 5.1.5 "SSH: LoginGraceTime <= 60" "$(sshv logingracetime)" "[ \"$(sshv logingracetime)\" -le 60 ]"
chk 5.1.6 "SSH: ClientAliveInterval 1-900" "$(sshv clientaliveinterval)" "[ \"$(sshv clientaliveinterval)\" -ge 1 ] && [ \"$(sshv clientaliveinterval)\" -le 900 ]"
chk 5.1.7 "SSH: sem MAC fraco (sha1/umac-64)" "$(sshv macs | tr ',' '\n' | grep -cE 'sha1|umac-64') fracos" "! sshv macs | grep -qE 'sha1|umac-64'"
chk 5.1.8 "SSH: banner de aviso" "$(sshv banner)" "[ \"$(sshv banner)\" != none ]"
chk 5.1.9 "SSH: MaxStartups 10:30:60" "$(sshv maxstartups)" "[ \"$(sshv maxstartups)\" = 10:30:60 ]"
chk 5.1.10 "SSH: MaxSessions <= 10" "$(sshv maxsessions)" "[ \"$(sshv maxsessions)\" -le 10 ]"
chk 5.1.11 "SSH: senha desligada (só chave)" "$(sshv passwordauthentication)" "[ \"$(sshv passwordauthentication)\" = no ]"
chk 5.1.12 "SSH: AllowTcpForwarding no" "$(sshv allowtcpforwarding) (usado para chegar ao MISP)" "[ \"$(sshv allowtcpforwarding)\" = no ]" EXCEÇÃO
chk 5.2.1 "sudo com pty (use_pty)" "$(grep -rhs use_pty /etc/sudoers /etc/sudoers.d | head -1)" "grep -rqs '^Defaults.*use_pty' /etc/sudoers /etc/sudoers.d"
chk 5.2.2 "sudo com log próprio" "$(grep -rhs logfile /etc/sudoers.d | head -1)" "grep -rqs '^Defaults.*logfile' /etc/sudoers /etc/sudoers.d"
chk 5.2.3 "sudo exige senha" "$(grep -rhs NOPASSWD /etc/sudoers.d | head -1) (automação do deploy usa sudo -n)" "! grep -rqs NOPASSWD /etc/sudoers /etc/sudoers.d" EXCEÇÃO
chk 5.3.1 "qualidade de senha (pam_pwquality)" "$(grep -c pwquality /etc/pam.d/common-password)" "grep -q pam_pwquality /etc/pam.d/common-password"
chk 5.3.2 "bloqueio por tentativas (pam_faillock)" "$(grep -c faillock /etc/pam.d/common-auth)" "grep -q pam_faillock /etc/pam.d/common-auth"
chk 5.4.1 "validade de senha padrão <= 365 dias" "$(awk '/^PASS_MAX_DAYS/{print $2}' /etc/login.defs)" "[ \"$(awk '/^PASS_MAX_DAYS/{print $2}' /etc/login.defs)\" -le 365 ]"
chk 5.4.2 "umask padrão 027" "$(awk '/^UMASK/{print $2}' /etc/login.defs)" "[ \"$(awk '/^UMASK/{print $2}' /etc/login.defs)\" = 027 ]"
chk 5.4.3 "só root com UID 0" "$(awk -F: '$3==0{print $1}' /etc/passwd | tr '\n' ' ')" "[ \"$(awk -F: '$3==0' /etc/passwd | wc -l)\" = 1 ]"
# --- 6. Log e auditoria ---------------------------------------------------------
chk 6.1.1 "journald persistente e comprimido" "$(grep -hsE '^(Storage|Compress)' /etc/systemd/journald.conf /etc/systemd/journald.conf.d/* | tr '\n' ' ')" "grep -hqs '^Storage=persistent' /etc/systemd/journald.conf /etc/systemd/journald.conf.d/*"
chk 6.2.1 "auditd ativo" "$(systemctl is-active auditd)" "systemctl is-active -q auditd"
for k in time-change logins perm_mod mounts session privileged kernel_modules access; do
  chk "6.2-$k" "auditd: regra $k" "$(auditctl -l 2>/dev/null | grep -cE "(key=|-k )$k")" "auditctl -l | grep -qE '(key=|-k )$k( |\$)'"
done
for c in /etc/passwd /etc/shadow /etc/group /etc/sudoers /etc/sudoers.d /var/log/sudo.log; do
  chk "6.2-w${c//\//_}" "auditd vigia $c" "$(auditctl -l 2>/dev/null | grep -- "-w $c" | head -1 | awk '{print $NF}')" "auditctl -l | grep -qE -- '-w $c/? '"
done
chk 6.2.e "auditd: regras imutáveis (-e 2)" "$(auditctl -s 2>/dev/null | awk '/^enabled/{print $2}')" "[ \"$(auditctl -s | awk '/^enabled/{print $2}')\" = 2 ]"
chk 6.3.1 "AIDE instalado e inicializado" "$(ls /var/lib/aide/aide.db 2>/dev/null || echo 'sem base')" "[ -s /var/lib/aide/aide.db ]"
chk 6.3.2 "AIDE verificado diariamente" "$(systemctl is-enabled dailyaidecheck.timer 2>/dev/null)" "systemctl is-enabled -q dailyaidecheck.timer"
chk 7.1.1 "/etc/shadow 640 ou mais restrito" "$(stat -c '%a' /etc/shadow)" "[ \"$(stat -c '%a' /etc/shadow)\" -le 640 ]"
WW=$(df --local -P | awk 'NR>1{print $6}' | xargs -I{} find {} -xdev -type f -perm -0002 2>/dev/null | grep -vE '^/(proc|sys)|^/var/lib/(docker|containerd)/' | wc -l)
chk 7.1.2 "nenhum arquivo gravável por todos" "$WW arquivos" "[ $WW -eq 0 ]"
# --- CIS NGINX -------------------------------------------------------------------
NG=$(nginx -T 2>/dev/null)
chk N2.5.1 "nginx: server_tokens off" "$(echo "$NG" | grep -E '^\s*server_tokens' | head -1 | xargs)" "echo \"\$NG\" | grep -qE '^\s*server_tokens off'"
chk N2.1 "nginx: site padrão removido" "$(ls /etc/nginx/sites-enabled | tr '\n' ' ')" "[ ! -e /etc/nginx/sites-enabled/default ]"
chk N4.1.4 "nginx: só TLS 1.2/1.3" "$(echo "$NG" | grep -E '^\s*ssl_protocols' | sort -u | tr -s ' ' | tr '\n' '|')" "! echo \"\$NG\" | grep -E '^\s*ssl_protocols' | grep -qE 'TLSv1(\.1)?( |;)'"
chk N4.1.5 "nginx: cifras fortes definidas" "$(echo "$NG" | grep -cE '^\s*ssl_ciphers') diretivas" "echo \"\$NG\" | grep -qE '^\s*ssl_ciphers'"
chk N2.4.3 "nginx: limite de corpo e tempo" "$(echo "$NG" | grep -cE 'client_body_timeout|client_header_timeout')" "echo \"\$NG\" | grep -qE 'client_body_timeout'"
chk N5.2 "nginx: limite de taxa (limit_req)" "$(echo "$NG" | grep -cE '^\s*limit_req_zone') zonas" "echo \"\$NG\" | grep -qE '^\s*limit_req_zone'"
chk N2.3 "nginx: conf 640 ou mais restrito / chave TLS 600" "$(stat -c '%a' /etc/nginx/ssl/ttx.key)" "[ \"$(stat -c '%a' /etc/nginx/ssl/ttx.key)\" = 600 ]"
# --- Cabeçalhos do painel (OWASP A05) ---------------------------------------------
T=$(cd /home/almir/panorama-repo/dashboard 2>/dev/null && sudo -u almir python3 -m auth token-tecnico 2>/dev/null)
H=$(curl -sk -D - -o /dev/null -H "Cookie: __Host-panorama_sessao=$T" $URL/ 2>/dev/null)
HL=$(curl -sk -D - -o /dev/null $URL/login 2>/dev/null)
for h in Strict-Transport-Security Content-Security-Policy X-Content-Type-Options Referrer-Policy Permissions-Policy X-Frame-Options; do
  chk "W-$h" "painel envia $h" "$(echo "$H" | grep -i "^$h:" | cut -c1-60 | tr -d '\r')" "echo \"\$H\" | grep -qi '^$h:'"
done
chk W-Server "painel não revela versão do servidor" "$(echo "$H" | grep -i '^server:' | tr -d '\r')" "! echo \"\$H\" | grep -qiE '^server:.*[0-9]'"
chk W-Login "tela de login com CSP e no-store" "$(echo "$HL" | grep -ciE '^(content-security-policy|cache-control: no-store)')" "[ \$(echo \"\$HL\" | grep -ciE '^(content-security-policy|cache-control: no-store)') -ge 2 ]"
chk W-Anon "painel exige login" "$(curl -sk -o /dev/null -w '%{http_code}' $URL/)" "[ \"$(curl -sk -o /dev/null -w '%{http_code}' $URL/)\" = 302 ]"
chk W-TLS10 "TLS 1.0 recusado" "$(echo | timeout 5 openssl s_client -tls1 -connect 127.0.0.1:8080 2>&1 | grep -oE 'Protocol *: *\S+|alert[^:]*' | head -1)" "! echo | timeout 5 openssl s_client -tls1 -connect 127.0.0.1:8080 2>/dev/null | grep -q 'Cipher is [A-Z]'"
# --- CIS Docker -------------------------------------------------------------------
DJ=/etc/docker/daemon.json
chk D2.x "docker: rotação de log dos contêineres" "$(grep -o '"max-size"[^,]*' $DJ 2>/dev/null || echo 'sem daemon.json')" "grep -q max-size $DJ"
chk D2.y "docker: live-restore" "$(grep -o '"live-restore"[^,}]*' $DJ 2>/dev/null)" "grep -q '\"live-restore\": *true' $DJ"
chk D2.z "docker: no-new-privileges padrão" "$(grep -o 'no-new-privileges[^,}]*' $DJ 2>/dev/null) (MISP precisa trocar de usuário)" "grep -q 'no-new-privileges\": *true' $DJ" EXCEÇÃO

echo "---"; echo "OK=$OK FALHA=$FALHA EXCEÇÃO=$EXC"
