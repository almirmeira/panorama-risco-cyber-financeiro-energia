# Fontes e Referências

![PT-BR](https://img.shields.io/badge/PT--BR-58a6ff?style=flat-square) ![Financeiro](https://img.shields.io/badge/Financeiro-58a6ff?style=flat-square) ![Energia](https://img.shields.io/badge/Energia-e3b341?style=flat-square) ![Global → Brasil](https://img.shields.io/badge/Global%20%E2%86%92%20Brasil-a371f7?style=flat-square) ![2025–2026](https://img.shields.io/badge/2025%E2%80%932026-8b949e?style=flat-square) ![Fontes ≥2 por número](https://img.shields.io/badge/Fontes%20%E2%89%A52%20por%20n%C3%BAmero-3fb950?style=flat-square) ![54 vendors](https://img.shields.io/badge/54%20vendors-a371f7?style=flat-square) ![25 vozes](https://img.shields.io/badge/25%20vozes-a371f7?style=flat-square) ![Bibliografia](https://img.shields.io/badge/Bibliografia-a371f7?style=flat-square)

> **Resumo Executivo**
> - Este arquivo consolida, em quatro partes, todo o aparato de evidência do panorama: a
>   **bibliografia** citada nos capítulos 00 a 08 (deduplicada e agrupada pela hierarquia de
>   fontes definida em [`00-metodologia-e-fontes/README.md`](../00-metodologia-e-fontes/)), o
>   **catálogo de vendors e organizações** de referência do mercado de cibersegurança, um
>   **catálogo curado de "Vozes de Referência"** — pessoas cuja obra ajuda a contextualizar o
>   risco cibernético em infraestrutura financeira e energética — e o **catálogo das fontes
>   operacionais** que alimentam as abas ao vivo do painel público.
> - As três primeiras partes tratam da **camada estratégica**, sujeita à regra de duas fontes; a
>   Parte 4 trata da **camada operacional**, que é observação bruta de fonte aberta e segue outra
>   regra, declarada ali. Misturar as duas seria dar a um domínio visto ontem num feed o mesmo peso
>   probatório de um relatório anual de telemetria.
> - A bibliografia agrupa as fontes em quatro categorias, na mesma ordem definida no capítulo 00:
>   (1) vendors e telemetria proprietária; (2) órgãos, reguladores e consórcios setoriais; (3)
>   casas de análise e cobertura jornalística especializada que corrobora os dados primários; (4)
>   fontes nacionais brasileiras.
> - O dossiê de pesquisa bruto — com as duas fontes de cada número-chave e o registro de toda
>   divergência encontrada — está publicado in extenso em
>   [`dossie-pesquisa.md`](dossie-pesquisa.md); este arquivo apresenta a bibliografia já
>   consolidada e organizada para consulta rápida.
> - **Número-chave:** os capítulos deste panorama citam, ao todo, referências de mais de **50
>   organizações distintas** — de vendors globais de telemetria a assessorias jurídicas e veículos
>   de imprensa especializados no Brasil — todas rastreáveis a um URL público.

## Como usar este documento

- **Parte 1** é a bibliografia consolidada: toda referência que aparece na seção "## Fontes" de
  algum capítulo (00–08), deduplicada e agrupada por categoria/organização. Não há renumeração
  global — cada capítulo mantém sua própria numeração `[n]` local, conforme a convenção de citação
  do [`ESTILO.md`](../ESTILO.md).
- **Parte 2** é um catálogo de referência rápida (tabela) dos principais vendors e organizações do
  mercado de cibersegurança citados ao longo do projeto — incluindo nomes que ilustram a
  hierarquia de fontes mesmo quando não foram citados diretamente em um capítulo específico.
- **Parte 3** é um catálogo curado de "Vozes de Referência": pessoas cuja obra jornalística,
  técnica ou de pesquisa ajuda a contextualizar o cenário de risco cibernético discutido neste
  panorama, com perfis dedicados para os nomes mais centrais ao tema financeiro/energia e uma
  lista de menção honrosa para os demais.
- **Parte 4** cataloga as fontes da camada operacional do painel — as que abastecem as abas
  *Ameaças ao Vivo*, *Brasil* e *Extorsão & Exploração* —, incluindo os feeds abertos habilitados
  na instância MISP própria, as fontes **testadas e recusadas** com o motivo de cada recusa, e a
  governança de publicação que vale para esse material. Fonte recusada é informação de método:
  sem o registro, a mesma fonte volta a ser avaliada a cada rodada e o leitor não distingue lacuna
  de pesquisa de decisão tomada.

---

## Parte 1 — Bibliografia consolidada

> Nota de convenção: a hierarquia de quatro níveis definida no capítulo 00 nomeia a Categoria 3
> como "casas de análise de mercado" (ex.: Gartner, Forrester). Nenhum capítulo deste panorama
> citou diretamente um relatório da Gartner ou da Forrester em sua seção de Fontes — a pesquisa
> priorizou dados primários de telemetria e órgãos oficiais. Por isso, a Categoria 3 abaixo reúne,
> de forma mais ampla, a **cobertura jornalística e analítica especializada** (internacional) que
> serviu de segunda fonte independente para corroborar os números primários — o mesmo papel
> estrutural que a hierarquia atribui às casas de análise de mercado, aplicado às fontes
> efetivamente usadas na apuração. A Categoria 4 reúne a imprensa, assessorias e análises
> especificamente brasileiras.

### Categoria 1 — Vendors e telemetria proprietária

- Akamai / FS-ISAC. *DDoS: Here to Stay*. Março de 2024.
  https://www.akamai.com/newsroom/press-release/ddos-attacks-on-financial-services-industry-up-154-according-to-new-fs-isac-akamai-report
- Bitdefender. *Understanding the Roles in the Ransomware-as-a-Service Ecosystem*.
  https://www.bitdefender.com/en-us/blog/businessinsights/understanding-the-roles-in-the-ransomware-as-a-service-ecosystem-whos-targeting-your-data-security-gaps
- Black Kite. *2026 State of Financial Services Report*. 2026.
  https://blackkite.com/reports/2026-financial-services-report
- Check Point Research. *The State of Ransomware – Q3 2025*. 2025.
  https://research.checkpoint.com/2025/the-state-of-ransomware-q3-2025/
- Claroty Team82. *Industroyer2 Variant Surfaces in Foiled Attack Against Ukraine Electricity
  Provider*. 2022. https://claroty.com/team82/blog/industroyer2-variant-surfaces-in-foiled-attack-against-ukraine-electricity-provider
- CrowdStrike. *2025 Global Threat Report*. 2025.
  https://go.crowdstrike.com/rs/281-OBQ-266/images/CrowdStrikeGlobalThreatReport2025.pdf
- CrowdStrike. *2025 Global Threat Report — Executive Summary*. 2025.
  https://www.crowdstrike.com/en-us/resources/reports/global-threat-report-executive-summary-2025/
- CrowdStrike. *Adversary Profiling | CrowdStrike Falcon® Threat Intelligence*.
  https://www.crowdstrike.com/en-us/platform/threat-intelligence/adversary-profiling/ (ver também
  https://www.crowdstrike.com/en-us/adversaries/)
- CrowdStrike. *CrowdStrike 2026 Financial Services Threat Landscape Report*. 2026.
  https://www.crowdstrike.com/en-us/press-releases/crowdstrike-2026-financial-services-threat-landscape-report/
- Dragos. *Dragos 2026 OT Report Shows Surge in Threat Groups and Ransomware (OT/ICS
  Cybersecurity Year in Review 2026)*. Fevereiro de 2026.
  https://www.dragos.com/resources/press-release/dragos-2026-year-in-review-new-ot-threats-ransomware
- Dragos. *Dragos Reports OT/ICS Cyber Threats Escalate Amid Geopolitical Conflicts and Increasing
  Ransomware Attacks (2025 OT/ICS Cybersecurity Year in Review)*. Fevereiro de 2025.
  https://www.dragos.com/resources/press-release/dragos-reports-ot-ics-cyber-threats-escalate-amid-geopolitical-conflicts-and-increasing-ransomware-attacks
- Dragos. *How to Protect Against FrostyGoop: ICS Malware Targeting Operational Technology*. 2024.
  https://www.dragos.com/blog/protect-against-frostygoop-ics-malware-targeting-operational-technology
- ESET. *Industroyer2: Industroyer reloaded*. Abril de 2022.
  https://www.welivesecurity.com/2022/04/12/industroyer2-industroyer-reloaded/
- Fortinet. *2025 State of Operational Technology and Cybersecurity Report*. 2025.
  https://www.fortinet.com/resources/reports/state-ot-cybersecurity
- Fortinet. *What Is the Purdue Model? | Fortinet Cyberglossary*.
  https://www.fortinet.com/resources/cyberglossary/purdue-model
- Google Cloud (Mandiant). *M-Trends 2025: Data, Insights, and Recommendations From the
  Frontlines*. 2025. https://cloud.google.com/blog/topics/threat-intelligence/m-trends-2025/
- Google Cloud (Mandiant). *Oracle E-Business Suite Zero-Day Exploitation*. 2025.
  https://cloud.google.com/blog/topics/threat-intelligence/oracle-ebusiness-suite-zero-day-exploitation
- Huntress. *FIN7 Cybercrime Group — Tactics, Tools, and Threat Insights*.
  https://www.huntress.com/threat-library/threat-actors/fin7
- Huntress. *Inside the RaaS Ecosystem: Operators, Affiliates & Attack Tradecraft*.
  https://www.huntress.com/blog/raas-ecosystem-ransomware-tradecraft
- IBM. *Cost of a Data Breach Report 2025*. 2025. https://www.ibm.com/reports/data-breach
- Kaspersky ICS CERT. *Threat Landscape for Industrial Automation Systems, Q3 2025*. 2025.
  https://ics-cert.kaspersky.com/publications/reports/2025/12/11/threat-landscape-for-industrial-automation-systems-q3-2025/
- Kaspersky ICS CERT. *Threat landscape for industrial automation systems. Q4 2025*. 2 de abril de
  2026.
  https://ics-cert.kaspersky.com/publications/reports/2026/04/02/threat-landscape-for-industrial-automation-systems-q4-2025/
- Kaspersky ICS CERT. *Threat landscape for industrial automation systems. Q1 2026*. 9 de junho de
  2026.
  https://ics-cert.kaspersky.com/publications/reports/2026/06/09/threat-landscape-for-industrial-automation-systems-q1-2026/
- ITWeb. *Kaspersky ICS CERT: The beginning of 2026 showed an increase in cyber attacks on the
  manufacturing sector*. 8 de julho de 2026. (segunda fonte independente para a série de 2026)
  https://www.itweb.co.za/article/kaspersky-ics-cert-the-beginning-of-2026-showed-an-increase-in-cyber-attacks-on-the-manufacturing-sector/KzQenMjyX5j7Zd2r
- Microsoft. *Microsoft Digital Defense Report 2025*. 2025.
  https://www.microsoft.com/en-us/corporate-responsibility/cybersecurity/microsoft-digital-defense-report-2025/
- Microsoft Security Blog. *Announcing a new strategic collaboration to bring clarity to threat
  actor naming*. Junho de 2025. https://www.microsoft.com/en-us/security/blog/2025/06/02/announcing-a-new-strategic-collaboration-to-bring-clarity-to-threat-actor-naming/
- Nozomi Networks. *OT/IoT Cybersecurity Trends & Insights, February 2025* / *Nozomi Networks
  Assesses the 2025 OT/IoT Cybersecurity Threat Landscape (July 2025)*. 2025.
  https://www.nozominetworks.com/ot-iot-cybersecurity-trends-insights-february-2025
- Palo Alto Networks. *Harvest Now, Decrypt Later: Quantum Security Risk*.
  https://www.paloaltonetworks.com/cyberpedia/harvest-now-decrypt-later-hndl
- Palo Alto Networks. *What Is NIST SP 800-207? Zero Trust Architecture Framework*.
  https://www.paloaltonetworks.com/cyberpedia/what-is-nist-sp-800-207
- Rapid7. *Initial Access Brokers have Shifted to High-Value Targets and Premium Pricing*.
  https://www.rapid7.com/blog/post/tr-initial-access-broker-shift-high-value-targets-premium-pricing/
- SentinelOne. *What Is the Purdue Model? Definition, Level & Best Practices*.
  https://www.sentinelone.com/cybersecurity-101/cybersecurity/what-is-the-purdue-model/
- Sonatype. *2026 State of the Software Supply Chain Report — Open Source Malware*. Janeiro de
  2026. https://www.sonatype.com/state-of-the-software-supply-chain/2026/open-source-malware
- Trend Micro. *Unveiling the Fallout: Operation Cronos' Impact on LockBit Following Landmark
  Disruption*. https://www.trendmicro.com/en_us/research/24/d/operation-cronos-aftermath.html
- Verizon. *2025 Data Breach Investigations Report*. 2025.
  https://www.verizon.com/business/resources/reports/2025-dbir-data-breach-investigations-report.pdf
- Verizon. *2025 Data Breach Investigations Report — Executive Summary*. 2025.
  https://www.verizon.com/business/resources/reports/2025-dbir-executive-summary.pdf
- Verizon. *2025 Data Breach Investigations Report — Finance Snapshot*. 2025.
  https://www.verizon.com/business/resources/infographics/2025-dbir-finance-snapshot.pdf
- ZeroFox. *The Role of Initial Access Brokers in Ransomware Operations*.
  https://www.zerofox.com/intelligence/the-role-of-initial-access-brokers-in-ransomware-operations/

### Categoria 2 — Órgãos, reguladores e consórcios setoriais

- ANEEL. *Agentes do setor elétrico têm até o dia 30 de junho para enviar informações sobre
  segurança cibernética*. Fevereiro de 2025.
  https://www.gov.br/aneel/pt-br/assuntos/noticias/2025/agentes-do-setor-eletrico-tem-ate-o-dia-30-de-junho-para-enviar-informacoes-sobre-seguranca-cibernetica
- ANEEL. *Análise de Impacto Regulatório (AIR) sobre segurança cibernética no Setor*.
  https://www2.aneel.gov.br/cedoc/air2021003srt.pdf
- ANEEL. *Resolução normativa Aneel nº 964, de 14 de dezembro de 2021* (texto oficial).
  https://www2.aneel.gov.br/cedoc/ren2021964.html
- Banco Central do Brasil / ANCORD. *Resolução CMN n° 4.893 de 26/2/2021* (texto oficial).
  https://www.ancord.org.br/wp-content/uploads/2021/03/Resolucao-CMN-n-4.893-de-26_2_2021.pdf
- CISA. *Cyber-Attack Against Ukrainian Critical Infrastructure (IR-ALERT-H-16-056-01)*. 2016.
  https://www.cisa.gov/news-events/ics-alerts/ir-alert-h-16-056-01
- CISA / NSA / FBI. *People's Republic of China State-Sponsored Cyber Actor Living off the Land to
  Evade Detection* (Advisório conjunto AA24-038A). Fevereiro de 2024.
  https://www.cisa.gov/news-events/cybersecurity-advisories/aa24-038a
- Departamento de Energia dos EUA (DOE/CESER). *Colonial Pipeline Cyber Incident*.
  https://www.energy.gov/ceser/colonial-pipeline-cyber-incident
- E-ISAC / SANS ICS. *Analysis of the Cyber Attack on the Ukrainian Power Grid (TLP:White)*. 2016.
  https://media.kasperskycontenthub.com/wp-content/uploads/sites/43/2016/05/20081514/E-ISAC_SANS_Ukraine_DUC_5.pdf
- ENISA. *ENISA Threat Landscape 2025*. Outubro de 2025.
  https://www.enisa.europa.eu/publications/enisa-threat-landscape-2025
- FS-ISAC. *Heightened Cyber Threats are Testing the Operational Resilience of the Financial
  Sector (Navigating Cyber 2025)*. Maio de 2025.
  https://www.fsisac.com/newsroom/heightened-cyber-threats-are-testing-the-operational-resilience-of-the-financial-sector
  (ver também https://www.fsisac.com/navigatingcyber2025)
- FS-ISAC / Akamai. *DDoS: Here to Stay*. Março de 2024.
  https://www.fsisac.com/newsroom/pr-akamai-ddos-report-2024
- MITRE ATT&CK. *FIN7, G0046*. https://attack.mitre.org/groups/G0046/
- MITRE ATT&CK. *Matrix — ICS*. https://attack.mitre.org/matrices/ics/ e *Techniques — ICS*.
  https://attack.mitre.org/techniques/ics/
- MITRE ATT&CK. *Sandworm Team, G0034*. https://attack.mitre.org/groups/G0034/
- MITRE ATT&CK. *Version History*. https://attack.mitre.org/resources/versions/ e *Tactics —
  Enterprise*. https://attack.mitre.org/tactics/enterprise/
- National Crime Agency (Reino Unido). *The NCA announces the disruption of LockBit with Operation
  Cronos*. Fevereiro de 2024.
  https://www.nationalcrimeagency.gov.uk/the-nca-announces-the-disruption-of-lockbit-with-operation-cronos
- NIST. *NIST Releases First 3 Finalized Post-Quantum Encryption Standards*. Agosto de 2024.
  https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards
- NIST. *NIST Releases Version 2.0 of Landmark Cybersecurity Framework*. Fevereiro de 2024.
  https://www.nist.gov/news-events/news/2024/02/nist-releases-version-20-landmark-cybersecurity-framework
  (texto completo: NIST CSWP 29, https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf)
- NIST/CSRC. *NIST Special Publication (SP) 800-207, Zero Trust Architecture* (texto oficial).
  https://csrc.nist.gov/pubs/sp/800/207/final (PDF:
  https://nvlpubs.nist.gov/nistpubs/specialpublications/NIST.SP.800-207.pdf; extensão SP 800-207A:
  https://csrc.nist.gov/pubs/sp/800/207/a/final)
- ONS. *ONS propõe Procedimento de Rede sobre segurança cibernética*. 2020.
  https://www.ons.org.br/Paginas/Noticias/20200424-procedimentoderedesegurancacibernetica.aspx
- U.S. Department of the Treasury. *G7 CEG Quantum Roadmap*. Janeiro de 2026.
  https://home.treasury.gov/system/files/136/G7-CEG-Quantum-Roadmap.pdf
- World Economic Forum. *Global Cybersecurity Outlook 2026*. Janeiro de 2026.
  https://reports.weforum.org/docs/WEF_Global_Cybersecurity_Outlook_2026.pdf (ver também versão
  navegável: https://www.weforum.org/publications/global-cybersecurity-outlook-2026/in-full/executive-summary-6efae97d74/)
- World Economic Forum. *The Global Risks Report 2026: 21st edition*. Janeiro de 2026.
  https://reports.weforum.org/docs/WEF_Global_Risks_Report_2026.pdf (ver também:
  https://www.weforum.org/publications/global-risks-report-2026/in-full/global-risks-report-2026-key-findings/)

*Nota: Febraban aparece neste panorama sempre por meio de cobertura de imprensa que reproduz seus
dados (ver Categoria 4) — nenhum capítulo cita diretamente um relatório primário da Febraban com
URL própria, apenas notícias que atribuem a ela os números de prejuízo com fraude e adoção
tecnológica.*

### Categoria 3 — Casas de análise e cobertura jornalística especializada (corroboração secundária)

- ABA Banking Journal. *FS-ISAC releases annual report on financial sector cyber threats*. 2025.
  https://bankingjournal.aba.com/2025/05/fs-isac-releases-annual-report-on-financial-sector-cyber-threats/
- ABA Banking Journal. *G7 expert group releases cybersecurity 'roadmap' for post-quantum
  cryptography*. 2026. https://bankingjournal.aba.com/2026/01/g7-expert-group-releases-cybersecurity-roadmap-for-post-quantum-cryptography/
- Arctic Wolf. *NIST CSF 2.0: Govern Function*.
  https://arcticwolf.com/resources/blog/nist-csf-2-0-understanding-and-implementing-the-govern-function/
- ASIS International. *Verizon 2025 DBIR: Third-Party Involvement in Confirmed Security Breaches
  Doubled*. 2025. https://www.asisonline.org/security-management-magazine/latest-news/today-in-security/2025/april/verizon-dbir-2025/
- Axios. *Chinese hackers used Anthropic's AI to automate cyberattacks*. 2025.
  https://www.axios.com/2025/11/13/anthropic-china-claude-code-cyberattack
- Barracuda. *Agentic AI: The 2026 threat multiplier reshaping cyberattacks*. 2026.
  https://blog.barracuda.com/2026/02/27/agentic-ai--the-2026-threat-multiplier-reshaping-cyberattacks
- BleepingComputer. *Eletrobras, Copel energy companies hit by ransomware attacks*. 2021.
  https://www.bleepingcomputer.com/news/security/eletrobras-copel-energy-companies-hit-by-ransomware-attacks/
- BrightDefense. *150+ Deepfake Statistics (March 2026)*. 2026.
  https://www.brightdefense.com/resources/deepfake-statistics/
- CNN Business. *Arup revealed as victim of $25 million deepfake scam involving Hong Kong
  employee*. Maio de 2024. https://www.cnn.com/2024/05/16/tech/arup-deepfake-scam-loss-hong-kong-intl-hnk
- Cyble. *Deepfake-as-a-Service Exploded In 2025: 2026 Threats Ahead*. 2026.
  https://cyble.com/knowledge-hub/deepfake-as-a-service-exploded-in-2025/
- Cyble. *Hacktivist Attacks On Critical Infrastructure Surge In Q3 2025*.
  https://cyble.com/blog/hacktivist-attacks-critical-infrastructure-q3-2025/
- CyberHubs. *ENISA releases 2025 Threat Landscape report on Europe's cybersecurity challenges*.
  2025. https://cyberhubs.eu/enisa-releases-2025-threat-landscape-report-on-europes-cybersecurity-challenges/
- Cybernews. *Hackers claim oil giant Petrobras, alleging oil-rich maps theft*. 2025.
  https://cybernews.com/security/brazil-petrobras-ransomware-attack/
- CyberScoop. *CrowdStrike says attackers are moving through networks in under 30 minutes*. 2025.
  https://cyberscoop.com/crowdstrike-annual-global-threat-report-attack-breakout-time/
- CyberScoop. *Feds warn about foreign government-connected hackers aiming to disrupt vital
  industrial systems*. 2022. https://cyberscoop.com/cisa-doe-fbi-nsa-pipedream-chernovite-ics/
- CyberScoop. *Research shows data breach costs have reached an all-time high*. 2025.
  https://cyberscoop.com/ibm-cost-data-breach-2025/
- Cybersecurity Dive. *Financial services sees sharp increase in DDoS attacks as geopolitical
  tensions rise*. 2024. https://www.cybersecuritydive.com/news/ddos-financial-services-fsisac-akamai/709623/
- Cybersecurity Magazine. *Dragos: Operational Tech Under Increasing Risk of Attack*. 2026.
  https://cybermagazine.com/news/dragos-ot-ics-cybersecurity-report
- CyberSecurityNews. *CISA Releases Five ICS Advisories Covering Vulnerabilities, and Exploits
  Surrounding ICS*. 2025. https://cybersecuritynews.com/cisa-releases-five-ics-advisories-covering-vulnerabilities/
- Darknet.org.uk. *Initial Access Brokers (IAB) in 2025 — From Dark Web Listings to Supply Chain
  Ransomware Events*. https://www.darknet.org.uk/2025/11/initial-access-brokers-iab-in-2025-from-dark-web-listings-to-supply-chain-ransomware-events/
- DataBreachCost.com. *Data Breach Cost by Industry (IBM 2025)*. 2025.
  https://databreachcost.com/by-industry
- DataBreachCost.com. *Financial Services Data Breach Cost (2025): $5.56M, #2 Sector*. 2025.
  https://databreachcost.com/industry/financial-services
- DeepStrike. *Energy and Utilities Cybersecurity Statistics 2026: OT & Grid Risk*. 2026.
  https://deepstrike.io/blog/energy-utilities-cybersecurity-statistics
- DeepStrike. *Insider Threat Statistics 2025: Key Data & Defense Strategies*. 2025.
  https://deepstrike.io/blog/insider-threat-statistics-2025
- DeepStrike / agregadores de mercado. Estimativa de custo global de ataques à cadeia de
  suprimentos de software (USD 60 bilhões em 2025; USD 4,91 milhões por incidente) — URL específica
  não verificada de forma independente nesta pesquisa.
- dexpose.io. *Threat Actors | Types, Motivations, TTPs & How to Track Them*.
  https://www.dexpose.io/threat-actors/
- DQ Channels. *CrowdStrike 2026 threat report exposes new banking risks*. 2026.
  https://www.dqchannels.com/news/crowdstrike-2026-threat-report-exposes-new-banking-risks1-11837789
- Eftsure. *Deepfake statistics 2026: key facts for CFOs*.
  https://www.eftsure.com/statistics/deepfake-statistics/ (citando estimativa da Deloitte sobre
  perdas projetadas de fraude bancária por deepfake)
- GlobeNewswire (comunicado Sonatype). *Sonatype Research Reveals OSS Malware Grows 75% as Yearly
  Open Source Downloads Surpass 9.8 Trillion*. Janeiro de 2026.
  https://www.globenewswire.com/news-release/2026/01/28/3227372/0/en/Sonatype-Research-Reveals-OSS-Malware-Grows-75-as-Yearly-Open-Source-Downloads-Surpass-9-8-Trillion.html
- Halcyon. *Verizon DBIR Shows Ransomware Involved in 44% of Data Breaches*. 2025.
  https://www.halcyon.ai/blog/verizon-dbir-shows-ransomware-involved-in-44-of-data-breaches
- HighTable. *ISO 27001 Annex A Controls: The Complete 2022 Reference List (93 Controls)*.
  https://hightable.io/iso-27001-annex-a-controls-reference-guide/
- HSToday. *2026 Global Threat Intelligence Report Highlights Rise in Agentic AI Cybercrime*.
  https://www.hstoday.us/subject-matter-areas/cybersecurity/2026-global-threat-intelligence-report-highlights-rise-in-agentic-ai-cybercrime/
- Industrial Cyber. *ENISA 2025 Threat Landscape report highlights EU faces escalating hacktivist
  attacks and state-aligned cyber threats*. 2025.
  https://industrialcyber.co/reports/enisa-2025-threat-landscape-report-highlights-eu-faces-escalating-hacktivist-attacks-and-state-aligned-cyber-threats/
- Industrial Cyber. *Half of 2025 ransomware attacks hit critical sectors as manufacturing,
  healthcare, and energy top global targets*. 2025.
  https://industrialcyber.co/reports/half-of-2025-ransomware-attacks-hit-critical-sectors-as-manufacturing-healthcare-and-energy-top-global-targets/
- Industrial Cyber. *MITRE ATT&CK v19 brings structural overhaul, industrial visibility, detection
  strategies as AI-driven attacks emerge*. 2026.
  https://industrialcyber.co/industrial-cyber-attacks/mitre-attck-v19-brings-structural-overhaul-industrial-visibility-detection-strategies-as-ai-driven-attacks-emerge/
- Industrial Cyber. *MITRE Reveals OT/ICS Attack Tactics and Techniques*.
  https://industrialcyber.co/reports/mitre-reveals-ot-ics-attack-tactics-and-techniques/
- Industrial Cyber. *OT cybersecurity becomes a board-level priority as industrial security
  maturity rises, Fortinet finds*. 2025.
  https://industrialcyber.co/industrial-cyber-attacks/ot-cybersecurity-becomes-a-board-level-priority-as-industrial-security-maturity-rises-fortinet-finds/
- Innofactor. *Five key takeaways from the Microsoft Digital Defense Report 2025*. 2025.
  https://blog.innofactor.com/en/platforms/five-key-takeaways-from-the-microsoft-digital-defense-report-2025
- ISMS.online. *ISO 27001:2022 Annex A Explained & Simplified*.
  https://www.isms.online/iso-27001/annex-a-2022/
- Kiteworks. *How Shadow AI Costs Companies $670K Extra: IBM's 2025 Breach Report*. 2025.
  https://www.kiteworks.com/cybersecurity-risk-management/ibm-2025-data-breach-report-ai-risks/
- Kiteworks. *Insider Threats Cost $2.7M: 2025 Ponemon Report Reveals 45% of Data Breaches Come
  From Within*. 2025. https://www.kiteworks.com/cybersecurity-risk-management/hidden-enemy-within-decoding-the-2025-ponemon-institute-report-on-insider-threats/
- Libertify. *Microsoft Digital Defense Report 2025: Key Cybersecurity Threats and Trends*.
  https://www.libertify.com/interactive-library/microsoft-digital-defense-report-2025-cybersecurity-threats/
- Libertify. *ENISA Threat Landscape 2025 Cybersecurity Analysis*.
  https://www.libertify.com/interactive-library/enisa-threat-landscape-2025-cybersecurity-analysis/
- MIT Technology Review. *Triton is the world's most murderous malware, and it's spreading*. Março
  de 2019. https://www.technologyreview.com/2019/03/05/103328/cybersecurity-critical-infrastructure-triton-malware/
- Morgan Lewis. *Key Takeaways from the CrowdStrike Global Threat Report 2025*. 2025.
  https://www.morganlewis.com/blogs/sourcingatmorganlewis/2025/08/key-takeaways-from-the-crowdstrike-global-threat-report-2025
- North Carolina State University — ERM Initiative. *Executive Takeaways from the World Economic
  Forum's Global Risks Report 2026*. 2026.
  https://erm.ncsu.edu/resource-center/executive-takeaways-from-the-world-economic-forums-global-risks-report-2026/
- PR Newswire. *Nozomi Networks Labs Report Finds Wireless Networks Unprotected as Threats to
  Critical Infrastructure Escalate*. 2025.
  https://www.prnewswire.com/news-releases/nozomi-networks-labs-report-finds-wireless-networks-unprotected-as-threats-to-critical-infrastructure-escalate-302385820.html
- QNSQY. *NIST FIPS 203/204/205: The Complete Guide*.
  https://quantumsequrity.com/blog/nist-fips-guide
- SC Media. *Exploits still top entry point, says Mandiant report*. 2025.
  https://www.scworld.com/brief/exploits-still-top-entry-point-says-mandiant-report
- Security Boulevard. *Top Sectors Under Cyberattack in 2025*. 2025.
  https://securityboulevard.com/2025/12/top-sectors-under-cyberattack-in-2025/
- SecurityWeek. *China's Volt Typhoon Hackers Dwelled in US Electric Grid for 300 Days*. 2026.
  https://www.securityweek.com/chinas-volt-typhoon-hackers-dwelled-in-us-electric-grid-for-300-days/
- SecurityWeek. *'Industroyer' ICS Malware Linked to Ukraine Power Grid Attack*. 2017.
  https://www.securityweek.com/industroyer-ics-malware-linked-ukraine-power-grid-attack/
- SecurityWeek. *Nearly 30 Alleged Victims of Oracle EBS Hack Named on Cl0p Ransomware Site*. 2025.
  https://www.securityweek.com/nearly-30-alleged-victims-of-oracle-ebs-hack-named-on-cl0p-ransomware-site/
- Shattered.io. *Agentic AI Security: $4.7M Breaches, 92% Alarmed [2026]*.
  https://shattered.io/agentic-ai-security-2026/
- SOCRadar. *CISA Industrial Control Systems (ICS) Advisories Recap for 2025*. 2025.
  https://socradar.io/blog/cisa-industrial-control-systems-ics-advisories-2025/
- StationX. *Deepfake Statistics [2026]: Growth, Fraud & Detection Data*. 2026.
  https://app.stationx.net/articles/deepfake-statistics
- StormWall. *DDoS Trends in Q1 2026: Industry Analysis*. 2026.
  https://stormwall.network/resources/blog/ddos-attacks-in-q1-2026
- TaoSecurity. *Mandiant Global Median Dwell Time Deteriorates from 11 to 14 Days*. 2026.
  https://taosecurity.blogspot.com/2026/03/mandiant-global-median-dwell-time.html
- TechTarget. *Alphv/BlackCat leak site goes down in possible exit scam*.
  https://www.techtarget.com/searchsecurity/news/366572373/Alphv-BlackCat-leak-site-goes-down-in-possible-exit-scam
- TechTarget. *Dragos: Ransomware attacks against industrial orgs up 87%*. 2025.
  https://www.techtarget.com/searchsecurity/news/366619652/Dragos-Ransomware-attacks-against-industrial-orgs-up-87
- The Hacker News. *149 Hacktivist DDoS Attacks Hit 110 Organizations in 16 Countries After Middle
  East Conflict*. Março de 2026. https://thehackernews.com/2026/03/149-hacktivist-ddos-attacks-hit-110.html
- The Hacker News. *Chinese Hackers Use Anthropic's AI to Launch Automated Cyber Espionage
  Campaign*. 2025. https://thehackernews.com/2025/11/chinese-hackers-use-anthropics-ai-to.html
- The Hacker News. *Exit Scam: BlackCat Ransomware Group Vanishes After $22 Million Payout*. Março
  de 2024. https://thehackernews.com/2024/03/exit-scam-blackcat-ransomware-group.html
- The Hacker News. *Microsoft and CrowdStrike Launch Shared Threat Actor Glossary to Cut
  Attribution Confusion*. 2025. https://thehackernews.com/2025/06/microsoft-and-crowdstrike-launch-shared.html
- The Hacker News. *RansomHub Went Dark April 1; Affiliates Fled to Qilin, DragonForce Claimed
  Control*. Abril de 2025. https://thehackernews.com/2025/04/ransomhub-went-dark-april-1-affiliates.html
- The Record (Recorded Future News). *FrostyGoop malware left 600 Ukrainian households without heat
  this winter*. 2024. https://therecord.media/frostygoop-malware-ukraine-heat
- TheBrightByte. *Supply Chain Attacks 2024-2026: XZ, npm, and PyPI Lessons*.
  https://thebrightbyte.com/playbook/insights/supply-chain-attacks-xz-npm-pypi
- TheHackerNews. *US Warns of APT Hackers Targeting ICS/SCADA Devices*. Abril de 2022.
  https://thehackernews.com/2022/04/us-warns-of-apt-hackers-targeting.html
- Unite.AI. *Black Kite's 2026 Financial Services Report Warns of a Growing Cybersecurity Crisis
  Across Banking and Investment Firms*. 2026.
  https://www.unite.ai/black-kites-2026-financial-services-report-warns-of-a-growing-cybersecurity-crisis-across-banking-and-investment-firms/
- Versa Networks. *Key Insights from Verizon 2025 Data Breach Report*. 2025.
  https://versa-networks.com/blog/2025-verizon-dbir-inside-cybersecurity-trends-from-12000-data-breaches/
- Wikipedia. *Colonial Pipeline ransomware attack*.
  https://en.wikipedia.org/wiki/Colonial_Pipeline_ransomware_attack
- Wikipedia. *Industroyer*. https://en.wikipedia.org/wiki/Industroyer
- Wikipedia. *Sandworm (hacker group)*. https://en.wikipedia.org/wiki/Sandworm_(hacker_group)
- Wikipedia. *Triton (malware)*. https://en.wikipedia.org/wiki/Triton_(malware)

### Categoria 4 — Fontes nacionais brasileiras

- Agência Brasil (EBC). *BC suspende três instituições do Pix após ataque cibernético*. Julho de
  2025. https://agenciabrasil.ebc.com.br/economia/noticia/2025-07/bc-suspende-tres-instituicoes-do-pix-apos-ataque-cibernetico
- Canaltech. *Eletrobras e Copel são vítimas de ataques de ransomware*. 2021.
  https://canaltech.com.br/seguranca/eletrobras-e-copel-sao-vitimas-de-ataques-de-ransomware-178557/
- Contábeis (citando ADDP). *Golpes via Pix: 28 milhões de casos em 2025 e como combatê-los*. 2025.
  https://www.contabeis.com.br/noticias/74404/golpes-via-pix-28-milhoes-de-casos-em-2025-e-como-combate-los/
- Convergência Digital. *Open Finance: Brasil lidera ranking global com 128 milhões de
  consentimentos ativos*. Janeiro de 2026.
  https://convergenciadigital.com.br/mercado/open-finance-brasil-lidera-ranking-global-com-128-milhoes-de-consentimentos-ativos/
- Data Rudder. *Data Report Pix 2025: a segurança em pagamentos instantâneos*. 2025.
  https://datarudder.com/report-pix-pagamentos-instantaneos/
- Diário do Grande ABC. *Fintech é alvo de ataque cibernético que desvia R$ 26 milhões*. Outubro de
  2025. https://www.dgabc.com.br/Noticia/4264537/fintech-e-alvo-de-ataque-cibernetico-que-desvia-rs-26-milhoes
- FEBRABAN Tech. *Quase 4 em cada 10 brasileiros já sofreram golpe, aponta pesquisa da Febraban*.
  2025. https://febrabantech.febraban.org.br/temas/seguranca/quase-4-em-cada-10-brasileiros-ja-sofreram-golpe-aponta-pesquisa-da-febraban
- Finsiders Brasil. *BC suspende do Pix os participantes Transfeera, Nuoro Pay e Soffy
  (atualização)*. Julho de 2025.
  https://finsidersbrasil.com.br/reportagem-exclusiva-fintechs/bc-suspende-os-participantes-do-pix-transfeera-nuoro-pay-e-soffy/
- Finsiders Brasil. *Golpes com Pix dão prejuízos de quase R$ 3 bi em dois anos, diz Febraban*.
  2025. https://finsidersbrasil.com.br/eventos/golpes-com-pix-dao-prejuizos-de-quase-r-3-bi-em-dois-anos-diz-febraban/
- Hackread. *Everest Ransomware Says It Breached Brazilian Energy Giant Petrobras*. Novembro de
  2025. https://hackread.com/everest-ransomware-brazil-petrobras-breach/
- InfoMoney. *Banco Neon confirma vazamento de dados, mas nega 30 milhões de clientes afetados*.
  Fevereiro de 2025. https://www.infomoney.com.br/consumo/dados-de-mais-de-30-milhoes-de-clientes-do-banco-neon-foram-vazados-diz-site/
- ISA São Paulo Section. *Cibersegurança Industrial e a Norma ISA/IEC 62443: Essencial para
  Engenheiros e Técnicos de Produção*.
  https://isasp.org.br/ciberseguranca-industrial-e-a-norma-isa-iec-62443-essencial-para-engenheiros-e-tecnicos-de-producao/
- ISC Brasil. *Aneel inicia fiscalização da segurança cibernética na redes de energia do país*.
  2025. https://www.iscbrasil.com.br/pt-br/blog/seguranca-publica/aneel-inicia-fiscalizacao-da-seguranca-cibernetica-na-redes-de-e.html
- Migalhas. *Instituições financeiras: Política de segurança cibernética*.
  https://www.migalhas.com.br/depeso/343724/instituicoes-financeiras-politica-de-seguranca-cibernetica
- Mixvale. *Banco Neon sofre vazamento de dados de 30 milhões de clientes e alerta para possíveis
  golpes*. Fevereiro de 2025.
  https://www.mixvale.com.br/2025/02/12/banco-neon-sofre-vazamento-de-dados-de-30-milhoes-de-clientes-e-alerta-para-possiveis-golpes/
- NDM Advogados. *O que muda para a segurança cibernética das instituições autorizadas até março
  de 2026 com as Resoluções BCB 538/2025 e CMN 5.274/2025*. 2025.
  https://ndmadvogados.com.br/artigo/seguranca-cibernetica-bcb-538-cmn-5274/
- O Setor Elétrico. *IEC 62443: reforçando a segurança cibernética em infraestrutura crítica*.
  https://www.osetoreletrico.com.br/iec-62443-reforcando-a-seguranca-cibernetica-em-infraestrutura-critica/
- Poder360 (citando Febraban). *Golpes causaram prejuízo de R$ 10,1 bi em 2024, diz Febraban*.
  2025. https://www.poder360.com.br/poder-economia/golpes-causaram-prejuizo-de-r-101-bi-em-2024-diz-febraban/
- PwC Brasil. *Resolução Normativa da Aneel 964: sua empresa está preparada para cumpri-la?*. 2022.
  https://www.pwc.com.br/pt/estudos/setores-atividade/energia/2022/resolucao-normativa-da-aneel-964.html
- Rádio Senado. *Mais de 24 milhões de pessoas foram vítimas de golpes pelo Pix*. 2025.
  https://www12.senado.leg.br/radio/1/noticia/2025/08/18/mais-de-24-milhoes-de-pessoas-foram-vitimas-de-golpes-pelo-pix
- SecOffice. *Resolução CMN 4.893: Guia Completo sobre Segurança Cibernética para Instituições
  Financeiras*. https://secoffice.com.br/blog/resolucao-cmn-4-893-guia-completo-sobre-seguranca-cibernetica-para-instituicoes-financeiras/
- TechTudo. *Ataque hacker desvia R$ 26 milhões; entenda caso contra fintech brasileira*. Outubro
  de 2025. https://www.techtudo.com.br/noticias/2025/10/ataque-hacker-desvia-r-26-milhoes-entenda-caso-contra-fintech-brasileira-edsoftwares.ghtml
- TI Inside. *Open Finance: Brasil lidera ranking global com 128 milhões de consentimentos
  ativos*. Janeiro de 2026.
  https://tiinside.com.br/22/01/2026/open-finance-brasil-lidera-ranking-global-com-128-milhoes-de-consentimentos-ativos/

---

## Parte 2 — Catálogo de vendors e organizações

> Tabela de referência rápida com os principais vendors, casas de análise e órgãos do mercado de
> cibersegurança relevantes a este panorama. A coluna "Relatório/recurso-âncora" cita o título
> exato quando confirmado por uma citação deste repositório (ver Parte 1); quando o vendor não foi
> citado diretamente, descreve o tipo de recurso pelo qual a organização é conhecida, sem inventar
> um título específico. A coluna "Foco" indica se a organização é mais relevante ao recorte
> financeiro, energia, ou a ambos os setores deste panorama.

| Nome | Categoria (nível da hierarquia) | Relatório/recurso-âncora | Foco |
|:--------------------------------|:---------------------------------------|:----------------------------------------------------------------------|:---:|
| Gartner | 3 — Casas de análise | Magic Quadrant / Hype Cycle de Cibersegurança (recurso genérico do gênero, título específico não citado neste panorama) | Ambos |
| Forrester | 3 — Casas de análise | Forrester Wave — relatórios comparativos de mercado de segurança (recurso genérico) | Ambos |
| Tempest | 4 — Nacional BR | Boletins e pesquisas de ameaça sobre o cenário brasileiro (título específico não confirmado nesta pesquisa) | Financeiro |
| NewSpace (New Space) | 4 — Nacional BR | Relatórios/boletins de threat intelligence sobre o Brasil (título específico não confirmado) | Ambos |
| ISH Tecnologia | 4 — Nacional BR | Boletins de threat intelligence e serviços de MSSP no Brasil (título específico não confirmado) | Ambos |
| Redbelt Security | 4 — Nacional BR | Relatórios e serviços de threat intelligence/MDR no Brasil (título específico não confirmado) | Ambos |
| Cipher | 4 — Nacional BR | Boletins de threat intelligence e serviços MSSP no Brasil (título específico não confirmado) | Ambos |
| Unit 42 (Palo Alto) | 1 — Vendor/telemetria | Unit 42 Incident Response Report / pesquisa de threat intelligence (recurso genérico) | Ambos |
| Palo Alto Networks | 1 — Vendor/telemetria | *What Is NIST SP 800-207?* / *Harvest Now, Decrypt Later* (Cyberpedia) | Ambos |
| Cisco | 1 — Vendor/telemetria | Cisco/Talos Annual Cybersecurity Threat Report (recurso genérico) | Ambos |
| WEF | 2 — Órgãos/consórcios | *Global Cybersecurity Outlook 2026* / *Global Risks Report 2026* | Ambos |
| IBM (X-Force) | 1 — Vendor/telemetria | *Cost of a Data Breach Report 2025* | Ambos |
| CERT.br | 2 — Órgãos/consórcios | Estatísticas de incidentes reportados no Brasil (cert.br/stats — recurso genérico) | Ambos |
| Trellix | 1 — Vendor/telemetria | Trellix Threat Report (recurso genérico, mencionado na hierarquia do capítulo 00) | Ambos |
| Linux Foundation | 2 — Órgãos/consórcios | Pesquisas sobre segurança de software open source (ex.: iniciativas ligadas à OpenSSF) | Ambos |
| Microsoft | 1 — Vendor/telemetria | *Microsoft Digital Defense Report 2025* | Ambos |
| Azure | 1 — Vendor/telemetria | Telemetria de nuvem reportada via Microsoft Digital Defense Report | Ambos |
| AWS | 1 — Vendor/telemetria | Whitepapers e relatórios de segurança na nuvem AWS (recurso genérico) | Ambos |
| Google Cloud (GCP) | 1 — Vendor/telemetria | Google Cloud Threat Horizons Report / M-Trends (via Mandiant) | Ambos |
| CrowdStrike | 1 — Vendor/telemetria | *2025/2026 Global Threat Report* / *CrowdStrike 2026 Financial Services Threat Landscape Report* | Ambos |
| Google | 1 — Vendor/telemetria | Google Threat Analysis Group (TAG) — pesquisa de ameaças (recurso genérico) | Ambos |
| Anthropic | 1 — Vendor/telemetria | *Disrupting the first reported AI-orchestrated cyber espionage campaign* | Ambos |
| OpenAI | 1 — Vendor/telemetria | Relatórios de disrupção de uso indevido de IA por atores maliciosos (recurso genérico) | Ambos |
| Juniper Networks | 1 — Vendor/telemetria | Juniper Threat Labs — pesquisa de ameaças de rede (recurso genérico) | Ambos |
| Zscaler | 1 — Vendor/telemetria | ThreatLabz Report (recurso genérico) | Ambos |
| Check Point | 1 — Vendor/telemetria | *The State of Ransomware — Q3 2025* (Check Point Research) | Ambos |
| Cloudflare | 1 — Vendor/telemetria | Cloudflare DDoS Threat Report (recurso genérico) | Ambos |
| SentinelOne | 1 — Vendor/telemetria | *What Is the Purdue Model?* (Cybersecurity 101) | Energia |
| Okta | 1 — Vendor/telemetria | Relatórios de segurança de identidade (recurso genérico) | Financeiro |
| Mandiant (Google Cloud) | 1 — Vendor/telemetria | *M-Trends 2025* | Ambos |
| Splunk (Cisco) | 1 — Vendor/telemetria | State of Security Report (recurso genérico) | Ambos |
| Trend Micro | 1 — Vendor/telemetria | *Unveiling the Fallout: Operation Cronos' Impact on LockBit* | Ambos |
| Kaspersky | 1 — Vendor/telemetria | Kaspersky ICS CERT — *Threat Landscape for Industrial Automation Systems* (série trimestral; Q3/2025, Q4/2025 e Q1/2026 incorporados) | Energia |
| Sophos | 1 — Vendor/telemetria | State of Ransomware Report (recurso genérico anual da Sophos) | Ambos |
| Proofpoint | 1 — Vendor/telemetria | State of the Phish Report (recurso genérico) | Financeiro |
| CyberArk | 1 — Vendor/telemetria | Identity Security Threat Landscape Report (recurso genérico) | Ambos |
| Tenable | 1 — Vendor/telemetria | Pesquisa de exposição e risco em nuvem/OT (recurso genérico) | Ambos |
| Rapid7 | 1 — Vendor/telemetria | *Initial Access Brokers have Shifted to High-Value Targets and Premium Pricing* | Ambos |
| Qualys | 1 — Vendor/telemetria | Pesquisa de vulnerabilidades e TruRisk (recurso genérico) | Ambos |
| Darktrace | 1 — Vendor/telemetria | Relatório anual de ameaças com IA (recurso genérico) | Ambos |
| Akamai | 1 — Vendor/telemetria | *DDoS: Here to Stay* (com FS-ISAC) | Financeiro |
| Broadcom (Symantec) | 1 — Vendor/telemetria | Pesquisa do Symantec Threat Hunter Team (recurso genérico) | Ambos |
| Dragos | 1 — Vendor/telemetria | *OT/ICS Cybersecurity Year in Review* (2025/2026) | Energia |
| Nozomi Networks | 1 — Vendor/telemetria | *OT/IoT Cybersecurity Trends & Insights* | Energia |
| Claroty | 1 — Vendor/telemetria | Pesquisa Team82 — *Industroyer2 Variant Surfaces...* | Energia |
| ENISA | 2 — Órgãos/consórcios | *ENISA Threat Landscape 2025* | Ambos |
| NIST | 2 — Órgãos/consórcios | *Cybersecurity Framework (CSF) 2.0* / *SP 800-207 Zero Trust Architecture* | Ambos |
| CISA | 2 — Órgãos/consórcios | Advisórios ICS e conjuntos (ex.: AA24-038A) | Energia |
| FS-ISAC | 2 — Órgãos/consórcios | *Navigating Cyber 2025* | Financeiro |
| E-ISAC | 2 — Órgãos/consórcios | *Analysis of the Cyber Attack on the Ukrainian Power Grid* (com SANS ICS) | Energia |
| Bacen | 2 — Órgãos/consórcios | Resoluções CMN/BCB sobre segurança cibernética (ex.: CMN 4.893, BCB 538/2025) | Financeiro |
| Febraban | 2 — Órgãos/consórcios | Pesquisa Febraban de Tecnologia Bancária / dados de fraude (citados via imprensa) | Financeiro |
| ANEEL | 2 — Órgãos/consórcios | *Resolução Normativa nº 964* / fiscalização de segurança cibernética | Energia |
| ONS | 2 — Órgãos/consórcios | *Procedimento de Rede sobre segurança cibernética* | Energia |

---

## Parte 3 — Vozes de Referência

> Catálogo curado de pessoas cuja obra — jornalística, técnica, de pesquisa ou de política pública
> — ajuda a contextualizar o cenário de risco cibernético discutido neste panorama. Os perfis
> abaixo são deliberadamente conservadores: onde não há certeza sobre um cargo atual específico ou
> uma data exata, descreve-se a área de atuação em vez de afirmar um título preciso. Nenhuma
> citação direta é atribuída a nenhuma destas pessoas — as contribuições descritas referem-se a
> obras públicas amplamente conhecidas (livros, reportagens, pesquisa técnica), não a declarações
> pontuais.

### Perfis dedicados

**Andy Greenberg**
- *Quem é:* jornalista de segurança da revista *Wired*, autor do livro *Sandworm: A New Era of
  Cyberwar and the Hunt for the Kremlin's Most Dangerous Hackers*.
- *Por que importa:* sua reportagem investigativa de longo prazo sobre o grupo Sandworm é uma das
  referências mais citadas do jornalismo de cibersegurança sobre ataques a infraestrutura de
  energia com motivação geopolítica.
- *Contribuição ao tema:* documentou em profundidade os ataques à rede elétrica ucraniana
  (Industroyer/Industroyer2) e o worm NotPetya — eventos citados nos capítulos 01, 03 e 04 deste
  panorama como marcos históricos de ataque cibernético a infraestrutura energética.

**Dmitri Alperovitch**
- *Quem é:* cofundador e ex-diretor de tecnologia da CrowdStrike; atualmente à frente de uma
  organização de análise de políticas de segurança nacional (Silverado Policy Accelerator).
- *Por que importa:* ajudou a consolidar a prática de atribuição nomeada de atores de ameaça
  (o modelo de "adversários" com codinome) que hoje sustenta relatórios comerciais como o
  CrowdStrike Global Threat Report, citado extensivamente neste panorama.
- *Contribuição ao tema:* o framework de atribuição e nomenclatura de adversários que ele ajudou a
  popularizar é relevante tanto para grupos financeiros (ex.: FIN7) quanto para atores ligados a
  energia (ex.: Sandworm, Volt Typhoon), ambos discutidos no capítulo 05.

**Nicole Perlroth**
- *Quem é:* ex-jornalista de cibersegurança do *The New York Times*, autora do livro *This Is How
  They Tell Me the World Ends*, sobre o mercado global de vulnerabilidades zero-day.
- *Por que importa:* sua obra é referência para entender a economia de exploits que alimenta tanto
  ataques a infraestrutura crítica quanto a instituições financeiras.
- *Contribuição ao tema:* mapeou o mercado de zero-days e o papel de corretores de acesso inicial
  (*initial access brokers*), tema tratado diretamente no capítulo 05 deste panorama.

**Bruce Schneier**
- *Quem é:* criptógrafo, pesquisador e escritor, autor de obras como *Applied Cryptography* e
  *Click Here to Kill Everybody*; voz influente sobre a economia da segurança da informação.
- *Por que importa:* sua análise da "economia da segurança" — por que os incentivos de mercado nem
  sempre produzem sistemas seguros — é diretamente relevante à discussão sobre regulação (Bacen,
  ANEEL) versus resposta de mercado.
- *Contribuição ao tema:* fornece o arcabouço conceitual para entender por que infraestrutura
  crítica de energia exige regulação mandatória enquanto o setor financeiro também responde a
  incentivos de reputação e concorrência — contraste discutido no capítulo 04 (Comparativo).

**Brian Krebs**
- *Quem é:* jornalista investigativo, autor do blog *KrebsOnSecurity*, especializado em cibercrime
  financeiro, fraude de cartões e ecossistemas criminosos online.
- *Por que importa:* referência mundial em investigação de fraude bancária e mercados criminosos,
  com décadas de cobertura de casos reais de comprometimento financeiro.
- *Contribuição ao tema:* cobertura seminal de grupos de fraude financeira e do ecossistema de
  ransomware-as-a-service, tema central do capítulo 05 (Atores e TTPs) deste panorama.

**Mikko Hyppönen**
- *Quem é:* pesquisador de segurança finlandês, ligado à WithSecure (empresa sucessora da
  F-Secure), com décadas de análise de malware, incluindo ameaças a sistemas industriais.
- *Por que importa:* uma das vozes mais duradouras da indústria em pesquisa de malware e leitura de
  tendências de longo prazo.
- *Contribuição ao tema:* perspectiva histórica sobre a evolução do malware — do vírus tradicional
  ao malware industrial (ICS) — relevante à leitura de tendências de longo prazo do capítulo 06.

**Jen Easterly**
- *Quem é:* ex-diretora da CISA (Cybersecurity and Infrastructure Security Agency dos EUA), à
  frente da agência durante um período de intensa publicação de advisórios sobre infraestrutura
  crítica.
- *Por que importa:* sob sua gestão, a CISA publicou advisórios centrais para este panorama (ex.:
  sobre o grupo Volt Typhoon) e promoveu a agenda de segurança desde a concepção ("secure by
  design").
- *Contribuição ao tema:* os advisórios da CISA sobre atores estatais mirando a rede elétrica dos
  EUA, citados nos capítulos 01, 03, 05 e 08 deste panorama, refletem diretamente a agenda
  institucional que ela liderou.

**Lesley Carhart**
- *Quem é:* especialista em resposta a incidentes digitais (DFIR) com foco em ambientes de
  tecnologia operacional (OT/ICS), ligada à Dragos.
- *Por que importa:* uma das vozes mais reconhecidas globalmente em forense digital aplicada a
  sistemas de controle industrial — o domínio central do capítulo 03 (Setor Energia).
- *Contribuição ao tema:* atuação prática e de formação em resposta a incidentes especificamente
  para ambientes industriais, o mesmo domínio que sustenta os relatórios *Dragos OT/ICS
  Cybersecurity Year in Review* citados repetidamente neste panorama.

**Katie Moussouris**
- *Quem é:* especialista em política de divulgação de vulnerabilidades e programas de recompensa
  por bugs (*bug bounty*); fundadora de uma consultoria dedicada ao tema (Luta Security), com
  passagens por Microsoft e HackerOne.
- *Por que importa:* ajudou a formalizar programas de divulgação coordenada de vulnerabilidades
  hoje adotados por governos e grandes empresas.
- *Contribuição ao tema:* o modelo de *bug bounty* e divulgação responsável que ela ajudou a
  estruturar é a contraparte defensiva do mercado de exploits descrito por Nicole Perlroth,
  relevante à gestão de vulnerabilidades em ambos os setores deste panorama.

**Troy Hunt**
- *Quem é:* criador do *Have I Been Pwned* (HIBP), serviço público de verificação de vazamentos de
  dados; pesquisador de segurança independente.
- *Por que importa:* sua base agregada de violações de dados é referência mundial para quantificar
  exposição de credenciais vazadas.
- *Contribuição ao tema:* infraestrutura pública de referência para avaliar exposição de
  credenciais de clientes, tema diretamente relevante ao caso de vazamento do Banco Neon citado no
  capítulo 02 (Setor Financeiro) deste panorama.

### Outras vozes (menção honrosa)

- **Eugene Kaspersky** — fundador e CEO da Kaspersky, empresa por trás do Kaspersky ICS CERT,
  citado neste panorama como fonte de telemetria sobre ameaças a sistemas industriais.
- **Kevin Beaumont** — pesquisador de segurança independente, conhecido por análises técnicas
  rápidas de campanhas de ransomware e vulnerabilidades críticas em redes corporativas.
- **Graham Cluley** — comentarista e podcaster de segurança, veterano da indústria, coapresentador
  do podcast *Smashing Security*.
- **Daniel Miessler** — pesquisador e escritor focado na interseção entre segurança da informação,
  inteligência artificial e engenharia de produto.
- **Anton Chuvakin** — analista de segurança com passagens por Gartner e Google Cloud/Chronicle,
  referência em SIEM e em detecção e resposta a incidentes.
- **Theresa Payton** — ex-diretora de tecnologia da informação da Casa Branca, hoje consultora em
  cibersegurança e prevenção de fraude, com foco no setor financeiro.
- **Chuck Brooks** — acadêmico e comentarista sobre cibersegurança e tecnologias emergentes, ligado
  à Georgetown University.
- **Keren Elazari** — pesquisadora israelense e palestrante (TED), analista de tendências em
  hacking ético e segurança ofensiva.
- **Jake Williams** ("MalwareJake") — ex-analista ligado à comunidade de inteligência dos EUA,
  hoje pesquisador e instrutor em resposta a incidentes e forense digital.
- **David Kennedy** — fundador da consultoria TrustedSec, criador da ferramenta de teste de
  intrusão Social-Engineer Toolkit (SET).
- **Eric Cole** — consultor de segurança e ex-instrutor do SANS Institute, autor de obras sobre
  defesa em profundidade.
- **Shira Rubinoff** — presidente e consultora de cibersegurança, palestrante com foco em liderança
  e cultura organizacional de segurança.
- **Magda Chelly** — executiva de segurança da informação (CISO) e fundadora da Responsible Cyber,
  com foco em segurança para pequenas e médias empresas e diversidade na área.
- **Richard Stiennon** — analista de mercado de cibersegurança, autor do *Security Yearbook*,
  acompanha a indústria de fornecedores de segurança.
- **Joseph Steinberg** — autor e consultor de cibersegurança, colunista sobre privacidade e
  tecnologias emergentes.

---

## Parte 4 — Fontes operacionais (camada ao vivo do painel)

> As três partes anteriores catalogam a evidência dos **capítulos** — relatórios já publicados,
> submetidos à regra de duas fontes independentes. Esta parte cataloga outra coisa: as fontes que
> abastecem as abas operacionais do painel público ([score.cecyber.com](https://score.cecyber.com)),
> que mostram indicadores observados nos últimos dias, não estatística setorial consolidada.
>
> A distinção está fundamentada no capítulo 00 e é deliberada. Aqui a unidade de análise é o
> indicador individual, a evidência é um fato pontual reportado por uma fonte, e o ritmo é de
> minutos — nada disso passa, nem deveria passar, pela regra de duas fontes que rege os capítulos.
> O que substitui aquela regra é a governança descrita em 4.5: filtro de TLP, publicação em defang
> e rotulagem explícita de reivindicação não verificada.

### 4.1 — Fontes em uso

| Fonte | Tipo de acesso | Pergunta que responde | Recorte | Licença/uso | Em uso desde |
|:-----------------------------------|:-------------------------|:-----------------------------------------------------|:-------------------------------------------|:-------------------------------------------|:-----------|
| Instância MISP própria (VM CECyber) | API `restSearch` (local) | Que infraestrutura maliciosa existe agora | Por família e tag da taxonomia financeira | Feeds abertos TLP:WHITE/CLEAR sincronizados | 12/08/2026 |
| ThreatFox (abuse.ch), API direta | API com chave gratuita | Qual família de malware está por trás do indicador | Por família | Uso justo (*fair use*) com atribuição | 12/08/2026 |
| ransomware.live — recorte setorial | API pública (`sectorvictims`) | Quem está sendo atacado no setor financeiro | Explícito na fonte (*Financial Services*), global | Reivindicações públicas de grupos de extorsão | 12/08/2026 |
| ransomware.live — recorte Brasil | API pública (`countryvictims`) | Quem está sendo atacado no Brasil, em todos os setores | País (BR), com o setor rotulado por vítima | Reivindicações públicas de grupos de extorsão | 17/08/2026 |
| CISA KEV | Catálogo oficial em JSON | O que corrigir primeiro | Transversal, sem recorte setorial | Domínio público (governo dos EUA) | 12/08/2026 |

Duas escolhas de coleta que a tabela não mostra e mudam o resultado:

- O **ThreatFox é consumido em duas vias de propósito** — pelo MISP e por API direta. O MISP
  importa feed CSV como um evento agregado, e a família de malware por indicador se perde na
  importação; é justamente o campo em que o recorte financeiro se apoia. A API direta o preserva.
- O **ransomware.live é consultado pelo endpoint setorial, não pelo de vítimas recentes**. O de
  recentes devolve as 100 últimas vítimas de todos os setores — na prática uns três dias e meia
  dúzia de casos financeiros. Anunciar isso como janela de 90 dias seria falso. O arquivo setorial
  cobre o setor desde 2017.

### 4.2 — Feeds abertos habilitados na instância MISP

A prioridade é feed em **formato MISP**, não CSV, pelo motivo descrito acima: o formato MISP
preserva tag por atributo e o campo de comentário; o CSV chega como atributo nu. Medido nesta
instância — o URLhaus em CSV rendeu 17.089 atributos com atribuição financeira praticamente nula,
enquanto um único evento ThreatFox em formato MISP traz família em tag para cada indicador.

| Feed | Provedor | O que traz |
|:-----------------|:-----------------------|:--------------------------------------------------------------------|
| CIRCL OSINT Feed | CIRCL (Luxemburgo) | Eventos MISP com marcação TLP por evento |
| botvrij.eu | botvrij.eu | Feed OSINT em formato MISP |
| URLhaus | abuse.ch | URLs de distribuição de malware |
| ThreatFox | abuse.ch | IoCs com família de malware atribuída |
| Feodo Tracker | abuse.ch | C2 de trojans bancários (Emotet, Dridex, TrickBot, QakBot) |
| MalwareBazaar | abuse.ch | Amostras indexadas por família, inclusive *bankers* |
| PrecisionSec | PrecisionSec | C2 e domínios pré-classificados por família |
| Rösti | bin.re | Repackaging de OSINT em formato MISP |
| Rectifyq | Rectifyq | Inteligência MISP curada e enriquecida |
| Infoblox | Infoblox | Inteligência de infraestrutura de ameaça (DNS) |
| NOCACTI | NOCACTI | Feeds de intrusão e infraestrutura de adversário |

Os provedores acima somam **18 feeds** habilitados (Rectifyq, NOCACTI, URLhaus e ThreatFox têm mais de
um). Desde 24/09/2026 a lista exata em vigor não depende deste texto: a ingestão lê `/feeds/index` do
MISP a cada ciclo e publica os feeds e o tamanho do acervo no `threat-live.json`, de onde a aba
*Fontes & Método* os exibe.

**Fim do acesso anônimo ao abuse.ch (21/10/2026).** O abuse.ch passou a exigir chave em seus exports, e as
URLs antigas respondem HTTP 410. O ThreatFox direto migrou para a API com chave em dezembro de 2026; os
feeds ThreatFox, URLhaus e MalwareBazaar dentro do MISP continuam habilitados, mas **sem trazer dado novo**
desde então. O Feodo Tracker segue aberto.

**Retenção dos feeds-arquivo (24/09/2026).** URLhaus, MalwareBazaar e ThreatFox em formato MISP publicam
um evento por dia desde 2021, e o MISP baixa o manifesto inteiro: o acervo foi de ~190 mil a
**26,8 milhões de atributos (21 GB)** e encheu o disco do servidor, parando a publicação do painel de
10/09 a 24/09/2026. Hoje eventos do abuse.ch com mais de **30 dias** são removidos diariamente
(`dashboard/ingest/misp-retencao.sh`) e entram na lista de bloqueio do MISP para não voltarem no fetch
seguinte. O painel lê só a janela de 14 dias, então nada do que ele usa é afetado.

O que conta como indicador "do setor financeiro" está definido em
[`dashboard/ingest/taxonomia-financeira.json`](../dashboard/ingest/taxonomia-financeira.json), com
justificativa registrada família a família — hoje **32 famílias**, das quais **13 têm alvo
brasileiro declarado** (o Remcos passou a global em 11/12/2026). As três últimas entraram em 17/08/2026: Bizarro, ChaveCloak e VENON, esta
um trojan bancário escrito em Rust que mira 33 bancos brasileiros.

**Consulta sem filtro de data (corrigido em 24/09/2026).** A consulta `restSearch` da ingestão não
levava corte de data: trazia as 40 mil linhas mais antigas do acervo e o filtro local descartava todas,
de modo que o MISP contribuía com **zero** indicador para a janela ao vivo sem nenhum erro visível. O
corte passou para a própria consulta (`from` = data do evento), e os indicadores repetidos entre MISP e
ThreatFox direto passaram a contar uma vez só. Recorte financeiro de 14 dias: 199 → 1.145 indicadores.

### 4.3 — Por que existe um recorte por país (episódio de 17/08/2026)

Até 17/08/2026 a extorsão era consultada apenas pelo recorte **setorial**, que é global. Nesse
recorte o Brasil praticamente não existe: **15 vítimas financeiras brasileiras em todo o arquivo
desde 2017, uma nos últimos 90 dias**. Quem abria o painel aqui concluía, com razão, que os ataques
recentes não estavam sendo capturados.

Não faltava dado nem fonte paga — faltava a consulta. Pelo endpoint de **país**, a mesma fonte
aberta e gratuita tem **530 organizações brasileiras**, **68 nos últimos 90 dias** e **7 na última
semana**. A aba *Brasil* mostra **todos os setores de propósito**: fornecedor de tecnologia,
escritório e operador logístico parados por ransomware chegam ao setor financeiro por terceiro, e
são justamente eles que dominam a lista brasileira (serviços profissionais e tecnologia).

O episódio é, ele próprio, um argumento a favor da tese do capítulo 00: a lacuna não era de
orçamento de inteligência, era de recorte.

### 4.4 — Fontes avaliadas e recusadas, com o motivo

| Fonte | Motivo da recusa | Verificado em |
|:-------------------------------------------------|:-------------------------------------------------------------------------------------------------------|:--------------|
| URLhaus como fonte de recorte brasileiro | 8 URLs `.br` em 17.043 — cobertura brasileira residual. Segue em uso como fonte genérica de infraestrutura, não como evidência sobre o Brasil | 17/08/2026 |
| OpenPhish | HTTP 429 no acesso aberto — limite de requisição impede coleta confiável | 17/08/2026 |
| PhishStats | HTTP 404 — endpoint público indisponível | 17/08/2026 |
| Shadowserver (dashboard por país) | Bom candidato para o recorte Brasil, mas exige chave de acesso | 17/08/2026 |
| Feed MISP do Banco do Brasil (`cti.bb.com.br`) | Único feed financeiro do catálogo padrão do MISP e o mais relevante para o Brasil; segue fora do ar. Reavaliado a cada rodada | 12 e 17/08/2026 |
| MISP do CERT.br, FS-ISAC e CIRCL Financial | Comunidades fechadas — o CERT.br exige ser CSIRT listado ou integrar grupo de confiança setorial. **Não existe plataforma MISP aberta específica do setor financeiro**; é esta a lacuna que cobriria a ameaça bancária brasileira | 12/08/2026 |
| DigitalSide | Manifesto do feed não responde — fora do ar | 12/08/2026 |
| PhishTank, AlienVault OTX, Proofpoint ET, Spamhaus | Exigem credencial ou restringem redistribuição; a licença não é explícita o bastante para uma página pública | 12/08/2026 |

### 4.5 — Governança de publicação

1. Só `tlp:white` e `tlp:clear` chegam à página pública. Marcação mais restritiva é descartada na
   ingestão, antes de existir no arquivo publicado — o feed CIRCL OSINT, por exemplo, traz um evento
   `tlp:amber` no meio de mais de 1.700 publicáveis.
2. Indicadores saem em **defang** (`hxxp://`, `dominio[.]com`): são citados como evidência, não
   distribuídos para bloqueio.
3. **Nenhum link para site de vazamento** é publicado, nem o texto escrito pelo grupo criminoso —
   publicar rota para um *leak site* é distribuir a extorsão, não noticiá-la.
4. A vítima de extorsão **é nomeada**, como fazem os rastreadores públicos, e **sempre rotulada como
   reivindicação não verificada**: grupos inflam listas e reciclam vítimas antigas. A política é a
   mesma para organizações brasileiras e estrangeiras.
5. Se uma fonte cai, o ciclo segue com as demais e a aba **nomeia quem falhou**. Se nenhuma responde,
   o arquivo anterior é preservado, em vez de ser sobrescrito por uma página vazia que pareceria
   "nenhuma ameaça".

### 4.6 — Quatro cuidados que sustentam esses números

1. **A série temporal não usa a data da fonte.** Feeds abertos publicam dumps rolantes de adições
   recentes: centenas de itens com data de hoje e poucas dezenas de duas semanas atrás — porque os
   antigos saem da janela, não porque houve menos ameaça. Um gráfico sobre esse dado sobe sozinho em
   qualquer cenário. A série vem da observação própria acumulada, e só aparece com 7 ou mais dias de
   coleta.
2. **"Recente" no MISP não é recente.** O filtro por data olha o carimbo do atributo, que num feed
   recém-sincronizado é a hora da importação. A primeira consulta trouxe 2.594 atributos de
   relatórios de 2015 e 2016 como se fossem novos. A recência passou a sair da data do evento.
3. **Janela recente e acervo são coisas diferentes.** Feed MISP aberto é majoritariamente arquivo,
   não fluxo: habilitar dez feeds novos levou o acervo de 486 para mais de 600 eventos, e a janela de
   14 dias continuou com três, porque os eventos chegam com a data do fato original. Os dois números
   aparecem separados e rotulados, em vez de a janela ser esticada para simular recência.
4. **Um limite de API que não se anuncia como erro.** A API de extorsão aceita 1 requisição por
   minuto e devolve o estouro com **HTTP 200** e uma mensagem de limite no corpo — só o corpo
   denuncia. Como o ciclo consulta dois recortes (setor e país), há uma pausa deliberada entre eles e
   uma checagem explícita desse corpo; sem ela, o limite viraria "0 vítimas" sem nenhum erro na tela.

### Onde este catálogo aparece

O mesmo conteúdo é publicado na aba **Fontes & Método** do painel, alimentado por
[`dashboard/src/data/dashboard.json`](../dashboard/src/data/dashboard.json) (chave `fontes`), e o
funcionamento da coleta está documentado em
[`dashboard/ingest/README.md`](../dashboard/ingest/README.md), com o desenho completo em
[`docs/superpowers/specs/2026-08-12-camada-operacional-threat-intel-design.md`](../docs/superpowers/specs/2026-08-12-camada-operacional-threat-intel-design.md).

---

## Fontes

Esta parte introdutória não introduz números-chave próprios — todas as citações numéricas
associadas às organizações e relatórios acima estão detalhadas na Parte 1 (bibliografia
consolidada) e, em maior detalhe ainda, no [`dossie-pesquisa.md`](dossie-pesquisa.md), que
documenta a apuração completa com duas fontes por número e o registro de toda divergência
encontrada durante a pesquisa.
