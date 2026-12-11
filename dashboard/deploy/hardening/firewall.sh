#!/usr/bin/env bash
# firewall.sh — filtro de entrada da VM 41 (CIS Ubuntu 24.04 §4). Idempotente.
#
# Por que iptables e não ufw: o ufw existia, mas instalar o iptables-persistent
# (para guardar a contenção do Docker, 23/10/2026) DESINSTALA o ufw por conflito
# de pacote — e a VM ficou sem filtro nenhum até 11/12/2026, com as cadeias do
# ufw vazias dando a impressão contrária. Fica tudo numa cadeia própria,
# HOST-IN, persistida pelo netfilter-persistent junto com a DOCKER-USER.
#
# Origens (medidas em 11/12/2026, não supostas):
#   192.168.20.3   gateway do túnel Cloudflare (set_real_ip_from no nginx) -> 8080/8081
#   10.0.200.0/24  rede de gestão (de onde chegam o SSH e os testes)       -> 22, 8080, 8081
#   172.16.90.0/24 a própria rede da VM                                    -> 22, 8080, 8081
# A porta 80 (site padrão) deixa de ser servida. As portas do MISP (8082/8443)
# são do Docker e passam pela FORWARD/DOCKER-USER, não pela INPUT.
set -euo pipefail
TUNEL=192.168.20.3
GESTAO="10.0.200.0/24,172.16.90.0/24"
SSH_DE="10.0.0.0/8,172.16.0.0/12,192.168.0.0/16"

iptables -N HOST-IN 2>/dev/null || iptables -F HOST-IN
iptables -A HOST-IN -i lo -j ACCEPT
iptables -A HOST-IN -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
iptables -A HOST-IN -m conntrack --ctstate INVALID -j DROP
iptables -A HOST-IN -i docker0 -j ACCEPT
iptables -A HOST-IN -i br-+ -j ACCEPT
iptables -A HOST-IN -p icmp --icmp-type echo-request -m limit --limit 5/s -j ACCEPT
iptables -A HOST-IN -p icmp -m icmp --icmp-type destination-unreachable -j ACCEPT
iptables -A HOST-IN -p icmp -m icmp --icmp-type time-exceeded -j ACCEPT
iptables -A HOST-IN -p udp --sport 67 --dport 68 -j ACCEPT
iptables -A HOST-IN -p tcp --dport 22 -s "$SSH_DE" -j ACCEPT
iptables -A HOST-IN -p tcp -m multiport --dports 8080,8081 -s "$TUNEL" -j ACCEPT
iptables -A HOST-IN -p tcp -m multiport --dports 8080,8081 -s "$GESTAO" -j ACCEPT
iptables -A HOST-IN -m limit --limit 6/min -j LOG --log-prefix "HOST-IN descartado: " --log-level 4
iptables -A HOST-IN -j DROP
iptables -C INPUT -j HOST-IN 2>/dev/null || iptables -A INPUT -j HOST-IN
netfilter-persistent save >/dev/null 2>&1
echo "firewall: $(iptables -S HOST-IN | wc -l) regras em HOST-IN, persistidas"
