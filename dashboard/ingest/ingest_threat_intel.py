#!/usr/bin/env python3
"""
Ponte de ingestão: MISP -> threat-live.json (camada operacional do painel).

Lê indicadores da instância MISP da CECyber, aplica o recorte financeiro
definido em taxonomia-financeira.json, descarta tudo que não for TLP
publicável e escreve um JSON estático que o painel consome em tempo de
execução. O painel continua sem backend: quem fala com o MISP é este script.

Fontes:
  - MISP (primária)  — a instância local, que por sua vez sincroniza os feeds
                       abertos (CIRCL OSINT, abuse.ch, botvrij).
  - ThreatFox (complementar) — a API traz o nome da família de
                       malware de forma muito mais confiável que o texto livre
                       dos atributos MISP, e é dele que sai o recorte por
                       família bancária. Sem ele, o recorte financeiro fica
                       cego para a maior parte dos IoCs. Exige a variável de
                       ambiente ABUSECH_AUTH_KEY (ver README.md).

Uso:
    ./ingest_threat_intel.py [--saida CAMINHO] [--dias N] [--sem-misp]

Sai com código 0 mesmo em degradação parcial (uma fonte fora do ar): o painel
prefere dado parcial rotulado a tela vazia. Só falha se NENHUMA fonte
responder, para não sobrescrever um JSON bom com um vazio.
"""

import argparse
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

AQUI = os.path.dirname(os.path.abspath(__file__))
TAXONOMIA = os.path.join(AQUI, "taxonomia-financeira.json")

# O abuse.ch encerrou em 2026-10-21 os exports anônimos (HTTP 410): tudo passou a
# exigir uma Auth-Key gratuita. Entre a API e os novos exports, usamos a API
# porque nela a chave viaja no cabeçalho; nos exports ela faz parte da URL, e URL
# acaba em log.
THREATFOX_URL = "https://threatfox-api.abuse.ch/api/v1/"
THREATFOX_DIAS_MAX = 7      # teto do get_iocs; o resto da janela vem da memória local
# Endpoint setorial, não o /recentvictims. O "recentes" devolve as 100 últimas
# vítimas de TODOS os setores, o que na prática cobre uns 3 dias e rende meia
# dúzia de casos financeiros — anunciar isso como janela de 90 dias seria
# falso. O arquivo setorial traz o histórico completo do setor (1.751 casos
# desde 2017), do qual recortamos a janela de verdade.
RANSOMWARE_LIVE_URL = "https://api.ransomware.live/v2/sectorvictims/Financial%20Services"
# Recorte por PAÍS, complementar ao setorial acima. Existe porque o recorte
# financeiro global quase não tem Brasil: 15 vítimas financeiras brasileiras em
# todo o arquivo desde 2017, sendo 1 nos últimos 90 dias. Quem abre o painel no
# Brasil concluía, com razão, que "os ataques recentes não aparecem aqui" — e o
# que faltava não era o dado, era a consulta. Pelo país são 530 vítimas, 68 nos
# últimos 90 dias e 7 na última semana.
RANSOMWARE_LIVE_BR_URL = "https://api.ransomware.live/v2/countryvictims/BR"
# A API limita 1 requisição por minuto por origem e responde
# {"message": "1 per 1 minute"} quando estoura — com HTTP 200, não 429, então
# só o corpo denuncia. Como consultamos dois endpoints por ciclo, a pausa é
# obrigatória; o timer roda a cada 20 minutos, então ela não atrasa nada.
RANSOMWARE_LIVE_PAUSA_S = 65
KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
TIMEOUT = 45
UA = "CECyber-Panorama-Financeiro/1.0 (+https://score.cecyber.com)"

# Domínios de topo e marcadores que sugerem alvo brasileiro. Usado apenas para
# ROTULAR (bandeira "brasil"), nunca para decidir se um IoC é financeiro —
# essa decisão é sempre da taxonomia.
MARCADORES_BR = (".br", "brasil", "brazil")


def log(msg):
    print(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} | {msg}", file=sys.stderr)


def carregar_taxonomia():
    with open(TAXONOMIA, encoding="utf-8") as fh:
        return json.load(fh)


def normalizar_familia(bruto):
    """'win.grandoreiro' / 'Grandoreiro v2' -> 'grandoreiro'."""
    if not bruto:
        return ""
    s = bruto.lower()
    s = re.sub(r"^(win|elf|osx|apk|js|vbs|doc|xls)\.", "", s)
    return re.sub(r"[^a-z0-9]", "", s)


def defang(valor, tipo):
    """Neutraliza o indicador para exibição pública.

    Publicar IoC clicável numa página aberta é como distribuir a amostra: quem
    lê o painel é executivo, não analista de SOC. Defang é a convenção da área
    para citar indicador sem torná-lo acionável por acidente.
    """
    if tipo in ("url", "domain", "hostname", "ip", "ip:port", "ip-dst", "ip-src"):
        valor = valor.replace("http://", "hxxp://").replace("https://", "hxxps://")
        valor = re.sub(r"\.(?=[^.]*$)", "[.]", valor, count=1) if "." in valor else valor
    return valor


def buscar_json(url, headers=None, dados=None):
    req = urllib.request.Request(url, data=dados, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


# --------------------------------------------------------------------------
# Fontes
# --------------------------------------------------------------------------

def coletar_threatfox(dias, chave, memoria):
    """API do ThreatFox. Traz família de malware confiável.

    A API só devolve os últimos 7 dias e o painel anuncia uma janela de 14. Para
    o número não encolher em silêncio, cada coleta é somada à 'memoria' local,
    que guarda os itens até saírem da janela. Ela complementa uma coleta que deu
    certo; nunca substitui uma que falhou — fonte fora do ar tem de aparecer.
    """
    if not chave:
        raise RuntimeError("a fonte passou a exigir chave de acesso (ainda não configurada)")
    try:
        bruto = buscar_json(
            THREATFOX_URL,
            headers={"Auth-Key": chave, "Content-Type": "application/json"},
            dados=json.dumps({"query": "get_iocs",
                              "days": min(dias, THREATFOX_DIAS_MAX)}).encode(),
        )
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise RuntimeError(f"a fonte recusou a chave de acesso (HTTP {e.code})") from e
        raise
    # A API também relata erro no corpo, com HTTP 200. Sem esta checagem, uma
    # recusa viraria "0 indicadores" com status ok.
    estado = bruto.get("query_status") if isinstance(bruto, dict) else None
    entradas = bruto.get("data") if estado == "ok" else []
    if estado not in ("ok", "no_result") or not isinstance(entradas, list):
        raise RuntimeError(f"resposta inesperada da API ({estado or 'sem query_status'})")

    try:
        with open(memoria, encoding="utf-8") as fh:
            guardados = json.load(fh)
        if not isinstance(guardados, dict):
            guardados = {}
    except (OSError, ValueError):
        guardados = {}
    guardados.update({str(e.get("id")): e for e in entradas})

    corte = datetime.now(timezone.utc) - timedelta(days=dias)
    saida, vigentes = [], {}
    for id_, e in guardados.items():
        visto = (e.get("first_seen") or "").removesuffix(" UTC")
        try:
            quando = datetime.strptime(visto, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        if quando < corte:
            continue
        vigentes[id_] = e
        saida.append({
            "valor": e.get("ioc") or "",
            "tipo": e.get("ioc_type") or "desconhecido",
            "familiaBruta": e.get("malware_printable") or e.get("malware") or "",
            "ameaca": e.get("threat_type") or "",
            "primeiraObs": quando.isoformat(),
            "confianca": e.get("confidence_level"),
            "tags": e.get("tags") or [],
            "fonte": "ThreatFox (abuse.ch)",
            # Indicador público, sem marcação TLP na fonte; tratamos como
            # TLP:CLEAR de forma explícita.
            "tlp": "tlp:clear",
        })

    try:
        os.makedirs(os.path.dirname(memoria), exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(memoria), suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(vigentes, fh, ensure_ascii=False, separators=(",", ":"))
        os.replace(tmp, memoria)
    except OSError as e:
        log(f"ThreatFox: não gravou a memória local ({e})")
    return saida


def coletar_misp(base_url, api_key, dias, verificar_tls=False, paginas=8, por_pagina=5000):
    """Atributos da instância MISP local via /attributes/restSearch."""
    import ssl

    ctx = ssl.create_default_context()
    if not verificar_tls:
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

    # ATENÇÃO ao filtro de recência. O parâmetro 'last' do restSearch olha o
    # timestamp do ATRIBUTO, que num feed recém-sincronizado é o momento da
    # importação — não a data do fato. Pedir 'last=14d' logo após ligar um
    # feed devolve o acervo histórico inteiro carimbado como recente: o CIRCL
    # OSINT, por exemplo, traz relatórios de 2015 (The Dukes, APT28) que
    # apareceriam no painel como atividade da semana. Por isso a recência real
    # é decidida abaixo, pela data do EVENTO.
    # Paginação. Os feeds geram eventos agregados enormes — só o URLhaus
    # importou 17 mil atributos num único evento. Buscar uma página de 5.000
    # deixava a maior parte do acervo invisível para o painel, que era
    # exatamente o sintoma de "poucos indicadores do MISP na interface".
    # O corte vai NA CONSULTA ('from' filtra pela data do EVENTO no MISP). Sem
    # ele o restSearch devolvia as primeiras 40 mil linhas do acervo — as mais
    # antigas — e o filtro local abaixo descartava todas: em 2026-09-24, com
    # 1,6 mi de atributos no acervo, a contribuição do MISP à janela era zero.
    corte = (datetime.now(timezone.utc) - timedelta(days=dias)).date()
    atributos = []
    for pagina in range(1, paginas + 1):
        corpo = json.dumps({
            "returnFormat": "json",
            "from": corte.isoformat(),
            "enforceWarninglist": True,   # descarta ruído conhecido (CDNs, IP de infra)
            "includeEventTags": True,
            "limit": por_pagina,
            "page": pagina,
        }).encode()
        req = urllib.request.Request(
            base_url.rstrip("/") + "/attributes/restSearch",
            data=corpo,
            headers={
                "Authorization": api_key,
                "Accept": "application/json",
                "Content-Type": "application/json",
                "User-Agent": UA,
            },
        )
        with urllib.request.urlopen(req, timeout=TIMEOUT * 2, context=ctx) as resp:
            bruto = json.loads(resp.read().decode("utf-8", "replace"))
        lote = bruto.get("response", {}).get("Attribute", [])
        atributos += lote
        if len(lote) < por_pagina:
            break                     # última página
    log(f"MISP: {len(atributos)} atributos brutos em até {paginas} páginas")

    saida, descartados_antigos = [], 0
    for a in atributos:
        evento = a.get("Event") or {}
        # Data do evento = quando o fato foi reportado. É a única leitura
        # honesta de recência num acervo que acabou de ser sincronizado.
        try:
            data_evt = datetime.strptime(evento.get("date", ""), "%Y-%m-%d").date()
        except ValueError:
            descartados_antigos += 1
            continue
        if data_evt < corte:
            descartados_antigos += 1
            continue

        tags = [t.get("name", "") for t in (a.get("Tag") or [])]
        tags += [t.get("name", "") for t in (evento.get("Tag") or [])]
        # O título do evento é onde os feeds MISP costumam nomear a família
        # ("OSINT — Grandoreiro campaign targeting..."). Entra como candidato
        # à classificação, junto das tags.
        info = evento.get("info") or ""
        # O comment do atributo costuma trazer a família e o papel do
        # indicador ("KongTuke payload delivery URL (confidence level: 100%)").
        # Entra no contexto porque, nos feeds em formato MISP, é onde a
        # atribuição sobrevive à importação.
        comentario = a.get("comment") or ""
        saida.append({
            "valor": a.get("value", ""),
            "tipo": a.get("type", "desconhecido"),
            "familiaBruta": "",
            "contexto": f"{info} {comentario}".strip(),
            "ameaca": a.get("category") or "",
            "primeiraObs": datetime.combine(
                data_evt, datetime.min.time(), tzinfo=timezone.utc).isoformat(),
            "confianca": None,
            "tags": tags,
            "fonte": "MISP (instância CECyber)",
            "tlp": next((t for t in tags if t.lower().startswith("tlp:")), "tlp:clear"),
        })

    if descartados_antigos:
        log(f"MISP: {descartados_antigos} atributos fora da janela de {dias}d "
            f"(data do evento anterior a {corte}) — acervo histórico dos feeds")
    return saida


def coletar_misp_feeds(base_url, api_key, verificar_tls=False):
    """Feeds habilitados AGORA na instância MISP, lidos da própria API.

    A aba Fontes & Método listava os feeds num texto escrito à mão no
    dashboard.json — que envelheceu calado: dizia 11 feeds quando a instância
    tinha 18. Vindo daqui, a lista é a que de fato alimentou este ciclo.
    """
    import ssl

    ctx = ssl.create_default_context()
    if not verificar_tls:
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(
        base_url.rstrip("/") + "/feeds/index",
        headers={"Authorization": api_key, "Accept": "application/json", "User-Agent": UA},
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT * 2, context=ctx) as r:
        feeds = json.loads(r.read().decode("utf-8", "replace"))
    if not isinstance(feeds, list):
        raise ValueError("formato inesperado em /feeds/index")
    saida = []
    for f in feeds:
        fe = f.get("Feed", f)
        if str(fe.get("enabled")).lower() not in ("true", "1"):
            continue
        saida.append({
            "nome": fe.get("name") or "",
            "provedor": fe.get("provider") or "",
            "formato": fe.get("source_format") or "",
        })
    saida.sort(key=lambda x: (x["provedor"].lower(), x["nome"].lower()))
    return saida


def coletar_misp_corpus(base_url, api_key, taxonomia, verificar_tls=False):
    """Retrato do acervo inteiro da instância MISP, não só da janela recente.

    Existe porque feed MISP aberto é majoritariamente ARQUIVO, não fluxo: ao
    habilitar dez feeds novos, o acervo saltou de 486 para 574 eventos e a
    janela de 14 dias continuou com três. Os eventos chegam com a data do fato
    original — relatórios de 2015 a 2026 — e não como publicações do dia.

    Insistir em mostrar só a janela recente esconderia o acervo todo e daria a
    impressão errada de que o MISP contribui pouco. Então o painel mostra as
    duas coisas separadas: o que é recente (aba ao vivo) e o que a instância
    sabe (este bloco).
    """
    import ssl

    ctx = ssl.create_default_context()
    if not verificar_tls:
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

    req = urllib.request.Request(
        base_url.rstrip("/") + "/events/index",
        headers={"Authorization": api_key, "Accept": "application/json", "User-Agent": UA},
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT * 2, context=ctx) as r:
        eventos = json.loads(r.read().decode("utf-8", "replace"))
    if not isinstance(eventos, list):
        raise ValueError("formato inesperado em /events/index")

    familias = taxonomia["familias"]
    por_ano = Counter()
    total_attrs = 0
    eventos_financeiros = []
    datas = []

    for e in eventos:
        data = e.get("date") or ""
        if len(data) >= 4:
            por_ano[data[:4]] += 1
            datas.append(data)
        try:
            total_attrs += int(e.get("attribute_count") or 0)
        except (TypeError, ValueError):
            pass

        # Um evento é "financeiro" se o título nomeia família da taxonomia.
        titulo_norm = re.sub(r"[^a-z0-9]+", " ", (e.get("info") or "").lower())
        for chave, fam in familias.items():
            if len(chave) < 5:
                continue
            if re.search(rf"\b{re.escape(chave)}\b", titulo_norm):
                eventos_financeiros.append({
                    "data": data,
                    "titulo": (e.get("info") or "")[:90],
                    "familia": fam["nome"],
                    "regiao": fam["regiao"],
                    "atributos": e.get("attribute_count"),
                })
                break

    eventos_financeiros.sort(key=lambda r: r["data"], reverse=True)
    return {
        "eventos": len(eventos),
        "atributos": total_attrs,
        "periodo": {"de": min(datas) if datas else None, "ate": max(datas) if datas else None},
        "porAno": [{"ano": a, "eventos": n} for a, n in sorted(por_ano.items()) if a >= "2015"],
        "eventosFinanceiros": eventos_financeiros[:25],
        "totalEventosFinanceiros": len(eventos_financeiros),
    }


def coletar_extorsao(dias):
    """Vítimas de ransomware/extorsão do setor financeiro (ransomware.live).

    Traz o que os feeds de IoC não têm: **quem está sendo atacado**, com setor
    e país. É a única fonte aberta testada que carrega recorte setorial
    explícito, o que a torna a peça mais diretamente financeira do painel.

    Cuidados deliberados na publicação:
      - o link de reivindicação (.onion) NUNCA sai daqui. Publicar rota para
        um site de vazamento é distribuir a extorsão, não noticiá-la;
      - o texto descritivo escrito pelo grupo criminoso também não sai — é
        peça de pressão, não informação verificada;
      - a vítima é nomeada, como fazem os rastreadores públicos da área, mas
        sempre rotulada como REIVINDICAÇÃO NÃO VERIFICADA: grupos de ransomware
        mentem, inflam e reciclam vítimas antigas.
    """
    dados = buscar_json(RANSOMWARE_LIVE_URL)
    if not isinstance(dados, list):
        raise ValueError("formato inesperado em ransomware.live")

    corte = datetime.now(timezone.utc) - timedelta(days=dias)
    janela, historico = [], []
    for v in dados:
        quando = v.get("attackdate") or v.get("discovered") or ""
        try:
            dt = datetime.fromisoformat(quando.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        reg = {
            "vitima": (v.get("victim") or v.get("domain") or "—")[:80],
            "grupo": (v.get("group") or v.get("group_name") or "—")[:40],
            "pais": (v.get("country") or "").upper()[:3],
            "data": dt.date().isoformat(),
        }
        historico.append(reg)
        if dt >= corte:
            janela.append(reg)

    janela.sort(key=lambda r: r["data"], reverse=True)
    return janela, historico


def coletar_extorsao_brasil(dias):
    """Vítimas brasileiras de extorsão — todos os setores, com o setor rotulado.

    Complementa `coletar_extorsao`, que é setorial e global. As duas juntas
    respondem perguntas diferentes: aquela mostra o que acontece com o setor
    financeiro no mundo; esta mostra o que acontece no Brasil, incluindo os
    setores que sustentam a operação de um banco (tecnologia, serviços
    profissionais, logística) e cujo comprometimento chega ao financeiro por
    terceiro.

    Mesmos cuidados de publicação da coleta setorial: nada de `post_url` (é
    link de leak site, frequentemente .onion), nada de `description` (é texto
    escrito pelo grupo criminoso) e vítima sempre rotulada como reivindicação
    não verificada.
    """
    dados = buscar_json(RANSOMWARE_LIVE_BR_URL)
    if isinstance(dados, dict) and dados.get("message"):
        # Corpo de rate limit chega com HTTP 200; sem esta checagem o formato
        # inesperado viraria "0 vítimas" silenciosamente.
        raise ValueError(f"rate limit da API: {dados['message']}")
    if not isinstance(dados, list):
        raise ValueError("formato inesperado em ransomware.live (país)")

    corte = datetime.now(timezone.utc) - timedelta(days=dias)
    janela, historico = [], []
    for v in dados:
        quando = v.get("discovered") or v.get("published") or ""
        try:
            dt = datetime.fromisoformat(quando.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        setor = (v.get("activity") or "").strip()
        # A fonte grava "Not Found" quando não classificou o setor; repetir isso
        # na tela seria expor detalhe de implementação da fonte como se fosse
        # informação.
        if not setor or setor.lower() in ("not found", "unknown", "none"):
            setor = "Não informado"
        reg = {
            "vitima": (v.get("post_title") or v.get("victim") or v.get("website") or "—")[:80],
            "grupo": (v.get("group_name") or v.get("group") or "—")[:40],
            "setor": setor[:40],
            "pais": "BR",
            "data": dt.date().isoformat(),
        }
        historico.append(reg)
        if dt >= corte:
            janela.append(reg)

    janela.sort(key=lambda r: r["data"], reverse=True)
    historico.sort(key=lambda r: r["data"], reverse=True)
    return janela, historico


def montar_bloco_brasil(janela, historico, dias):
    """Agrega o recorte nacional para o painel."""
    hoje = datetime.now(timezone.utc).date()
    def desde(n):
        corte = (hoje - timedelta(days=n)).isoformat()
        return sum(1 for r in historico if r["data"] >= corte)

    setores_fin = ("financial", "banking", "insurance")
    financeiras = [r for r in historico
                   if any(k in r["setor"].lower() for k in setores_fin)]

    return {
        "janelaDias": dias,
        "totalJanela": len(janela),
        "totalHistorico": len(historico),
        "ultimos7": desde(7),
        "ultimos30": desde(30),
        "porGrupo": [{"grupo": g, "vitimas": n} for g, n in
                     Counter(r["grupo"] for r in janela).most_common(10)],
        "porSetor": [{"setor": s, "vitimas": n} for s, n in
                     Counter(r["setor"] for r in janela).most_common(10)],
        "serieMensal": serie_mensal_extorsao(historico),
        "vitimas": janela[:40],
        "financeiras": financeiras[:15],
        "totalFinanceiras": len(financeiras),
        "aviso": ("Reivindicações publicadas pelos próprios grupos criminosos. NÃO são incidentes "
                  "confirmados — grupos inflam listas, reciclam vítimas antigas e às vezes mentem. "
                  "Nenhum link para site de vazamento é publicado aqui, nem o texto escrito pelo "
                  "grupo. A organização é nomeada como fazem os rastreadores públicos da área."),
    }


def serie_mensal_extorsao(historico, meses=12):
    """Série mensal de vítimas do setor financeiro.

    Ao contrário da série de IoC, esta é honesta desde o primeiro dia: o
    endpoint setorial do ransomware.live é um ARQUIVO completo do setor desde
    2017, não um dump rolante de itens recentes. Não há o viés que obriga a
    série de indicadores a esperar coleta própria — aqui o passado está todo
    lá, e contá-lo por mês é uma leitura legítima.
    """
    hoje = datetime.now(timezone.utc).date()
    contagem = Counter(r["data"][:7] for r in historico)
    serie = []
    ano, mes = hoje.year, hoje.month
    for _ in range(meses):
        serie.append({"mes": f"{ano:04d}-{mes:02d}", "vitimas": contagem.get(f"{ano:04d}-{mes:02d}", 0)})
        mes -= 1
        if mes == 0:
            mes, ano = 12, ano - 1
    return list(reversed(serie))


def coletar_kev(dias_recente=90):
    """Catálogo CISA KEV — vulnerabilidades sob exploração ativa confirmada.

    Não é uma fonte setorial: o KEV vale para todo mundo. Entra no painel
    porque responde a uma pergunta que nenhum feed de IoC responde — "o que
    corrigir primeiro" — e porque marca quais falhas já apareceram em campanha
    de ransomware, que é o vetor de maior impacto no setor. Exibido como tal,
    sem fingir recorte financeiro que não existe.
    """
    dados = buscar_json(KEV_URL)
    vulns = dados.get("vulnerabilities", [])
    corte = (datetime.now(timezone.utc) - timedelta(days=dias_recente)).date().isoformat()

    recentes = []
    for v in vulns:
        if (v.get("dateAdded") or "") < corte:
            continue
        recentes.append({
            "cve": v.get("cveID"),
            "fornecedor": v.get("vendorProject"),
            "produto": (v.get("product") or "").strip()[:60],
            "nome": (v.get("vulnerabilityName") or "")[:110],
            "adicionadaEm": v.get("dateAdded"),
            "prazoCorrecao": v.get("dueDate"),
            "usoEmRansomware": v.get("knownRansomwareCampaignUse") == "Known",
        })
    recentes.sort(key=lambda r: r["adicionadaEm"] or "", reverse=True)

    return {
        "catalogo": dados.get("catalogVersion"),
        "totalCatalogo": len(vulns),
        "totalComRansomware": sum(
            1 for v in vulns if v.get("knownRansomwareCampaignUse") == "Known"),
        "janelaDias": dias_recente,
        "recentes": recentes[:40],
        "recentesTotal": len(recentes),
        "recentesComRansomware": sum(1 for r in recentes if r["usoEmRansomware"]),
    }


# --------------------------------------------------------------------------
# Recorte e agregação
# --------------------------------------------------------------------------

def tlp_publicavel(ioc, aceitos):
    return (ioc.get("tlp") or "").lower() in aceitos


def classificar_financeiro(ioc, taxonomia):
    """Retorna (é_financeiro, familia_resolvida) — decisão auditável.

    Duas portas de entrada, nenhuma heurística frouxa:
      1. a família de malware está na lista curada; ou
      2. o próprio dado traz marcação setorial explícita da fonte.
    """
    familias = taxonomia["familias"]
    chave = normalizar_familia(ioc.get("familiaBruta"))
    if chave in familias:
        return True, familias[chave]

    # Atribuição no nível da fonte: alguns feeds têm escopo inteiramente
    # financeiro, e é a única via para eles — o MISP importa feed CSV como um
    # evento agregado, sem família por indicador.
    contexto_baixa = (ioc.get("contexto") or "").lower()
    if contexto_baixa:
        for chave, fam in taxonomia.get("fontesFinanceiras", {}).get("porTituloDeEvento", {}).items():
            if chave in contexto_baixa:
                return True, fam

    tags_baixa = [t.lower() for t in ioc.get("tags", [])]
    setoriais = taxonomia["tagsSetoriais"]
    for t in tags_baixa:
        if any(t.startswith(p.lower()) for p in setoriais["prefixos"]):
            return True, None
        if any(p in t for p in setoriais["palavras"]):
            return True, None

    # A família pode vir escondida numa tag (comum em feeds MISP).
    for t in tags_baixa:
        k = normalizar_familia(t.split("=")[-1].strip('"'))
        if k in familias:
            return True, familias[k]

    # Último recurso: o título do evento MISP. Exige limite de palavra e nome
    # com pelo menos 5 letras — sem isso, "Coyote" casaria com qualquer texto
    # que mencione o animal e "Zeus" com qualquer relatório sobre mitologia ou
    # sobre a operação policial de mesmo nome. Casar por substring solta aqui
    # geraria falso positivo silencioso, que é o pior tipo num painel público.
    contexto = (ioc.get("contexto") or "").lower()
    if contexto:
        for chave, fam in familias.items():
            if len(chave) < 5:
                continue
            if re.search(rf"\b{re.escape(chave)}\b", re.sub(r"[^a-z0-9]+", " ", contexto)):
                return True, fam
    return False, None


def parece_brasil(ioc, familia):
    if familia and familia.get("regiao") == "br":
        return True
    v = (ioc.get("valor") or "").lower()
    return any(m in v for m in MARCADORES_BR)


def atualizar_historico(caminho, iocs_fin, retencao_dias=45):
    """Mantém o registro de quando NÓS vimos cada indicador pela primeira vez.

    Por que não usar o 'first_seen' da fonte para montar a linha do tempo: o
    ThreatFox entrega uma janela rolante de adições recentes. Ele traz
    centenas de itens com data de hoje e de ontem, mas só algumas dezenas por
    dia duas semanas atrás — não porque o mundo estava mais calmo, e sim
    porque os itens antigos já saíram da janela do export. Um gráfico montado
    sobre isso desenharia uma rampa crescente até hoje em QUALQUER cenário,
    inclusive num de queda real. Seria um gráfico que mente por construção.

    Então a série temporal é construída a partir da nossa própria observação:
    cada ciclo registra os indicadores inéditos e o dia em que apareceram para
    nós. A série leva alguns dias para ganhar corpo, mas é honesta desde o
    primeiro ponto.
    """
    hoje = datetime.now(timezone.utc).date().isoformat()
    try:
        with open(caminho, encoding="utf-8") as fh:
            hist = json.load(fh)
    except (OSError, ValueError):
        hist = {"iniciadoEm": hoje, "primeiraVez": {}}

    vistos = hist.setdefault("primeiraVez", {})
    hist.setdefault("iniciadoEm", hoje)

    novos = 0
    for i in iocs_fin:
        chave = f"{i['tipo']}|{i['valor']}"
        if chave not in vistos:
            vistos[chave] = hoje
            novos += 1

    corte = (datetime.now(timezone.utc).date() - timedelta(days=retencao_dias)).isoformat()
    hist["primeiraVez"] = {k: v for k, v in vistos.items() if v >= corte}

    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(caminho), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(hist, fh, separators=(",", ":"))
    os.replace(tmp, caminho)

    log(f"histórico: {novos} indicadores inéditos hoje, {len(hist['primeiraVez'])} na retenção")
    return hist, novos


def agregar(iocs_fin, dias, historico):
    por_familia = defaultdict(lambda: {"iocs": 0, "primeiraObs": None, "ultimaObs": None})
    tipos = Counter()
    ameacas = Counter()
    categorias = Counter()

    for i in iocs_fin:
        nome = i["familia"] or "Não atribuída"
        f = por_familia[nome]
        f["iocs"] += 1
        f["categoria"] = i.get("categoria")
        f["regiao"] = i.get("regiao")
        obs = i.get("primeiraObs")
        if obs:
            if not f["primeiraObs"] or obs < f["primeiraObs"]:
                f["primeiraObs"] = obs
            if not f["ultimaObs"] or obs > f["ultimaObs"]:
                f["ultimaObs"] = obs
        tipos[i["tipo"]] += 1
        if i.get("categoria"):
            categorias[i["categoria"]] += 1
        if i.get("ameaca"):
            ameacas[i["ameaca"]] += 1

    # Série a partir da nossa observação, nunca do first_seen da fonte.
    por_dia = Counter(historico["primeiraVez"].values())
    iniciado = historico["iniciadoEm"]
    hoje = datetime.now(timezone.utc).date()
    serie = []
    for d in range(dias - 1, -1, -1):
        dia = (hoje - timedelta(days=d)).isoformat()
        if dia < iniciado:
            continue        # antes da 1ª coleta não há observação nossa: não inventa ponto
        serie.append({"data": dia, "total": por_dia.get(dia, 0)})

    familias = [
        {"nome": n, **v} for n, v in
        sorted(por_familia.items(), key=lambda kv: kv[1]["iocs"], reverse=True)
    ]
    return {
        "familias": familias,
        "tipos": [{"tipo": t, "total": c} for t, c in tipos.most_common()],
        "timeline": serie,
        "serieDesde": iniciado,
        "serieEmFormacao": len(serie) < 7,
        "categorias": [{"categoria": c, "total": n} for c, n in categorias.most_common()],
        "ameacas": [{"tipo": t, "total": c} for t, c in ameacas.most_common(8)],
    }


def montar_kpis(iocs_fin, total_bruto, agregados, dias, novos_hoje):
    br = sum(1 for i in iocs_fin if i.get("brasil"))
    # "Família bancária" tem de significar trojan bancário. Contar stealer e
    # RAT no mesmo número inflaria o indicador e daria margem justa a quem
    # olhasse de perto: um ladrão de credenciais é insumo de fraude, não um
    # banker. Os dois números aparecem, separados.
    bankers = [f for f in agregados["familias"] if f.get("categoria") == "banker"]
    fam_br = sum(1 for f in agregados["familias"] if f.get("regiao") == "br")
    pct = (len(iocs_fin) / total_bruto * 100) if total_bruto else 0
    return [
        {"label": "Indicadores financeiros na janela", "valor": str(len(iocs_fin)),
         "unidade": f"IoCs / {dias} dias", "delta": f"{pct:.1f}% de todo o volume coletado"},
        {"label": "Inéditos nesta coleta (hoje)", "valor": str(novos_hoje), "unidade": "IoCs",
         "delta": "primeira vez observados por nós"},
        {"label": "Trojans bancários ativos", "valor": str(len(bankers)),
         "unidade": "famílias",
         "delta": f"{len(agregados['familias'])} famílias financeiras no total"},
        {"label": "Indicadores com sinal Brasil", "valor": str(br), "unidade": "IoCs",
         "delta": f"{fam_br} famílias de foco brasileiro"},
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default="/var/www/threat-live/threat-live.json")
    ap.add_argument("--historico", default="/var/lib/panorama-ti/historico-diario.json",
                    help="registro de quando cada indicador foi visto por nós pela 1ª vez")
    ap.add_argument("--memoria-threatfox", default="/var/lib/panorama-ti/threatfox-recentes.json",
                    help="IoCs do ThreatFox já coletados (a API só devolve 7 dias)")
    ap.add_argument("--dias", type=int, default=14)
    # Extorsão tem volume muito menor que IoC: uma janela de 14 dias renderia
    # meia dúzia de vítimas financeiras e um gráfico vazio. 90 dias dá massa
    # crítica sem deixar de ser atual.
    ap.add_argument("--dias-extorsao", type=int, default=90)
    ap.add_argument("--limite-tabela", type=int, default=120)
    ap.add_argument("--sem-misp", action="store_true",
                    help="ignora o MISP e usa só as fontes públicas diretas")
    ap.add_argument("--sem-brasil", action="store_true",
                    help="pula o recorte Brasil (evita a pausa de 65s do rate limit em testes)")
    args = ap.parse_args()

    taxonomia = carregar_taxonomia()
    aceitos = {t.lower() for t in taxonomia["tlpAceitos"]["valores"]}
    aceitos |= {f"tlp:{t}" for t in aceitos}

    brutos, fontes, erros = [], [], []

    # ThreatFox — sempre, é a origem do nome de família.
    try:
        tf = coletar_threatfox(args.dias, os.environ.get("ABUSECH_AUTH_KEY", "").strip(),
                               args.memoria_threatfox)
        brutos += tf
        fontes.append({"nome": "ThreatFox (abuse.ch)", "tipo": "API com chave",
                       "licenca": "Uso justo (fair use) com atribuição (abuse.ch)",
                       "indicadores": len(tf), "status": "ok"})
        log(f"ThreatFox: {len(tf)} IoCs na janela de {args.dias}d")
    except Exception as e:                                  # noqa: BLE001
        erros.append(f"ThreatFox: {e}")
        fontes.append({"nome": "ThreatFox (abuse.ch)", "tipo": "API com chave",
                       "indicadores": 0, "status": "indisponível"})
        log(f"ThreatFox FALHOU: {e}")

    # MISP — a instância local.
    base = os.environ.get("MISP_URL")
    chave = os.environ.get("MISP_KEY")
    corpus = None
    feeds_misp = None
    if not args.sem_misp and base and chave:
        try:
            feeds_misp = coletar_misp_feeds(base, chave)
            log(f"MISP: {len(feeds_misp)} feeds habilitados")
        except Exception as e:                              # noqa: BLE001
            log(f"lista de feeds do MISP FALHOU: {e}")
        try:
            corpus = coletar_misp_corpus(base, chave, taxonomia)
            log(f"acervo MISP: {corpus['eventos']} eventos / {corpus['atributos']} atributos "
                f"({corpus['periodo']['de']} a {corpus['periodo']['ate']}), "
                f"{corpus['totalEventosFinanceiros']} eventos de família financeira")
        except Exception as e:                              # noqa: BLE001
            log(f"acervo MISP FALHOU: {e}")
        try:
            mi = coletar_misp(base, chave, args.dias)
            # Deduplicação por valor. O MISP sincroniza o próprio ThreatFox, e o
            # mesmo indicador costuma estar em vários eventos; sem isto, cada
            # cópia contava de novo nos totais e nas famílias. Quem chegou
            # primeiro fica — o ThreatFox direto, cuja família é a confiável.
            ja_vistos = {i["valor"].strip().lower() for i in brutos}
            novos = []
            for i in mi:
                v = i["valor"].strip().lower()
                if v and v not in ja_vistos:
                    ja_vistos.add(v)
                    novos.append(i)
            brutos += novos
            fontes.append({"nome": "MISP (instância CECyber)", "tipo": "API restSearch",
                           "licenca": "Feeds TLP:WHITE/CLEAR sincronizados",
                           "indicadores": len(novos), "status": "ok"})
            log(f"MISP: {len(mi)} atributos, {len(novos)} inéditos após deduplicar "
                f"com o ThreatFox e entre eventos")
        except Exception as e:                              # noqa: BLE001
            erros.append(f"MISP: {e}")
            fontes.append({"nome": "MISP (instância CECyber)", "tipo": "API restSearch",
                           "indicadores": 0, "status": "indisponível"})
            log(f"MISP FALHOU: {e}")
    else:
        fontes.append({"nome": "MISP (instância CECyber)", "tipo": "API restSearch",
                       "indicadores": 0, "status": "não configurado"})

    # Extorsão — a única fonte aberta testada com recorte setorial explícito.
    extorsao_fin, extorsao_hist = [], []
    try:
        extorsao_fin, extorsao_hist = coletar_extorsao(args.dias_extorsao)
        fontes.append({"nome": "ransomware.live (setor financeiro)", "tipo": "API pública",
                       "licenca": "Reivindicações públicas de grupos, uso livre",
                       "indicadores": len(extorsao_fin), "status": "ok"})
        log(f"extorsão: {len(extorsao_fin)} vítimas financeiras em {args.dias_extorsao}d "
            f"(arquivo setorial com {len(extorsao_hist)} desde 2017)")
    except Exception as e:                                  # noqa: BLE001
        erros.append(f"ransomware.live: {e}")
        fontes.append({"nome": "ransomware.live (setor financeiro)", "tipo": "API pública",
                       "indicadores": 0, "status": "indisponível"})
        log(f"ransomware.live FALHOU: {e}")

    # Extorsão no Brasil — mesmo provedor, recorte por país.
    brasil = None
    if not args.sem_brasil:
        try:
            # A pausa é entre as duas chamadas ao mesmo provedor, não no começo
            # do ciclo: sem ela a segunda volta com o corpo de rate limit.
            log(f"aguardando {RANSOMWARE_LIVE_PAUSA_S}s (limite de 1 requisição/minuto da API)")
            time.sleep(RANSOMWARE_LIVE_PAUSA_S)
            br_janela, br_hist = coletar_extorsao_brasil(args.dias_extorsao)
            brasil = montar_bloco_brasil(br_janela, br_hist, args.dias_extorsao)
            fontes.append({"nome": "ransomware.live (Brasil, todos os setores)", "tipo": "API pública",
                           "licenca": "Reivindicações públicas de grupos, uso livre",
                           "indicadores": brasil["totalJanela"], "status": "ok"})
            log(f"extorsão BR: {brasil['totalJanela']} vítimas em {args.dias_extorsao}d "
                f"({brasil['ultimos7']} em 7d, {brasil['totalHistorico']} no arquivo, "
                f"{brasil['totalFinanceiras']} do setor financeiro)")
        except Exception as e:                              # noqa: BLE001
            erros.append(f"ransomware.live (BR): {e}")
            fontes.append({"nome": "ransomware.live (Brasil, todos os setores)", "tipo": "API pública",
                           "indicadores": 0, "status": "indisponível"})
            log(f"ransomware.live BR FALHOU: {e}")

    # KEV — o que corrigir primeiro.
    kev = None
    try:
        kev = coletar_kev()
        fontes.append({"nome": "CISA KEV", "tipo": "catálogo oficial",
                       "licenca": "Domínio público (governo dos EUA)",
                       "indicadores": kev["recentesTotal"], "status": "ok"})
        log(f"KEV: {kev['recentesTotal']} CVEs adicionadas em {kev['janelaDias']}d "
            f"({kev['recentesComRansomware']} com uso em ransomware)")
    except Exception as e:                                  # noqa: BLE001
        erros.append(f"CISA KEV: {e}")
        fontes.append({"nome": "CISA KEV", "tipo": "catálogo oficial",
                       "indicadores": 0, "status": "indisponível"})
        log(f"CISA KEV FALHOU: {e}")

    if not brutos:
        log("ERRO: nenhuma fonte respondeu — preservando o JSON anterior")
        return 1

    # Governança: TLP primeiro, recorte financeiro depois.
    publicaveis = [i for i in brutos if tlp_publicavel(i, aceitos)]
    descartados_tlp = len(brutos) - len(publicaveis)
    if descartados_tlp:
        log(f"{descartados_tlp} indicadores descartados por TLP não publicável")

    financeiros = []
    for i in publicaveis:
        ok, fam = classificar_financeiro(i, taxonomia)
        if not ok:
            continue
        reg = {
            "valor": defang(i["valor"], i["tipo"]),
            "tipo": i["tipo"],
            "familia": fam["nome"] if fam else (i.get("familiaBruta") or None),
            "categoria": fam["categoria"] if fam else None,
            "regiao": fam["regiao"] if fam else None,
            "ameaca": i.get("ameaca"),
            "primeiraObs": i.get("primeiraObs"),
            "confianca": i.get("confianca"),
            "fonte": i["fonte"],
            "tlp": i["tlp"],
        }
        reg["brasil"] = parece_brasil(i, fam)
        financeiros.append(reg)

    financeiros.sort(key=lambda r: r.get("primeiraObs") or "", reverse=True)
    historico, novos_hoje = atualizar_historico(args.historico, financeiros)
    agregados = agregar(financeiros, args.dias, historico)

    doc = {
        "meta": {
            "geradoEm": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "janelaDias": args.dias,
            "totalColetado": len(brutos),
            "totalPublicavel": len(publicaveis),
            "totalFinanceiro": len(financeiros),
            "descartadosPorTlp": descartados_tlp,
            "tlpAceitos": sorted(aceitos),
            "degradado": bool(erros),
            "erros": erros,
            "criterioRecorte": (
                "Um indicador entra no recorte financeiro por família de malware "
                "reconhecidamente financeira (lista curada e justificada em "
                "taxonomia-financeira.json) ou por marcação setorial explícita da "
                "própria fonte. Não há inferência por palavra solta no domínio."
            ),
        },
        "fontes": fontes,
        "kpis": montar_kpis(financeiros, len(publicaveis), agregados, args.dias, novos_hoje),
        "familias": agregados["familias"][:20],
        "tipos": agregados["tipos"],
        "categorias": agregados["categorias"],
        "timeline": agregados["timeline"],
        "serieDesde": agregados["serieDesde"],
        "serieEmFormacao": agregados["serieEmFormacao"],
        "ameacas": agregados["ameacas"],
        "iocs": financeiros[:args.limite_tabela],
        "extorsao": {
            "janelaDias": args.dias_extorsao,
            "totalFinanceiro": len(extorsao_fin),
            "totalHistorico": len(extorsao_hist),
            "brasilJanela": sum(1 for v in extorsao_fin if v["pais"] == "BR"),
            "brasilHistorico": sum(1 for v in extorsao_hist if v["pais"] == "BR"),
            "porGrupo": [{"grupo": g, "vitimas": n} for g, n in
                         Counter(v["grupo"] for v in extorsao_fin).most_common(10)],
            # Só países de verdade entram no ranking. A fonte deixa `country`
            # vazio quando não conseguiu classificar a vítima (6 das 110 da
            # janela, em agosto/2026), e o balde de vazios chegava ao gráfico
            # como "??" — competindo por posição com países reais e inflando em
            # um o KPI "países atingidos", que conta esta lista. "??" na tela
            # também lê como defeito de software, não como informação. O total
            # não medido vira número declarado abaixo, em vez de virar categoria.
            "porPais": [{"pais": p, "vitimas": n} for p, n in
                        Counter(v["pais"] for v in extorsao_fin if v["pais"]).most_common(12)],
            "semPais": sum(1 for v in extorsao_fin if not v["pais"]),
            "serieMensal": serie_mensal_extorsao(extorsao_hist),
            "vitimas": extorsao_fin[:40],
            "vitimasBrasil": [v for v in sorted(
                extorsao_hist, key=lambda r: r["data"], reverse=True) if v["pais"] == "BR"][:15],
            "aviso": ("Reivindicações publicadas pelos próprios grupos criminosos em seus sites "
                      "de vazamento. NÃO são incidentes confirmados: grupos inflam listas, "
                      "reciclam vítimas antigas e às vezes mentem. Nenhum link para site de "
                      "vazamento é publicado aqui."),
        },
        "brasil": brasil,
        "vulnerabilidades": kev,
        "acervoMisp": corpus,
        # Configuração em vigor neste ciclo — a aba Fontes & Método lê daqui em
        # vez de manter contagens escritas à mão no dashboard.json.
        "configuracao": {
            "feedsMisp": feeds_misp,
            "nFeedsMisp": len(feeds_misp) if feeds_misp is not None else None,
            "nFontesOperacionais": len(fontes),
            "nFamiliasTaxonomia": len(taxonomia["familias"]),
        },
    }

    os.makedirs(os.path.dirname(args.saida), exist_ok=True)
    # Escrita atômica: o nginx pode servir este arquivo a qualquer instante.
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(args.saida), suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, separators=(",", ":"))
    os.chmod(tmp, 0o644)
    os.replace(tmp, args.saida)

    log(f"OK: {len(financeiros)} IoCs financeiros de {len(publicaveis)} publicáveis -> {args.saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
