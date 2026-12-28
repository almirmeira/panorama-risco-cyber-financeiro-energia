# 05 — Atores e TTPs

![PT-BR](https://img.shields.io/badge/PT--BR-58a6ff?style=flat-square) ![Financeiro](https://img.shields.io/badge/Financeiro-58a6ff?style=flat-square) ![Energia](https://img.shields.io/badge/Energia-e3b341?style=flat-square) ![Global → Brasil](https://img.shields.io/badge/Global%20%E2%86%92%20Brasil-a371f7?style=flat-square) ![2025–2026](https://img.shields.io/badge/2025%E2%80%932026-8b949e?style=flat-square) ![Fontes ≥2 por número](https://img.shields.io/badge/Fontes%20%E2%89%A52%20por%20n%C3%BAmero-3fb950?style=flat-square) ![MITRE ATT&CK](https://img.shields.io/badge/MITRE%20ATT%26CK-58a6ff?style=flat-square) ![ATT&CK for ICS](https://img.shields.io/badge/ATT%26CK%20for%20ICS-58a6ff?style=flat-square) ![RaaS](https://img.shields.io/badge/RaaS-f85149?style=flat-square) ![APT](https://img.shields.io/badge/APT-f85149?style=flat-square)

> **Resumo Executivo**
> - A indústria de inteligência de ameaças organiza atores em cinco categorias amplas e não
>   excludentes — estado-nação/APT, *ransomware*/RaaS, hacktivismo, insider e *Initial Access
>   Broker* (IAB) —, e a CrowdStrike, só ela, já rastreia mais de **290 atores de ameaça** nomeados
>   globalmente, distribuídos entre elas — alta frente aos "180+" de sua página de referência
>   consultada em 2026-07-21, hoje defasada [1][2][37][38].
> - Dois frameworks do MITRE sustentam este capítulo: o **ATT&CK Enterprise**, atualizado para a
>   versão **v20** em 13 de outubro de 2026 (ante v19.1), cobre TI corporativa e passou a catalogar
>   **5 técnicas focadas em abuso de IA** — *prompt injection* direta e indireta, exfiltração via
>   agentes de IA corporativos, envenenamento de resultados de IA e desativação de defesas autônomas
>   — entre 9 adições totais; o **ATT&CK for ICS** acrescenta 12 táticas e 107 técnicas específicas
>   de ambiente industrial — duas delas sem equivalente em TI [3][4][5][6][39][40].
> - O ecossistema *Ransomware-as-a-Service* (RaaS) terceiriza papéis entre grupos distintos, e
>   2024–2025 confirmou um padrão recorrente: a queda ou a traição de um operador dominante — LockBit
>   por ação policial (*Operation Cronos*), ALPHV/BlackCat por *exit scam*, RansomHub por disputa
>   interna — não encerra o ecossistema, apenas realoca afiliados para o concorrente seguinte
>   (Qilin, que dobrou de volume) [7][8][9][10][11][12].
> - IABs são o elo que conecta o acesso inicial comprometido ao ataque final de um afiliado RaaS: o
>   volume de anúncios de acesso à venda mais que dobrou entre 2023 e 2025, com mediana de USD 500
>   por acesso e deslocamento parcial para empresas de menor porte [13][14].
> - **Número-chave:** o MITRE ATT&CK for ICS mapeia **107 técnicas em 12 táticas**, duas delas
>   exclusivas do domínio industrial — *Impair Process Control* (13 técnicas, a maior concentração
>   da matriz) e *Inhibit Response Function* — sem equivalente direto no ATT&CK Enterprise, porque
>   refletem o objetivo físico do atacante contra energia: manipular o processo controlado e
>   impedir que sistemas de proteção reajam a uma condição anômala [5][6].

## Por que este capítulo existe

Os capítulos 02 (Setor Financeiro) e 03 (Setor Energia) já registraram, cada um em seu recorte,
grupos e casos específicos — Qilin e o roubo de ativos digitais ligado à Coreia do Norte no
financeiro; Sandworm, Volt Typhoon e o ecossistema de malware ICS na energia. Este capítulo
consolida a camada técnica comum a ambos: a taxonomia de atores que a indústria usa para
classificá-los, os dois frameworks MITRE que descrevem *como* eles atacam (táticas, técnicas e
procedimentos — TTPs) e o funcionamento interno do ecossistema *Ransomware-as-a-Service* (RaaS), a
cadeia de suprimentos criminosa que hoje sustenta a maior parte do impacto financeiro documentado
nos dois setores. Como já estabelecido nas seções Financeiro e Energia deste dossiê, atribuição de
um ataque a um grupo específico é sempre uma avaliação de terceiros (fornecedor de inteligência,
governo) — nunca um fato objetivo único —, e este capítulo mantém o mesmo padrão: cada atribuição é
creditada explicitamente a quem a fez.

## Taxonomia de Atores de Ameaça

A CrowdStrike rastreia mais de **290 atores de ameaça** nomeados globalmente — o *CrowdStrike 2026
Global Threat Report* (fevereiro de 2026) já citava "mais de 280" (24 novos grupos identificados só
em 2025); o *CrowdStrike 2026 Threat Hunting Report* (agosto de 2026) elevou a contagem para "mais de
290". O número de ~180, usado até a revisão anterior deste capítulo, vinha da página de referência
"Adversary Profiling" da própria CrowdStrike e está **superado**: a contagem evolui continuamente
conforme novos grupos são identificados, e os relatórios anuais/semestrais mais recentes da empresa
já não a usam [1][2][37][38]. Os atores são distribuídos entre categorias não excludentes, usando
convenção de nomenclatura própria (animal nacional para estado-nação — "BEAR" para Rússia, "PANDA"
para China —; "SPIDER"/"LYNX" para cibercrime financeiro; "JACKAL" para hacktivismo). As cinco
categorias relevantes a este dossiê:

- **Estado-nação / APT** — motivação de espionagem, sabotagem ou pré-posicionamento estratégico,
  raramente lucro imediato. Exemplos: **Sandworm/APT44** — atribuído pelo governo dos EUA à unidade
  militar russa GRU 74455, ativo desde ~2009, autor do *NotPetya* (2017) e indiciado formalmente
  pelo Departamento de Justiça dos EUA (out/2020) pelos ataques às distribuidoras de energia
  ucranianas de 2015 e 2016 [15][16] — e **Volt Typhoon/VOLTZITE** — ator estatal chinês que, segundo
  advisório conjunto de CISA/NSA/FBI (fev/2024), se pré-posiciona silenciosamente em redes de TI de
  infraestrutura crítica dos EUA usando técnicas *living-off-the-land*; um caso documentado mostra
  ~300 dias de permanência em uma concessionária elétrica de Massachusetts antes da detecção pelo
  FBI [17][18]. Peso setorial: dominante nos incidentes mais graves de **energia**; no financeiro, o
  padrão estatal mais grave é o roubo de ativos digitais por clusters ligados à Coreia do Norte
  (DPRK-nexus), já detalhado no capítulo 02.
- ***Ransomware*/RaaS** — motivação financeira direta, operando como cadeia de suprimentos
  criminosa terceirizada entre grupos distintos (ver ecossistema RaaS, seção seguinte). Exemplos:
  LockBit, ALPHV/BlackCat e RansomHub/Qilin (detalhados abaixo). No recorte financeiro, o CrowdStrike
  2026 Financial Services Threat Landscape Report e o Black Kite 2026 State of Financial Services
  Report — já registrados no capítulo 02 — atribuem a **Qilin** 59 vítimas no setor em 2025 (caso
  GJTec/Coreia do Sul) e a **Akira** ~USD 244,17 milhões em proventos até final de setembro de 2025
  (cross-setorial) [19][20]. Um exemplo histórico de ator que migrou de fraude com cartão de
  pagamento para *ransomware*/RaaS é o **FIN7** (também rastreado como Carbon Spider, Sangria
  Tempest), ativo desde 2013 [21][22]. Peso setorial: dominante no **financeiro**; crescente também
  em energia (Dragos já registrou 119 grupos de *ransomware* mirando organizações industriais em
  2025, ver capítulo 03).
- **Hacktivismo** — motivação política/ideológica, historicamente DDoS e desfiguração de sites
  (*defacement*), mas em 2025 expandiu-se também para sistemas de controle industrial e vazamentos
  de dados. Os setores mais visados no 1º trimestre de 2025 foram governo/aplicação da lei,
  **serviços bancários e financeiros**, telecomunicações e **energia/utilities**; o volume de DDoS
  cresceu 80% ano a ano no 4º trimestre de 2025 e 168% no 1º trimestre de 2026, com uma onda
  retaliatória pós-conflito Irã–EUA–Israel (fevereiro/março de 2026) somando mais de 150 ataques
  DDoS contra 100+ organizações em 16 países em menos de 72 horas — os grupos **Keymous+** e
  **DieNet** responderam por cerca de 70% dessa atividade concentrada [23][24]. Como dado
  complementar (não atribuído especificamente a hacktivismo), a Cloudflare mitigou **18,2 milhões de
  ataques DDoS de camada de rede** no 3º trimestre de 2026 — alta de **208%** ano a ano —, confirmando
  a trajetória geral de crescimento sem isolar o componente hacktivista [47][48]. Peso setorial:
  atinge **ambos** os setores de forma comparável.
- **Insider** — colaborador ou ex-colaborador com acesso legítimo abusado, por negligência ou
  má-fé. Segundo o Ponemon Institute/DTEX, o número de incidentes estudados cresceu de 3.269 (2018)
  para 7.868 (2025); a causa raiz é 53% negligência, 27% má-fé e 20% roubo de credenciais [25][26].
  A edição **2026** do mesmo estudo elevou o custo médio anual global para **USD 19,5 milhões** (ante
  USD 17,4 milhões em 2025) e passou a detalhar o custo por evento: incidente malicioso custa em
  média USD 715.366, negligente USD 676.517 e roubo de credenciais USD 779.707 (o mais caro); conter
  em menos de 30 dias custa em média USD 14,2 milhões, contra USD 21,9 milhões acima de 90 dias;
  programas formais de gestão de risco de insider economizam USD 8,2 milhões/ano [33][34]. No setor
  financeiro especificamente, uma edição anterior do mesmo estudo (2023) já registrava custo médio de
  incidente de USD 20,68 milhões — acima da média global — e uma cobertura complementar atribui a
  insiders 44% das violações do setor [25][26]. Peso setorial: mais documentado no **financeiro**;
  não foi localizado, no escopo desta pesquisa, um detalhamento numérico equivalente e atualizado
  para energia.
- **Initial Access Broker (IAB)** — especialista que compromete redes corporativas e revende esse
  acesso a afiliados de RaaS, sem executar o ataque final. Preço mediano em torno de **USD 500**,
  podendo chegar à casa dos milhares de dólares conforme setor/porte do alvo; o volume de anúncios
  mais que dobrou entre 2023 e 2025, com 60,5% dos anúncios de 2024–2025 mirando empresas na faixa
  de USD 5–50 milhões de receita [13][14]. Peso setorial: **enabler** transversal — alimenta
  afiliados de RaaS que miram tanto financeiro quanto energia (ver ecossistema RaaS abaixo).

**No Brasil**, o padrão observado nos incidentes já registrados nos capítulos 02 e 03 é coerente com
esta taxonomia: o ataque à C&M Software (julho de 2025, cap. 02) e o incidente Petrobras/Everest
(novembro de 2025, cap. 03) ilustram o mesmo vetor — comprometimento de um fornecedor único como
ponto de entrada —, típico de um afiliado de RaaS operando com acesso obtido de um IAB, ainda que
nenhuma das duas fontes consultadas nesta pesquisa atribua explicitamente esses dois casos
brasileiros a um IAB nomeado.

### Convergência de nomenclatura entre fornecedores

Um problema estrutural conhecido do mercado de inteligência de ameaças é que cada fornecedor nomeia
o mesmo ator de forma diferente — por exemplo, o grupo que a Microsoft rastreia como **Midnight
Blizzard** corresponde a APT29/Cozy Bear/The Dukes em outras taxonomias, e **Volt Typhoon**
(Microsoft) corresponde a VANGUARD PANDA (CrowdStrike) e VOLTZITE (Dragos, com foco em OT) — o
mesmo ator citado acima. Em 2 de junho de 2025, Microsoft e CrowdStrike anunciaram uma colaboração
estratégica para alinhar suas taxonomias, com participação adicional da Mandiant (Google) e da Unit
42 (Palo Alto Networks), publicando um mapeamento conjunto que já deconflitou mais de **80
adversários** entre os diferentes sistemas de nomenclatura [27][28]. Este dossiê, sempre que cita
nomes de grupo distintos para atividade sobreposta, credita a atribuição à fonte específica que a
fez, em vez de tratar qualquer nome como identificador único e estável entre fornecedores.

## MITRE ATT&CK (Enterprise) e MITRE ATT&CK for ICS

A versão vigente do **MITRE ATT&CK Enterprise** é a **v20**, lançada em **13 de outubro de 2026**
(ante a v19.1 de 28 de abril de 2026, vigente na pesquisa original de 2026-07-21). O domínio
Enterprise organiza-se em **15 táticas**: Reconnaissance (TA0043), Resource Development (TA0042),
Initial Access (TA0001), Execution (TA0002), Persistence (TA0003), Privilege Escalation (TA0004),
Stealth (TA0005) e Defense Impairment (TA0112) — divisão da antiga tática única "Defense Evasion",
introduzida a partir da v19 —, Credential Access (TA0006), Discovery (TA0007), Lateral Movement
(TA0008), Collection (TA0009), Command and Control (TA0011), Exfiltration (TA0010) e Impact (TA0040).
A v20 acrescenta **9 técnicas/subtécnicas novas** ao Enterprise, **5 delas focadas em abuso de IA**:
*Direct Prompt Injection* (**T1699** — instruções maliciosas submetidas diretamente a um agente/LLM)
e *Indirect Prompt Injection* (**T1698** — instruções maliciosas embutidas em conteúdo externo
processado pelo modelo), ambas sob Initial Access; **T1700 — AI-Enabled Exfiltration** (manipulação
de agentes de IA corporativos para vazar dados); uma subtécnica de envenenamento de resultados de IA
("Stage Capabilities: AI Result Poisoning"); e uma subtécnica de desativação de defesas autônomas
operadas por IA ("Disable or Modify Tools: Impair Autonomous Defenses"). As 4 adições restantes
cobrem evasão de CAPTCHA e **T1697** (roubo de senhas específicas de aplicativo, vetor de contorno de
MFA). No domínio ICS, a v20 passou a catalogar a campanha **C0066 — "2026 U.S. Water Utilities
Attacks"**: mais de 30 concessionárias de água/esgoto de Minnesota (EUA) tiveram CLPs Rockwell
Automation/Allen-Bradley MicroLogix expostos à internet comprometidos a partir de 27 de julho de 2026,
sem atribuição formal confirmada (suspeita não comprovada de ator ligado ao Irã) — um incidente do
setor de **água**, não de energia elétrica, mas que ilustra o mesmo padrão de CLP exposto à internet
já discutido no capítulo 03 para o setor elétrico. A v19 também havia introduzido sub-técnicas para o
domínio ICS e nova cobertura de técnicas de IA e engenharia social [3][4][39][40].

O **MITRE ATT&CK for ICS** é um framework irmão, dedicado a ambientes de tecnologia operacional
(OT) e sistemas de controle industrial. Organiza-se em **12 táticas** — Initial Access, Execution,
Persistence, Privilege Escalation, Evasion, Discovery, Lateral Movement, Collection, Command and
Control, **Inhibit Response Function**, **Impair Process Control** e Impact — reunindo **107
técnicas** no total, das quais 13 concentradas apenas em "Impair Process Control", a maior
concentração entre as 12 táticas. As duas táticas em destaque (Inhibit Response Function e Impair
Process Control) são exclusivas do domínio ICS e refletem objetivos físicos do atacante — impedir
que sistemas de proteção reajam a uma condição anômala, e manipular diretamente o processo
controlado —, sem equivalente direto no domínio Enterprise. Campanhas nomeadas e mapeadas pelo MITRE
incluem explicitamente os ataques à rede elétrica ucraniana de 2015, 2016 e 2022 (BlackEnergy,
Industroyer/CrashOverride, Industroyer2 — já detalhados no capítulo 03) [5][6].

Para o recorte financeiro/energia deste dossiê, as táticas mais citadas em relatórios setoriais
(Verizon DBIR, Mandiant M-Trends, CrowdStrike, já registrados no capítulo 01) mapeiam
predominantemente para Initial Access (exploração de vulnerabilidades e credenciais roubadas),
Credential Access (*infostealers*) e Impact (extorsão/*ransomware*) [3][4]. A tabela a seguir
posiciona as táticas mais relevantes de cada framework junto ao setor em que pesam mais:

| Tática (código)                                 | Domínio ATT&CK    | Setor mais relevante  | Por que importa                                                                                          |
|:--------------------------------------------------|:--------------------|:------------------------|:-------------------------------------------------------------------------------------------------------------|
| Initial Access (TA0001)                            | Enterprise           | Financeiro               | *Phishing* e exploração de vulnerabilidades expostas em aplicações corporativas são o vetor dominante de fraude e extorsão |
| Credential Access (TA0006)                         | Enterprise           | Financeiro               | Roubo de credenciais/*infostealers* alimenta fraude bancária e comprometimento de conta                       |
| Command and Control (TA0011)                       | Enterprise           | Financeiro e Energia     | Infraestrutura de C2 sustenta tanto extorsão RaaS quanto pré-posicionamento estatal (Volt Typhoon)            |
| Impact (TA0040)                                     | Enterprise           | Financeiro e Energia     | Extorsão por *ransomware* (LockBit, ALPHV, RansomHub/Qilin); em energia, pode escalar para disrupção de serviço |
| Initial Access (ICS)                                | ATT&CK for ICS       | Energia                  | Acesso remoto de terceiros e engenharia social contra operadores — porta de entrada usual TI→OT              |
| Lateral Movement (ICS)                              | ATT&CK for ICS       | Energia                  | Pivô TI→OT através da DMZ industrial (Nível 3,5 do Modelo Purdue, já detalhado no capítulo 03)                |
| **Inhibit Response Function** (exclusiva ICS)       | ATT&CK for ICS       | Energia                  | Bloqueia a reação de sistemas de proteção a uma condição anômala — tática usada em Industroyer/Industroyer2   |
| **Impair Process Control** (exclusiva ICS)          | ATT&CK for ICS       | Energia                  | Manipulação direta do processo físico controlado — tática com mais técnicas na matriz ICS (13)                |
| Impact (ICS)                                        | ATT&CK for ICS       | Energia                  | Interrupção física do serviço — apagão, dano a equipamento, em casos extremos risco à vida                    |

O diagrama abaixo alinha as fases de uma intrusão típica (modelo de *kill chain*) às táticas dos dois
frameworks, diferenciando a trilha de TI corporativa (comum a ambos os setores) da extensão
exclusiva de energia/OT, que só se manifesta quando o atacante consegue avançar do comprometimento
de TI para o controle direto do processo físico.

![Fases de uma intrusão alinhadas ao MITRE ATT&CK, com a extensão ATT&CK for ICS exclusiva de energia/OT](../assets/diagramas/05-kill-chain-attack.svg)

## Ecossistema *Ransomware-as-a-Service* (RaaS)

O ecossistema RaaS se organiza em papéis especializados e frequentemente terceirizados entre grupos
distintos: (1) **operador/desenvolvedor** — mantém o *software* de criptografia, a infraestrutura de
pagamento, as ferramentas de negociação e o site de vazamento de dados voltado às vítimas, além de
recrutar afiliados; (2) **afiliado** — seleciona os alvos, obtém o acesso inicial (ou o compra de um
IAB) e realiza a implantação do *ransomware* e a extorsão, retendo uma parcela do resgate — o
percentual exato de repasse ao operador varia por grupo e não é padronizado publicamente; (3)
**Initial Access Broker (IAB)** — compromete redes corporativas e revende esse acesso a afiliados,
tipicamente por **USD 500 a USD 5.000 por acesso**; (4) **negociador** — função dedicada (por vezes
uma "central de atendimento" terceirizada) focada em maximizar o valor do pagamento nas negociações
com a vítima, preservando a integridade das transações em criptomoeda. Serviços de suporte adicionais
incluem hospedagem à prova de balas (*bulletproof hosting*) e lavagem de criptoativos. O cenário de
RaaS em 2025–2026 segue mais fragmentado do que nunca: no **3º trimestre de 2026**, três rastreadores
independentes confirmam uma faixa de **111 a 116 grupos ativos** — GuidePoint Security (relatório GRIT)
contou **112 grupos**, responsáveis por **2.760 vítimas reivindicadas** em 29 setores e 115 países (alta
de 23% sobre o trimestre anterior e de 75% ano a ano); a Halcyon contou **111 grupos**; e a BlackFog,
**116**. A faixa confirmada substitui, com dados do trimestre mais recente, a estimativa anterior de
"124 grupos" (fonte única, ordem de grandeza não verificada por segunda fonte primária, vigente até
2026-07-21) — não é indício de queda real no número de grupos, mas a primeira contagem com confirmação
plena por mais de duas fontes independentes neste dossiê [29][30][41][42][43].

O diagrama abaixo ilustra o fluxo de valor completo do ecossistema — do broker de acesso inicial até
a divisão de lucros após o pagamento do resgate:

![Fluxo do ecossistema Ransomware-as-a-Service, dos papéis especializados à divisão de lucros](../assets/diagramas/05-ecossistema-ransomware.svg)

### Grupos-marco de 2025: o padrão "queda de um operador → migração de afiliados"

Quatro episódios de 2024–2025 ilustram, com nomes e datas, como o ecossistema se reorganiza sempre
que um operador dominante cai, é traído por afiliados ou muda de modelo de extorsão — sem que a
atividade agregada pare:

| Grupo             | Evento-marco (2024–2025)                                                                   | Resultado                                                                                                                     | Fonte     |
|:--------------------|:-----------------------------------------------------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------|:-------------|
| LockBit             | *Operation Cronos* — ação policial coordenada por NCA (Reino Unido) e mais de dez países (19/fev/2024) | 34 servidores apreendidos, 14.000 contas encerradas, 200 contas de criptomoeda congeladas; administrador "LockBitSupp" identificado como Dmitry Khoroshev (foragido, recompensa de USD 10 milhões); vazamento adicional em mai/2025 desfigurou os painéis remanescentes | NCA / Trend Micro [7][8] |
| ALPHV/BlackCat      | *Exit scam* (mar/2024) após resgate de USD 22 milhões pago pela Change Healthcare/Optum        | Encerramento fraudulento das contas de afiliados sem repasse da parcela devida; Mandiant confirma o RaaS extinto em mai/2025; o mesmo operador já havia atuado como DarkSide (Colonial Pipeline, cap. 03) e BlackMatter | The Hacker News / TechTarget [9][10] |
| RansomHub → Qilin   | Infraestrutura do RansomHub sai do ar (31/mar–1º/abr/2025) em disputa interna com o grupo DragonForce | Afiliados migram majoritariamente para o Qilin, que salta de 36 para 75 vítimas/mês entre o 1º e o 3º trimestre de 2025; a liderança se sustenta ao longo de 2026 — 1.480 incidentes reivindicados entre set/2025 e ago/2026 (mais que o dobro do 2º colocado), 641 vítimas só no 1º semestre de 2026 e recorde mensal de 165 em agosto de 2026 | The Hacker News / Check Point Research [11][12]; atualização 2026: ZeroFox / Barracuda [35][36] |
| Cl0p                | Campanha de exploração em massa contra o Oracle E-Business Suite (jul–out/2025), sem implantar *ransomware* | CVE-2025-61882 (CVSS 9,8) explorada desde ago/2025; ~29 organizações nomeadas no site de vazamento (Logitech, The Washington Post, Cox Enterprises, entre outras); atribuída a FIN11 | Google Cloud/Mandiant / SecurityWeek [31][32] |

Este padrão — já observado no setor financeiro especificamente no caso do próprio Qilin (59 vítimas
no setor em 2025, caso GJTec/Coreia do Sul, cap. 02) — mostra que ações policiais e disputas internas
reduzem a marca de um grupo, mas raramente reduzem a capacidade agregada de extorsão do ecossistema:
o volume de afiliados e de acesso inicial disponível via IAB simplesmente se realoca para o operador
seguinte, e o caso Cl0p mostra que a extorsão por vazamento de dados — sem sequer cifrar arquivos —
já é um modelo de negócio autônomo dentro do mesmo ecossistema.

No **3º trimestre de 2026**, porém, a liderança isolada do Qilin deixou de ser consenso entre
rastreadores — primeira vez desde sua ascensão em 2025. O GuidePoint Security (relatório GRIT) registra
o grupo **"The Gentlemen"** à frente por margem mínima (**12,9%** das vítimas observadas contra **12,6%**
do Qilin, em um total de 2.760 vítimas reivindicadas por 112 grupos), mas dois outros rastreadores
independentes mostram o padrão oposto ou empatado no mesmo trimestre: a Comparitech registra o Qilin com
357 ataques contra 342 do "The Gentlemen", e a BlackFog registra os dois grupos empatados em 347 ataques
cada. Não há consenso entre fontes sobre qual grupo liderou isoladamente o trimestre — tratado aqui como
**liderança disputada**, não como substituição do Qilin, que seguiu consolidado como o grupo mais ativo
ao longo de set/2025–ago/2026 (tabela acima) [44][45][46].

## Fontes

[1] CrowdStrike. *Adversary Profiling | CrowdStrike Falcon® Threat Intelligence*.
https://www.crowdstrike.com/en-us/platform/threat-intelligence/adversary-profiling/ (ver também
https://www.crowdstrike.com/en-us/adversaries/)

[2] dexpose.io. *Threat Actors | Types, Motivations, TTPs & How to Track Them*.
https://www.dexpose.io/threat-actors/

[3] MITRE ATT&CK. *Version History*. https://attack.mitre.org/resources/versions/ e *Tactics —
Enterprise*. https://attack.mitre.org/tactics/enterprise/

[4] Industrial Cyber. *MITRE ATT&CK v19 brings structural overhaul, industrial visibility, detection
strategies as AI-driven attacks emerge*. 2026.
https://industrialcyber.co/industrial-cyber-attacks/mitre-attck-v19-brings-structural-overhaul-industrial-visibility-detection-strategies-as-ai-driven-attacks-emerge/

[5] MITRE ATT&CK. *Matrix — ICS*. https://attack.mitre.org/matrices/ics/ e *Techniques — ICS*.
https://attack.mitre.org/techniques/ics/

[6] Industrial Cyber. *MITRE Reveals OT/ICS Attack Tactics and Techniques*.
https://industrialcyber.co/reports/mitre-reveals-ot-ics-attack-tactics-and-techniques/

[7] National Crime Agency (Reino Unido). *The NCA announces the disruption of LockBit with Operation
Cronos*. Fevereiro de 2024. https://www.nationalcrimeagency.gov.uk/the-nca-announces-the-disruption-of-lockbit-with-operation-cronos

[8] Trend Micro. *Unveiling the Fallout: Operation Cronos' Impact on LockBit Following Landmark
Disruption*. https://www.trendmicro.com/en_us/research/24/d/operation-cronos-aftermath.html

[9] The Hacker News. *Exit Scam: BlackCat Ransomware Group Vanishes After $22 Million Payout*.
Março de 2024. https://thehackernews.com/2024/03/exit-scam-blackcat-ransomware-group.html

[10] TechTarget. *Alphv/BlackCat leak site goes down in possible exit scam*.
https://www.techtarget.com/searchsecurity/news/366572373/Alphv-BlackCat-leak-site-goes-down-in-possible-exit-scam

[11] The Hacker News. *RansomHub Went Dark April 1; Affiliates Fled to Qilin, DragonForce Claimed
Control*. Abril de 2025. https://thehackernews.com/2025/04/ransomhub-went-dark-april-1-affiliates.html

[12] Check Point Research. *The State of Ransomware – Q3 2025*.
https://research.checkpoint.com/2025/the-state-of-ransomware-q3-2025/

[13] Rapid7. *Initial Access Brokers have Shifted to High-Value Targets and Premium Pricing*.
https://www.rapid7.com/blog/post/tr-initial-access-broker-shift-high-value-targets-premium-pricing/

[14] Darknet.org.uk. *Initial Access Brokers (IAB) in 2025 — From Dark Web Listings to Supply Chain
Ransomware Events*. https://www.darknet.org.uk/2025/11/initial-access-brokers-iab-in-2025-from-dark-web-listings-to-supply-chain-ransomware-events/

[15] MITRE ATT&CK. *Sandworm Team, G0034*. https://attack.mitre.org/groups/G0034/

[16] Wikipedia. *Sandworm (hacker group)*. https://en.wikipedia.org/wiki/Sandworm_(hacker_group)

[17] CISA. *PRC State-Sponsored Actors Compromise and Maintain Persistent Access to U.S. Critical
Infrastructure (AA24-038A)*. Fevereiro de 2024. https://www.cisa.gov/news-events/cybersecurity-advisories/aa24-038a

[18] SecurityWeek. *China's Volt Typhoon Hackers Dwelled in US Electric Grid for 300 Days*. 2026.
https://www.securityweek.com/chinas-volt-typhoon-hackers-dwelled-in-us-electric-grid-for-300-days/

[19] CrowdStrike. *CrowdStrike 2026 Financial Services Threat Landscape Report*. 2026.
https://www.crowdstrike.com/en-us/press-releases/crowdstrike-2026-financial-services-threat-landscape-report/

[20] Black Kite. *2026 State of Financial Services Report*. 2026.
https://blackkite.com/reports/2026-financial-services-report

[21] MITRE ATT&CK. *FIN7, G0046*. https://attack.mitre.org/groups/G0046/

[22] Huntress. *FIN7 Cybercrime Group — Tactics, Tools, and Threat Insights*.
https://www.huntress.com/threat-library/threat-actors/fin7

[23] The Hacker News. *149 Hacktivist DDoS Attacks Hit 110 Organizations in 16 Countries After Middle
East Conflict*. Março de 2026. https://thehackernews.com/2026/03/149-hacktivist-ddos-attacks-hit-110.html

[24] StormWall. *DDoS Trends in Q1 2026: Industry Analysis*.
https://stormwall.network/resources/blog/ddos-attacks-in-q1-2026 (ver também Cyble. *Hacktivist
Attacks On Critical Infrastructure Surge In Q3 2025*. https://cyble.com/blog/hacktivist-attacks-critical-infrastructure-q3-2025/)

[25] Kiteworks. *Insider Threats Cost $2.7M: 2025 Ponemon Report Reveals 45% of Data Breaches Come
From Within*. 2025. https://www.kiteworks.com/cybersecurity-risk-management/hidden-enemy-within-decoding-the-2025-ponemon-institute-report-on-insider-threats/

[26] DeepStrike. *Insider Threat Statistics 2025: Key Data & Defense Strategies*.
https://deepstrike.io/blog/insider-threat-statistics-2025

[27] Microsoft Security Blog. *Announcing a new strategic collaboration to bring clarity to threat
actor naming*. Junho de 2025. https://www.microsoft.com/en-us/security/blog/2025/06/02/announcing-a-new-strategic-collaboration-to-bring-clarity-to-threat-actor-naming/

[28] The Hacker News. *Microsoft and CrowdStrike Launch Shared Threat Actor Glossary to Cut
Attribution Confusion*. 2025. https://thehackernews.com/2025/06/microsoft-and-crowdstrike-launch-shared.html

[29] Huntress. *Inside the RaaS Ecosystem: Operators, Affiliates & Attack Tradecraft*.
https://www.huntress.com/blog/raas-ecosystem-ransomware-tradecraft

[30] Bitdefender. *Understanding the Roles in the Ransomware-as-a-Service Ecosystem*.
https://www.bitdefender.com/en-us/blog/businessinsights/understanding-the-roles-in-the-ransomware-as-a-service-ecosystem-whos-targeting-your-data-security-gaps
(ver também, sobre o papel específico de IAB: ZeroFox. *The Role of Initial Access Brokers in
Ransomware Operations*. https://www.zerofox.com/intelligence/the-role-of-initial-access-brokers-in-ransomware-operations/)

[31] Google Cloud (Mandiant). *Oracle E-Business Suite Zero-Day Exploitation*. 2025.
https://cloud.google.com/blog/topics/threat-intelligence/oracle-ebusiness-suite-zero-day-exploitation

[32] SecurityWeek. *Nearly 30 Alleged Victims of Oracle EBS Hack Named on Cl0p Ransomware Site*. 2025.
https://www.securityweek.com/nearly-30-alleged-victims-of-oracle-ebs-hack-named-on-cl0p-ransomware-site/

[33] Ponemon Institute. *Lessons Learned from the 2026 Global Cost of Insider Risks*. 2026.
https://www.ponemon.org/news-updates/blog/security/lessons-learned-from-the-2026-global-cost-of-insider-risks.html
(relatório completo patrocinado pela DTEX: https://ponemon.dtex.ai/)

[34] Infosecurity Magazine. *Cost of Insider Incidents Surges 20% to Nearly $20m*. 2026.
https://www.infosecurity-magazine.com/news/cost-of-insider-incidents-surges/ (ver também Kiteworks.
*The Threat Is Already Inside: What the 2026 DTEX Insider Risk Report Says*.
https://www.kiteworks.com/cybersecurity-risk-management/dtex-2026-insider-threat-report-data-security-compliance-findings/)

[35] ZeroFox. *Flash Report: Qilin Claims Record Number of Monthly Attacks for 2026*. 2026.
https://www.zerofox.com/intelligence/flash-report-qilin-claims-record-number-of-monthly-attacks-for-2026/

[36] Barracuda Networks. *Qilin ransomware surges into 2026*. Janeiro de 2026.
https://blog.barracuda.com/2026/01/15/qilin-ransomware-surges-into-2026 (ver também Check Point
Research. *The State of Ransomware – Q1 2026*. https://research.checkpoint.com/2026/the-state-of-ransomware-q1-2026/)

[37] CrowdStrike / Business Wire. *2026 CrowdStrike Global Threat Report: AI Accelerates Adversaries
and Reshapes the Attack Surface*. Fevereiro de 2026.
https://www.businesswire.com/news/home/20260224017260/en/2026-crowdstrike-global-threat-report-ai-accelerates-adversaries-and-reshapes-the-attack-surface/

[38] CrowdStrike. *CrowdStrike 2026 Threat Hunting Report: AI is Now Embedded Across Modern Adversary
Operations*. Agosto de 2026. https://secure.businesswire.com/news/home/20260803155652/en/CrowdStrike-2026-Threat-Hunting-Report-AI-is-Now-Embedded-Across-Modern-Adversary-Operations
(cobertura independente convergente: SecurityMEA. *CrowdStrike Launches 2026 Threat Hunting Report*.
Agosto de 2026. https://securitymea.com/2026/08/04/crowdstrike-launches-2026-threat-hunting-report/)

[39] SecurityWeek. *MITRE ATT&CK v20 Catalogs AI Abuse, MFA Bypass, Water Utility Attacks*. 13 de
outubro de 2026. https://www.securityweek.com/mitre-attck-v20-catalogs-ai-abuse-mfa-bypass-water-utility-attacks/

[40] LetsDataScience. *MITRE ATT&CK v20 Adds AI-Focused Techniques for Prompt Injection and
Exfiltration*. Outubro de 2026. https://letsdatascience.com/news/mitre-adds-ai-attack-techniques-to-attck-35cf4042
(ver também GBHackers. *MITRE ATT&CK v20: New AI Techniques*. https://gbhackers.com/mitre-attack-v20-ai-techniques/
e, sobre a campanha C0066, a própria página do MITRE — criada em 08/10/2026, última modificação em
13/10/2026: https://attack.mitre.org/campaigns/C0066/)

[41] GuidePoint Security (GRIT). *GRIT Q3 2026 Ransomware and Cyber Threat Insights Report*. Outubro de
2026. https://www.guidepointsecurity.com/resources/grit-q3-2026-ransomware-cyber-threat-insights-report/
(síntese: https://www.guidepointsecurity.com/blog/ransomware-insights-q3-2026/)

[42] Halcyon, via LetsDataScience. *Halcyon Reports Ransomware Claims Up 39% in Q3, With AI Use Cited as
a Factor*. 2026. https://letsdatascience.com/news/halcyon-reports-ransomware-claims-up-39-in-q3-with-ai-use-ci-d76ce39a

[43] BlackFog, via Comparitech. *Ransomware Roundup: Q3 2026 — Stats on Attacks, Ransoms and Active
Gangs*. Novembro de 2026. https://www.comparitech.com/news/ransomware-roundup-q3-2026-stats-on-attacks-ransoms-and-active-gangs/

[44] Infosecurity Magazine. *The Gentlemen Overtakes Qilin as Most Prolific Ransomware Threat*. 2026.
https://www.infosecurity-magazine.com/news/the-gentlemen-most-prolific/

[45] Comparitech. *Ransomware Roundup: Q3 2026* (ver fonte [43] para o detalhamento completo).
https://www.comparitech.com/news/ransomware-roundup-q3-2026/

[46] GuidePoint Security. *GuidePoint Security Reports Record High Ransomware Activity as Victims Rise
75% Year-Over-Year*. Outubro de 2026. https://vmblog.com/news/guidepoint-security-reports-record-high-ransomware-activity-as-victims-rise-75-year-over-year/

[47] Cloudflare / Cloudforce One. *DDoS Threat Report 2026 Q3: More swarms, fewer giants*. Outubro de
2026. https://blog.cloudflare.com/ddos-threat-report-2026-q3/

[48] The Hacker News. *Cloudflare Reports 18.2 Million Network-Layer DDoS Attacks in Q3 2026, a 208%
Increase*. Outubro de 2026. https://thehackernews.com/2026/10/cloudflare-reports-182-million-network.html
(ver também CRN Asia. *DDoS attacks surge 208% as Indonesia ranks third globally*. 2026.
https://www.crnasia.com/news/2026/cybersecurity/ddos-attacks-surge-208-as-indonesia-ranks-third-globally)
