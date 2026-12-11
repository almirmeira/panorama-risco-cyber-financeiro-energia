#!/usr/bin/env bash
#
# deploy-vm41.sh — publica a edição "financeiro" do dashboard em score.cecyber.com
#
# Roda na própria VM 41 (almir-projeto-vm1) via cron, sem depender de nenhuma
# máquina externa estar ligada. Fluxo: git pull da main → npm ci → build da
# edição financeiro → backup do que está no ar → publicação → smoke test →
# rollback automático se o smoke test falhar.
#
# Cadência: o cron dispara todo dia às 23:59 (America/Sao_Paulo) e o script só
# publica se a main tiver commit novo — caso contrário sai em segundos, sem
# build e sem tocar no que está no ar.
#
# ATENÇÃO ao editar o crontab: a VM roda em UTC e o cron do Ubuntu NÃO suporta
# fuso por usuário — `man 5 crontab`, seção LIMITATIONS: "Even if a user
# specifies the TZ environment variable in his crontab this will affect only
# the commands executed in the crontab, not the execution of the crontab tasks
# themselves". Ou seja, CRON_TZ/TZ no crontab NÃO muda o horário de disparo
# (verificado empiricamente nesta VM). Por isso a entrada é `59 2 * * *` em
# UTC, que equivale a 23:59 em São Paulo — o Brasil não adota horário de verão
# desde 2019 (Decreto 9.772/2019), então o deslocamento UTC-3 é fixo o ano
# todo. Os horários deste log são convertidos para São Paulo explicitamente.
#
# Por que a verificação é diária se o refresh é a cada 3 dias: o refresh de
# pesquisa roda no agente em nuvem, cujo cron só entende "*/3" no campo
# dia-do-mês — e esse campo reinicia a cada mês (31/08 -> 01/09 dá 1 dia, não
# 3). Com as duas pontas em relógios de 3 dias independentes, elas sairiam de
# fase na virada de mês e uma pesquisa nova poderia esperar até 2 dias para ir
# ao ar. Verificando toda noite, a publicação acompanha o refresh sem atraso,
# qualquer que seja o dia em que ele caia. O trabalho pesado (pesquisa, PR,
# merge) continua acontecendo a cada 3 dias, na nuvem.
#
# Uso:
#   ./deploy-vm41.sh            # publica só se houver commit novo na main
#   ./deploy-vm41.sh --force    # reconstrói e publica mesmo sem commit novo
#
set -euo pipefail
# O CIS põe UMASK 027 no login.defs; o build tem de sair legível pelo nginx
# (www-data) mesmo assim. As permissões da publicação também são fixadas no
# rsync, que senão copiaria o modo de origem.
umask 022

REPO_DIR="$HOME/panorama-repo"
DASH_DIR="$REPO_DIR/dashboard"
WEB_ROOT="/var/www/panorama-financeiro"
BACKUP_DIR="/var/www/.backups"
STATE_FILE="$HOME/.panorama-deploy-state"
LOG_FILE="$HOME/deploy-panorama.log"
LOCK_FILE="/tmp/panorama-deploy.lock"
SMOKE_URL="https://127.0.0.1:8080/"
KEEP_BACKUPS=5

FORCE=0
[ "${1:-}" = "--force" ] && FORCE=1

ESPACO_MINIMO_MB="${ESPACO_MINIMO_MB:-1024}"   # abaixo disto o build e o git nem começam

log() { printf '%s | %s\n' "$(TZ=America/Sao_Paulo date '+%Y-%m-%d %H:%M:%S %Z')" "$*" | tee -a "$LOG_FILE"; }
die() { log "ERRO: $*"; exit 1; }

# Uma execução por vez — o build e o rsync não podem se sobrepor.
exec 9>"$LOCK_FILE"
flock -n 9 || { log "outra execução em andamento; abortando"; exit 0; }

log "=== início do ciclo de atualização ==="

# --- 0. Espaço em disco --------------------------------------------------------
# Em 2026-08-14 o disco da VM encheu (a tabela audit_logs do MISP passou de
# 9 GB) e este script passou dois dias falhando com "git reset falhou" — uma
# mensagem que não aponta para a causa nenhuma vez. Checar antes e dizer o
# número transforma dois dias de painel congelado em uma linha de log óbvia.
ESPACO_MB="$(df -Pm / | awk 'NR==2 {print $4}')"
log "espaço livre em /: ${ESPACO_MB} MB"
if [ "${ESPACO_MB:-0}" -lt "$ESPACO_MINIMO_MB" ]; then
  # `sudo -n` porque o cron roda sem tty; sem privilégio o du não enxerga
  # /var/lib/docker (justamente onde mora o banco do MISP, o suspeito nº 1) e
  # relataria 242 MB onde há 12 GB — pior que não relatar nada.
  OCUPANTES="$(sudo -n du -xh --max-depth=1 /var/lib 2>/dev/null | sort -rh | head -4 | tr '\n' ' ')"
  [ -n "$OCUPANTES" ] || OCUPANTES="(sem privilégio para medir /var/lib)"
  die "disco quase cheio (${ESPACO_MB} MB livres, mínimo ${ESPACO_MINIMO_MB} MB). Maiores ocupantes: ${OCUPANTES}"
fi

# --- 1. Atualiza o repositório ------------------------------------------------
cd "$REPO_DIR"
git fetch --quiet origin main || die "git fetch falhou (deploy key ou rede)"
COMMIT_ANTES="$(git rev-parse HEAD)"
git reset --hard --quiet origin/main || die "git reset falhou"
COMMIT_AGORA="$(git rev-parse HEAD)"

if [ "$COMMIT_ANTES" != "$COMMIT_AGORA" ]; then
  log "repo atualizado: ${COMMIT_ANTES:0:7} -> ${COMMIT_AGORA:0:7} ($(git log -1 --format=%s))"
  # O serviço de login roda direto do repo e não relê o código sozinho.
  if ! git diff --quiet "$COMMIT_ANTES" "$COMMIT_AGORA" -- dashboard/auth; then
    sudo -n systemctl restart panorama-auth && log "serviço de login reiniciado (dashboard/auth mudou)" \
      || log "AVISO: não consegui reiniciar o panorama-auth"
  fi
else
  log "repo já na main mais recente (${COMMIT_AGORA:0:7})"
fi

# Nada mudou e o que está no ar já é deste commit: não há o que publicar.
COMMIT_NO_AR="$(cat "$STATE_FILE" 2>/dev/null || echo none)"
if [ "$FORCE" -eq 0 ] && [ "$COMMIT_AGORA" = "$COMMIT_NO_AR" ]; then
  log "nada a publicar — no ar já está o commit ${COMMIT_AGORA:0:7}"
  log "=== fim do ciclo (sem mudança) ==="
  exit 0
fi

# --- 2. Build da edição financeiro -------------------------------------------
cd "$DASH_DIR"
if [ ! -d node_modules ] || [ package-lock.json -nt node_modules ]; then
  log "instalando dependências (npm ci)"
  # --ignore-scripts: nenhum postinstall de dependência roda nesta VM (o
  # usuário do build tem sudo). Medido: o build não precisa de nenhum.
  npm ci --ignore-scripts --silent --no-audit --no-fund >>"$LOG_FILE" 2>&1 || die "npm ci falhou"
fi

log "buildando edição financeiro"
rm -rf dist
VITE_EDITION=financeiro npm run build >>"$LOG_FILE" 2>&1 || die "build falhou"

# Um build que "passou" mas gerou lixo não pode chegar ao ar.
[ -f dist/index.html ] || die "build sem dist/index.html"
BUNDLE="$(find dist/assets -name '*.js' -size +100k | head -1)"
[ -n "$BUNDLE" ] || die "build sem bundle JS plausível (>100k)"
grep -q 'Painel Executivo' dist/index.html || die "dist/index.html não parece o painel"
log "build ok — $(du -sh dist | cut -f1) em dist/"

# --- 3. Backup do que está no ar ---------------------------------------------
TS="$(TZ=America/Sao_Paulo date +%Y%m%d-%H%M)"
BACKUP_PATH="$BACKUP_DIR/panorama-financeiro-$TS"
sudo mkdir -p "$BACKUP_DIR"
sudo rm -rf "$BACKUP_PATH"
sudo cp -a "$WEB_ROOT" "$BACKUP_PATH"
log "backup em $BACKUP_PATH"

# --- 4. Publicação ------------------------------------------------------------
sudo rsync -a --delete --chmod=D755,F644 dist/ "$WEB_ROOT/"
sudo chown -R root:root "$WEB_ROOT"
log "publicado em $WEB_ROOT"

# --- 5. Smoke test (com rollback automático) ---------------------------------
# Desde 2026-12-11 o painel exige login. O smoke test entra com uma sessão
# técnica de 2 minutos emitida pelo próprio serviço de login (mesma chave), e
# confere à parte que, SEM sessão, o painel manda para o login.
TOKEN="$(cd "$DASH_DIR" && python3 -m auth token-tecnico 2>/dev/null || true)"
[ -n "$TOKEN" ] || log "AVISO: não consegui emitir a sessão técnica (dashboard/auth)"
# O token vai pela entrada padrão (printf é builtin): em argumento do curl ele
# ficaria visível no `ps` de qualquer usuário da VM durante o teste.
com_sessao() { printf 'Cookie: __Host-panorama_sessao=%s\n' "$TOKEN" | curl -sk -H @- "$@"; }
HTTP="$(com_sessao -o /dev/null -w '%{http_code}' --max-time 20 "$SMOKE_URL" || echo 000)"
ASSET="$(basename "$BUNDLE")"
ASSET_HTTP="$(com_sessao -o /dev/null -w '%{http_code}' --max-time 30 "${SMOKE_URL}assets/$ASSET" || echo 000)"

if [ "$HTTP" != "200" ] || [ "$ASSET_HTTP" != "200" ]; then
  log "SMOKE TEST FALHOU (index=$HTTP, asset=$ASSET_HTTP) — revertendo"
  sudo rsync -a --delete "$BACKUP_PATH/" "$WEB_ROOT/"
  sudo systemctl reload nginx || true
  die "deploy revertido para o backup $TS"
fi
log "smoke test ok (index=$HTTP, asset=$ASSET_HTTP)"

ANONIMO="$(curl -sk -o /dev/null -w '%{http_code} %{redirect_url}' --max-time 20 "$SMOKE_URL" || echo 000)"
case "$ANONIMO" in
  302\ */login*) log "login exigido ok (sem sessão: $ANONIMO)" ;;
  *) # Sem gravar o estado: o ciclo seguinte tenta de novo e volta a registrar o erro.
     die "o painel respondeu SEM login ($ANONIMO) — conferir nginx e panorama-auth" ;;
esac

# --- 6. Estado e limpeza ------------------------------------------------------
echo "$COMMIT_AGORA" > "$STATE_FILE"
# Mantém apenas os N backups mais recentes.
sudo sh -c "ls -1dt $BACKUP_DIR/panorama-financeiro-* 2>/dev/null | tail -n +$((KEEP_BACKUPS + 1)) | xargs -r rm -rf"

# --- 7. Auto-atualização do próprio script ------------------------------------
# O cron chama a cópia estável em ~/deploy-panorama.sh, não o arquivo do repo:
# editar um script em execução corrompe o que o bash ainda vai ler. Por isso a
# sincronização acontece aqui no fim, valendo para o ciclo seguinte.
SELF_REPO="$DASH_DIR/deploy/deploy-vm41.sh"
SELF_CRON="$HOME/deploy-panorama.sh"
if ! cmp -s "$SELF_REPO" "$SELF_CRON"; then
  cp "$SELF_REPO" "$SELF_CRON" && chmod +x "$SELF_CRON"
  log "script de deploy atualizado a partir do repo (vale no próximo ciclo)"
fi

log "=== fim do ciclo — no ar: ${COMMIT_AGORA:0:7} ==="
