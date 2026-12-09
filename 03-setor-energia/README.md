# 03 — Setor Energia / OT

![PT-BR](https://img.shields.io/badge/PT--BR-58a6ff?style=flat-square) ![Financeiro](https://img.shields.io/badge/Financeiro-58a6ff?style=flat-square) ![Energia](https://img.shields.io/badge/Energia-e3b341?style=flat-square) ![Global → Brasil](https://img.shields.io/badge/Global%20%E2%86%92%20Brasil-a371f7?style=flat-square) ![2025–2026](https://img.shields.io/badge/2025%E2%80%932026-8b949e?style=flat-square) ![Fontes ≥2 por número](https://img.shields.io/badge/Fontes%20%E2%89%A52%20por%20n%C3%BAmero-3fb950?style=flat-square) ![OT/ICS](https://img.shields.io/badge/OT%2FICS-e3b341?style=flat-square) ![Purdue](https://img.shields.io/badge/Purdue-e3b341?style=flat-square) ![IEC 62443](https://img.shields.io/badge/IEC%2062443-58a6ff?style=flat-square) ![ANEEL](https://img.shields.io/badge/ANEEL-e3b341?style=flat-square) ![ONS](https://img.shields.io/badge/ONS-e3b341?style=flat-square)

> **Resumo Executivo**
> - *Ransomware* contra organizações industriais acelerou dois anos seguidos: +87% em 2024 (80 grupos
>   ativos) e +64% nos ataques em 2025 (grupos +49%, de 80 para 119; ~3.300 organizações impactadas) — e
>   seguiu subindo em 2026 (1.140 incidentes no 2º trimestre, +12% sobre o 1º; 1.266 no 3º, +11% sobre o 2º)
>   —, com manufatura respondendo por mais de dois terços das vítimas — mas a energia elétrica já é o 3º
>   setor mais atacado do mundo por volume de objetos maliciosos bloqueados em computadores ICS.
> - A Ucrânia sofreu os dois apagões mais documentados da história causados por ciberataque —
>   BlackEnergy (2015) e Industroyer/CrashOverride (2016) — e uma tentativa neutralizada em 2022
>   (Industroyer2), todos atribuídos ao grupo Sandworm por múltiplas fontes ocidentais (governo dos
>   EUA, ESET, Dragos).
> - Colonial Pipeline (2021) mostrou que um *ransomware* restrito a sistemas de TI corporativa pode
>   forçar o desligamento preventivo de um duto crítico — sem nunca comprometer diretamente o
>   controle industrial —, interrompendo cerca de 45% do combustível consumido na Costa Leste dos
>   EUA.
> - Atores estatais mudaram de tática: em vez de sabotagem imediata, Volt Typhoon/VOLTZITE
>   pré-posiciona-se silenciosamente em infraestrutura crítica dos EUA (caso documentado: ~300 dias de
>   permanência em uma concessionária elétrica de Massachusetts antes da detecção).
> - No Brasil, a ANEEL estabeleceu em 2021 o marco regulatório central de cibersegurança do setor
>   elétrico (RN nº 964/2021, ARCiber), e o ONS fixou os controles mínimos do ARCiber no Submódulo 5.13
>   (RO-CB.BR.01, vigente desde 9/7/2021), mas a primeira fiscalização concreta da ANEEL só ocorreu em 2025;
>   incidentes conhecidos (Eletrobras/Copel 2021, Petrobras/Everest 2025, Cemig 2026) mostram, até
>   aqui, segmentação bem-sucedida entre TI corporativa/atendimento comprometidos e OT crítico
>   preservado.
> - **Número-chave:** no 3º trimestre de 2026, **22,71%** dos computadores ICS do setor de energia
>   elétrica tiveram objetos maliciosos bloqueados (+2,04 pontos percentuais — a maior alta setorial do
>   trimestre; ante 22,8% no 1º semestre de 2025) [50][51][90][91].

## Contexto Global

Este capítulo aprofunda, para o setor de energia — em especial o segmento elétrico —, o macro-cenário
já estabelecido no capítulo 01 (Panorama Global). A leitura segue do executivo ao técnico: primeiro por
que tecnologia operacional (OT) e sistemas de controle industrial (ICS, na sigla em inglês) exigem um
modelo de risco distinto do de TI tradicional; depois o panorama de ameaças por relatório de referência
(Dragos, Kaspersky, Fortinet, Nozomi, CISA, IBM); em seguida os casos-marco que definiram a categoria de
ciberataque contra infraestrutura elétrica, sempre com a atribuição citada explicitamente à fonte que a
fez; os fundamentos técnicos (Modelo Purdue, IEC 62443); e, na segunda metade do capítulo, o recorte
brasileiro — regulação da ANEEL e do ONS, e incidentes conhecidos.

**Nota de precisão desta seção:** atribuição de grupos/APTs e detalhes técnicos de malware ICS são áreas
de alta imprecisão pública. Cada afirmação de atribuição neste capítulo é atribuída explicitamente a
quem a fez (Dragos, Mandiant, ESET, CISA etc.), e não tratada como fato objetivo estabelecido por esta
pesquisa.

| Indicador                                                          | Valor                                          | Fonte primária          |
|:------------------------------------------------------------------|:------------------------------------------------|:-----------------------------|
| *Ransomware* contra orgs. industriais (2023→2024)                   | +87% a/a; 80 grupos ativos (+60%)              | Dragos [1][2]                |
| *Ransomware* contra orgs. industriais (2024→2025)                   | Ataques +64% a/a; grupos +49% (80→119); ~3.300 orgs. impactadas | Dragos [3][4][73]            |
| *Ransomware* industrial (1º→3º tri. 2026)                           | 1.020 → 1.140 → 1.266 incidentes (+12%; +11%)  | Dragos [61][62][83][84]      |
| Incidentes com impacto físico confirmado (*cyber-physical*, global, cross-setorial) | 57 em 2025 (-25% vs. 76 em 2024); 23 foram *ransomware* (ante 45) | Waterfall Security/ICS STRIVE [85][86] |
| *Dwell time* de *ransomware* em ambientes OT                        | 42 dias (5 dias com visibilidade OT plena)     | Dragos [3][4]                |
| Computadores ICS atacados — energia elétrica (3º tri. 2026)        | 22,71% (+2,04 p.p.; antes 22,8% no 1º sem. 2025) | Kaspersky ICS CERT [50][51][90][91] |
| Computadores ICS atacados — global (3º tri. 2026)                   | 19,17% (leve alta; ante 19,15% no 2º tri.)     | Kaspersky ICS CERT [50][59][60][90][91] |
| Intrusões em OT (organizações pesquisadas, ed. 2026)                | 71% relataram de 1 a 9 intrusões (ante 47%); 24% com intrusão simultânea TI+OT (ante 60%) — ed. 2025: 50% com ≥ 1 incidente | Fortinet [63][64] (ed. 2025: [5][6]) |
| Técnica dominante em ambientes Energia/Utilities/Resíduos           | Manipulação de Dados (3x mais frequente)       | Nozomi Networks [7][8]       |
| Advisórios ICS publicados pela CISA (2025)                         | > 500 (508 segundo a Forescout; 506 no repositório CSAF da CISA) — antes: > 450 | Forescout; CISA [9][10]       |
| Incidentes com impacto em OT — custo médio (cross-setorial, ed. 2025) | USD 4,56 milhões (15% das organizações afetadas) | IBM [11][12]                |
| Custo médio de violação — setor de energia (qualquer violação)      | USD 5,2 milhões (5,24; ante USD 4,83 milhões em 2025) | IBM [46][47][65]             |

### Por que OT/ICS é diferente de TI

A diferença central entre tecnologia operacional (OT) e TI corporativa não é apenas técnica, é de
prioridade: em TI, a tríade clássica prioriza confidencialidade, depois integridade e disponibilidade;
em OT, a ordem se inverte — disponibilidade e segurança física (*safety*) vêm antes de confidencialidade,
porque uma interrupção ou manipulação do processo controlado (uma subestação, um duto, uma planta
petroquímica) pode causar apagão, dano a equipamento ou risco à vida, não apenas exposição de dados.
Três fatores agravam esse risco: (1) sistemas legados com ciclo de vida de décadas, frequentemente sem
suporte de segurança do fabricante e difíceis de corrigir sem interromper o processo produtivo; (2) a
convergência acelerada entre TI e OT — motivada por ganhos de eficiência via telemetria, manutenção
remota e integração com nuvem — que expõe redes historicamente isoladas (*air-gapped*) a vetores de
ataque antes só relevantes para TI; e (3) a natureza física do impacto, que transforma um incidente
cibernético em um evento potencialmente humano e não apenas financeiro ou reputacional. O restante desta
seção detalha como esses fatores se manifestam em números e em casos concretos.

### Ransomware industrial: aceleração em dois anos consecutivos

O relatório *2025 OT/ICS Cybersecurity Year in Review* da Dragos (8ª edição, dados de 2024) registrou
que ataques de *ransomware* contra organizações industriais cresceram **mais de 87%** em relação a 2023,
com o número de grupos de *ransomware* mirando esse universo subindo para **80** (alta de 60% frente aos
50 grupos de 2023); manufatura respondeu por mais de 50% das vítimas observadas, e em média **34
organizações industriais por semana** foram atacadas no 1º semestre de 2024 — número que mais que
dobrou no 2º semestre [1][2]. A 9ª edição do mesmo relatório (dados de 2025) mostrou que a tendência não
desacelerou: os ataques de *ransomware* cresceram **64%** ano a ano e o número de grupos mirando
setores industriais subiu **49%**, de 80 para **119**, impactando coletivamente cerca de **3.300 organizações**, e
manufatura passou a responder por mais de dois terços de todas as vítimas reportadas [3][4][73]. Um dado
operacionalmente relevante: o tempo médio de permanência (*dwell time*) de *ransomware* em ambientes OT
foi de **42 dias** em 2025, mas organizações com visibilidade OT abrangente conseguiram conter incidentes
em média em apenas **5 dias** — uma diferença de quase 8x que ilustra o valor concreto de instrumentação
e monitoramento OT dedicados [3][4]. Malware confirmado e *ransomware* corresponderam, cada um, a 23% dos
engajamentos de resposta a incidentes da Dragos ao longo de 2025 [3][4]. Em 2026 a curva seguiu subindo:
**1.020** incidentes de *ransomware* industrial no 1º trimestre e **1.140** no 2º (+12%). No 2º trimestre,
a Dragos não observou nenhum operador alcançando o Estágio 2 da ICS Cyber Kill Chain — a disrupção de
produção veio de TI, ERP e virtualização, sem acesso direto ao controle [61][62]. No 3º trimestre de 2026, a
alta continuou: **1.266** incidentes (+11% sobre o 2º trimestre), com os Estados Unidos novamente na
liderança (**473** incidentes, 37% do total) e a Alemanha em 2º lugar (**66**); entre os grupos, a **Qilin**
assumiu a liderança com 195 incidentes (ante 140 no 2º tri.), seguida por **The Gentlemen** com 167,
enquanto a Akira caiu para 52 (ante 129) — queda cuja causa a própria Dragos não soube explicar. Mais uma
vez, nenhum caso atingiu o Estágio 2 da ICS Cyber Kill Chain [83][84]. (O detalhamento por manufatura —
876 incidentes, 69% do total, segundo a Dragos — não foi confirmado por uma 2ª fonte independente nesta
pesquisa.)

### Vulnerabilidades, superfície de exposição e técnica dominante

A Kaspersky ICS CERT mediu, ao longo de 2025, entre **20,1% e 21,9%** de computadores ICS globais com
objetos maliciosos bloqueados por trimestre, e a série seguiu **em queda** até o 2º trimestre de 2026:
**19,7%** no 4º trimestre de 2025, **19,6%** no 1º trimestre de 2026 e **19,15%** no 2º trimestre de 2026
— o menor patamar desde 2022 —, revertendo para uma leve alta de **19,17%** no 3º trimestre de 2026
[50][51][52][59][60][90][91]. A dispersão regional é muito maior que a variação global: no 2º trimestre
de 2026 o indicador foi de **8,1%** no Norte da Europa a **27,9%** na África [59][60]. No recorte
específico do setor de **energia elétrica**, o 1º semestre de 2025 registrou **22,8%** — dado que
permaneceu como referência setorial mais recente por três trimestres consecutivos sem remedição, até o
relatório do 3º trimestre de 2026 trazer de volta o detalhamento setorial: **22,71%**, alta de **2,04
pontos percentuais** frente ao trimestre anterior e a **maior alta entre os setores monitorados** — a
porcentagem subiu em **6 dos 7 setores** analisados naquele trimestre; biometria seguiu como setor isolado
mais atacado, com **27,62%** (+1,19 p.p.) [50][51][90][91]. A internet permanece a principal fonte de
infecção — **7,88%** dos computadores ICS no 1º trimestre de 2026 (ante ~10% no 1T2025) —, seguida por
clientes de e-mail (**2,59%**) e mídia removível (**0,26%**, em queda contínua) [50]. Um sinal em direção
oposta à do indicador agregado: a porcentagem de computadores ICS visados especificamente por *ransomware*
**subiu em quase todas as regiões** entre o 1º e o 2º trimestre de 2026 — Austrália/Nova Zelândia (+67%),
Sudeste Asiático (+50%), América do Sul (+38%), África e Ásia Central (+31% cada) e Oriente Médio (+11%)
[59][60].

**Notas de precisão.** O acesso direto aos documentos primários (securelist.com e ics-cert.kaspersky.com)
esteve bloqueado pela política de rede desta sessão de pesquisa nos ciclos de 2026-08-17, 2026-09-19 e
2026-12-07; os valores dessas três atualizações vêm de cobertura jornalística independente que cita a
mesma série trimestral da Kaspersky — telemetria proprietária, portanto com independência limitada por
construção, mas com convergência exata do número central entre fontes de mercados/idiomas distintos em
cada ocasião, tratada aqui como corroboração suficiente [51][90][91]. Os relatórios do 4º trimestre de
2025, do 1º e do 2º trimestre de 2026 não publicaram tabela setorial consolidada, apenas o setor líder
isolado (óleo e gás em alta no 4T2025; manufatura, +1,0 p.p., no 1T2026; biometria líder isolada, com
26,44%, no 2T2026) [50][52][59][60] — lacuna que o relatório do 3º trimestre de 2026 encerrou ao
restabelecer o detalhamento setorial completo, acima. Uma busca inicial sobre o 2T2026 havia retornado uma
alegação avulsa de **21,3%** especificamente para energia elétrica, mas uma segunda checagem direcionada
ao conteúdo do relatório primário não a reproduziu — não incorporada, por não atender à regra de duas
fontes com o mesmo número; permanece descartada. Um detalhamento regional adicional do 3º trimestre de
2026 (Leste Asiático, alta atribuída ao backdoor XRed) apareceu em busca associado a agregadores de
confiabilidade não estabelecida e não foi incorporado a este capítulo.

A CISA publicou mais de **500 advisórios ICS** em 2025 — **508**, com **2.155 CVEs**, segundo a
Forescout, o primeiro ano acima de 500; o repositório CSAF oficial da CISA contém **506** advisórios de
2025 (482 ICSA e 24 ICSMA) —, com energia como 2º setor mais afetado [9][10]. (Os números "200+
fornecedores / 700+ produtos" que constavam aqui não se confirmaram para 2025: os 689 fornecedores e
2.783 produtos da Forescout são acumulados desde 2010.) Já a Nozomi Networks
identificou que **"Manipulação de Dados"** (*Data Manipulation*) foi a técnica mais detectada em
ambientes de clientes nos relatórios publicados em 2025 — três vezes mais frequente que a segunda técnica mais detectada
— e também a técnica dominante especificamente nos três setores mais monitorados: Manufatura, Transporte
e **Energia, Utilities e Resíduos** [7][8]. Em análise de mais de 500 mil redes sem fio no mundo (2º semestre de 2024), apenas
**6%** estavam adequadamente protegidas contra ataques de desautenticação (*deauth*) sem fio — vetor
usado para obter acesso profundo a infraestrutura crítica [7][8]. Em outra métrica de severidade — não de
volume —, a Waterfall Security Solutions, em parceria com a ICS STRIVE, registrou **57** incidentes
cibernéticos industriais com impacto físico confirmado (*cyber-physical*) em 2025, no cômputo global
cross-setorial — queda de **25%** frente aos 76 de 2024 —, dos quais 23 foram atribuídos a *ransomware*
(ante 45 em 2024); o relatório não detalha, nas fontes consultadas nesta pesquisa, um recorte específico
para o setor de energia elétrica dentro desse total [85][86]. A pesquisa *2026 State of Operational
Technology and Cybersecurity* da Fortinet (junho de 2026, mais de 700 profissionais de OT em setores
críticos, incluindo energia) constatou que **71%** das organizações relataram de 1 a 9 intrusões no
último ano (ante 47% na edição 2025) — alta que a própria Fortinet atribui em parte à melhor capacidade
de detecção —, enquanto as intrusões simultâneas em TI e OT caíram para **24%** (ante 60%); *phishing*
(76%) e *ransomware* (50%) seguem entre os vetores mais citados [63][64]. Na edição anterior (2025, mais
de 550 profissionais), **50%** relatavam um ou mais incidentes, interrupções com impacto em receita
tinham caído de 52% para 42%, e **52%** já colocavam a segurança OT sob o CISO, ante 16% em 2022 [5][6].

### Custo de um incidente com impacto em OT

A edição **2026** do *Cost of a Data Breach Report* da IBM mediu o custo médio de violação
especificamente do setor de energia em **USD 5,2 milhões** (5,24) — alta frente aos USD 4,83 milhões da edição
2025 [11][13][65], acompanhando o movimento geral de alta de 12% no custo médio global (que também subiu,
para USD 4,99 milhões, revertendo a queda da edição anterior) [46][47]. Energia está, junto com o setor financeiro,
entre os setores de maior concentração de ataques habilitados por IA dentro do grupo mais amplo de
infraestrutura crítica (62% desse tipo de ataque, segundo a mesma edição 2026) [46][47]. A edição **2025**
do mesmo relatório havia detalhado, especificamente, o recorte de incidentes com impacto em tecnologia
operacional (OT): **15%** das organizações estudadas sofreram incidentes de cibersegurança que afetaram
seu ambiente de OT; desse grupo, quase um quarto (~25%) relatou dano a sistemas ou equipamentos de OT.
Incidentes com impacto em OT custaram, em média, **USD 4,56 milhões** — acima da média global daquela
edição, USD 4,44 milhões [11][12]. Este número é distinto (e não deve ser confundido) do custo médio de
violação do setor de energia como um todo, atualizado acima: o primeiro mede incidentes com impacto em OT
em qualquer setor; o segundo mede qualquer violação de dados no setor de energia, com ou sem impacto em
OT. **Nota de atualização:** não foi localizado, no escopo desta pesquisa, um detalhamento equivalente
específico de impacto em OT (15%/25%/USD 4,56 milhões) para a edição 2026 — o valor de 2025 permanece
como referência mais recente confirmada para esse recorte específico. Como referência de severidade
regulatória internacional — fora do escopo direto deste capítulo, mas relevante como contraponto ao que
será discutido na seção Brasil —, a norma **NERC CIP** (North American Electric Reliability Corporation
Critical Infrastructure Protection), aplicável ao setor elétrico dos EUA, prevê multas de até **USD 1
milhão por dia por violação** em caso de não conformidade [11][12].

### Casos-marco: das redes elétricas ucranianas ao Pipedream

A tabela a seguir organiza, em ordem cronológica, os incidentes e famílias de malware ICS mais citados
na literatura técnica como marcos da categoria — cada atribuição de ator é creditada explicitamente à
fonte que a fez, nunca tratada como fato único e definitivo.

| Ano             | Evento                                                        | Ator (segundo quem)                                                | Impacto                                                                     |
|:-----------------|:----------------------------------------------------------------|:------------------------------------------------------------------------|:---------------------------------------------------------------------------------|
| 2015 (23/12)     | BlackEnergy 3 — apagão em três distribuidoras ucranianas        | Sandworm, segundo CISA/E-ISAC/SANS ICS, ESET e Dragos [14][15]          | 225–230 mil clientes sem energia por 1–6 horas; 1º apagão confirmado por ciberataque |
| 2016 (17/12)     | Industroyer / CrashOverride — apagão em Kyiv                    | Sandworm/ELECTRUM, segundo ESET e Dragos [16][17]                       | ~1/5 de Kyiv sem energia por ~1 hora; 1º malware conhecido *purpose-built* p/ redes elétricas |
| 2017 (jun–ago)   | Triton / Trisis / HatMan — SIS comprometido em petroquímica saudita | Instituto de pesquisa estatal russo, segundo FireEye/Mandiant — **não confirmado de forma independente** [18][19] | Sistema instrumentado de segurança desabilitado; sem dano físico confirmado          |
| 2021 (7/5)       | Colonial Pipeline — *ransomware* em sistemas de TI corporativa   | DarkSide (grupo de *ransomware* financeiramente motivado) [20][21]     | Duto (45% do combustível da Costa Leste dos EUA) desligado por precaução; resgate de 75 BTC (~USD 4,4 mi) |
| 2022 (8/4)       | Industroyer2 — tentativa de apagão contra distribuidora ucraniana | Sandworm, segundo ESET e CERT-UA [22][23]                              | ~2 milhões de pessoas na área de cobertura; apagão evitado por intervenção do CERT-UA |
| 2022 (13/4)      | Pipedream / Incontroller — *framework* modular contra PLCs      | CHERNOVITE, segundo Dragos (alta confiança); Mandiant nota consistência com interesse histórico russo [24][25] | Sem uso ativo confirmado até a data do advisório conjunto CISA/FBI/NSA/DOE          |
| 2024 (jan.; identificado em abr.) | FrostyGoop — interrupção de aquecimento distrital em Lviv, Ucrânia | Não identificado — nenhuma atribuição de grupo de ameaça localizada, segundo Dragos [26][27] | Mais de 600 prédios residenciais; ~2 dias sem aquecimento em temperaturas negativas   |
| 2025 (29/12); 2ª instalação revelada em 9/8/2026 | Pivô por APN celular privada — de parque eólico a usina de cogeração (CHP) na Polônia; *wiper* **DynoWiper** | Sandworm, segundo ESET (confiança média); ELECTRUM, segundo Dragos (confiança moderada; sobreposição com o cluster Sandworm); Static Tundra/FSB, segundo CERT Polska — atribuição contestada [48][49][76][77] | ~30 instalações eólicas/solares comprometidas; turbina a vapor e estação de tratamento de água de usina CHP (50 mil residentes) desligadas por sabotagem; sem interrupção ao público; 1º caso documentado de pivô TI→OT via APN privada |
| 2026 (desde mar.; advisório de 7/4, atualizado em 22/7) | Manipulação de PLCs expostos e falsificação de telas IHM/SCADA em Energia, Água e Governo (EUA) | CyberAv3ngers/Shahid Kaveh Group, vinculado ao IRGC Cyber Electronic Command (também rastreado como Storm-0784 pela Microsoft, Bauxite pela Dragos e UNC5691 pela Mandiant), segundo cobertura especializada sobre o advisório conjunto FBI/CISA/NSA/EPA/DOE/CNMF (AA26-097A) — nomeação explícita do grupo pela CISA no texto oficial não confirmada de forma independente nesta pesquisa [69][70][74][75] | Interrupções operacionais e perdas financeiras em múltiplas vítimas |
| 2026 (jul.; revelado em 23/8/2026) | Pequeno gerador de energia desligado por 4 dias no Reino Unido | Ligado ao Irã, segundo o *The Telegraph* — nome do grupo/APT não identificado [53][54] | Instalação de pequena escala; sem risco à rede nacional; 1º ataque desse tipo bem-sucedido contra infraestrutura de energia britânica, segundo autoridades |

O padrão histórico é revelador: o ataque de 2015 dependeu de acesso manual a interfaces homem-máquina
(HMI) após meses de *spear-phishing* e movimento lateral da rede de TI corporativa até o SCADA; o
Industroyer/CrashOverride de 2016 já dispensava esse passo, comunicando-se diretamente com protocolos
industriais (IEC 60870-5-101/104, IEC 61850, OPC) para abrir disjuntores de subestação [16][17]. O
Industroyer2 (2022) levou essa lógica adiante: um binário Windows único, com endereços de objetos de
informação IEC 60870-5-104 codificados especificamente para a subestação-alvo, foi agendado para
execução às 16h10 UTC do dia 8 de abril de 2022, seguido dez minutos depois pelo *wiper* **CaddyWiper**
para dificultar a recuperação — os atacantes já estavam na rede de TI da concessionária desde pelo menos
fevereiro de 2022 [22][23]. O caso Colonial Pipeline ilustra um padrão distinto e igualmente relevante: o
comprometimento nunca atingiu diretamente os sistemas de controle do duto — o acesso inicial ocorreu por
uma conta VPN desativada mas ainda válida, sem MFA — mas a resposta prudente da empresa foi desligar
proativamente a operação física, uma distinção às vezes obscurecida na cobertura popular do caso [20][21].
O caso mais recente da tabela, na Polônia, estende esse padrão de pivô TI→OT a um vetor até então inédito: em
29 de dezembro de 2025 um firewall/VPN FortiGate exposto à internet, sem MFA, em um parque eólico serviu de
ponto de apoio para os atacantes alcançarem, via um roteador celular Teltonika conectado a uma **APN privada**
da distribuidora local, uma usina de cogeração (CHP) não relacionada, onde CLPs Siemens foram colocados em
modo STOP. O CERT Polska classificou esse movimento — pivô entre instalações sem relação direta, unidas apenas
por compartilharem a mesma rede celular privada de um operador — como o primeiro caso documentado desse tipo.
O malware destrutivo usado contra a usina de cogeração foi batizado pela ESET de **DynoWiper** (detectado
como Win32/KillFiles.NMO): um *wiper* de destruição pura, que sobrescreve e apaga arquivos até o sistema
operacional ficar inutilizável, forçando restauração a partir de *backup*. A ESET atribui a campanha ao
Sandworm com confiança média; a Dragos, de forma independente, atribui com confiança moderada ao ator que
rastreia como **ELECTRUM** — o mesmo nome já usado neste capítulo para o grupo associado ao
Industroyer/CrashOverride (2016), que a Dragos avalia ter sobreposição com o cluster mais amplo Sandworm,
não um sinônimo estrito dele [48][76][77]. Em 9 de agosto de 2026, no DEF CON, o CERT Polska revelou que uma
segunda instalação menor havia sido comprometida pela mesma campanha por meio de um controlador WAGO PFC200
com credenciais padrão, achado cuja análise levou mais de três meses e por isso ficou fora do relatório
original de janeiro de 2026 [48][49]. Mais
um episódio de sabotagem contra infraestrutura de energia foi revelado em 23 de agosto de 2026, quando o
*The Telegraph* noticiou que hackers ligados ao Irã haviam derrubado, em julho de 2026, um pequeno gerador de
energia no Reino Unido por quatro dias — sem afetar a rede nacional, mas descrito por autoridades britânicas
como o primeiro caso desse tipo bem-sucedido contra o setor de energia do país; o nome do grupo/APT responsável
não foi identificado nas fontes consultadas [53][54].

Poucos dias depois, em 26 de agosto de 2026, o governo dos EUA deu uma resposta regulatória de peso a esse tipo
de ameaça: o presidente assinou a **Ordem Executiva 14421** (citada em cobertura mais antiga, e neste capítulo
até a atualização de novembro de 2026, como "Ordem Executiva 14420" — a renumeração não tem motivo publicamente
explicado nas fontes consultadas), declarando **emergência nacional** sobre riscos associados a equipamentos
elétricos do sistema de energia em massa (*bulk-power system*) produzidos no exterior, citando explicitamente
riscos de cibersegurança, acesso remoto não autorizado, sabotagem e disrupção de cadeia de suprimentos. A ordem
autoriza o Departamento de Energia dos EUA (DOE) a proibir, condicionar ou desfazer transações envolvendo esses
equipamentos, com prazo de **120 dias** (até 24/12/2026) para regras de implementação e **180 dias** (até
22/2/2027) para recomendações de revisão do regulamento federal de aquisições (FAR) [55][56]. Como primeiro
passo concreto desse processo, o DOE publicou em 9 de setembro de 2026 um *Request for Information* (RFI) no
*Federal Register* (Docket DOE-HQ-2026-1123, RIN 1901-AB79), com prazo de comentários encerrado em 9 de
outubro de 2026 [80][81][82]. É a primeira declaração formal de emergência nacional dos EUA motivada
especificamente por risco cibernético/cadeia de suprimentos ao sistema elétrico identificada nesta pesquisa — as
regras de implementação do DOE, previstas para 24/12/2026, ainda não haviam sido publicadas até a data desta
atualização, então o efeito prático segue em aberto.

### Atores relevantes: Sandworm/ELECTRUM e Volt Typhoon/VOLTZITE

**Sandworm Team** — também rastreado como APT44, ELECTRUM, Telebots, Voodoo Bear, Seashell Blizzard ou
FROZENBARENTS, conforme o fornecedor de inteligência — é atribuído pelo governo dos EUA à unidade
militar russa **GRU 74455** (Centro Principal de Tecnologias Especiais), ativo desde cerca de 2009. Em
outubro de 2020, o Departamento de Justiça dos EUA indiciou seis oficiais dessa unidade por operações
que incluem os ataques de 2015 e 2016 contra distribuidoras ucranianas, o *NotPetya* de 2017 e o
*Olympic Destroyer* de 2018 [28][29]. Desde novembro de 2022, o mesmo grupo (rastreado pelo
Google/Mandiant como FROZENBARENTS) tem mirado o setor de energia europeu, incluindo um ataque contra o
Caspian Pipeline Consortium [28][29]. **Nota de nomenclatura:** "ELECTRUM" é o nome que a Dragos atribui
especificamente ao grupo associado ao CrashOverride/Industroyer, que a Dragos avalia com
sobreposição/vínculo ao Sandworm mais amplo — mas os nomes não são sinônimos estritos em todas as fontes
[28][29].

Em 7 de fevereiro de 2024, CISA, NSA e FBI publicaram o advisório conjunto **AA24-038A**, alertando que
atores estatais da República Popular da China — rastreados pela Microsoft como **Volt Typhoon** — se
pré-posicionam em redes de TI de infraestrutura crítica dos EUA (Comunicações, Energia, Sistemas de
Transporte e Água/Esgoto) para possibilitar ciberataques disruptivos em caso de crise futura, usando
técnicas *living-off-the-land* para evitar detecção [30][31]. A Dragos rastreia um subgrupo com foco
específico em OT sob o nome **VOLTZITE**. Em um caso documentado, a concessionária municipal **Littleton
Electric Light and Water Departments (LELWD)**, em Massachusetts, foi comprometida por cerca de **300
dias** (fevereiro a novembro de 2023) antes de o FBI alertar a empresa; o objetivo observado foi
exfiltração de dados operacionais de OT (procedimentos de operação, layout da rede elétrica), não
disrupção imediata [30][31]. A Dragos afirma que a atividade da VOLTZITE contra infraestrutura crítica
ocidental continuou ao longo de 2025 — registrado aqui como atribuição da própria Dragos.

Um terceiro ator relevante para o recorte 2026 é o **CyberAv3ngers** (também conhecido como Shahid Kaveh
Group, Storm-0784 na nomenclatura da Microsoft, Bauxite na da Dragos e UNC5691 na da Mandiant), vinculado ao
IRGC Cyber Electronic Command — o mesmo grupo responsável pela campanha de 2023 contra CLPs Unitronics em
sistemas de água dos EUA (advisório AA23-335A). Cobertura especializada (Tenable, Security Boulevard)
associa esse grupo à atividade descrita no advisório conjunto FBI/CISA/NSA/EPA/DOE/CNMF **AA26-097A** (7 de
abril de 2026, atualizado em 22 de julho), que documentou manipulação de CLPs expostos à internet
(inicialmente Rockwell/Allen-Bradley, ampliado em julho para também incluir Schneider Electric e Siemens) e
falsificação de telas de IHM/SCADA em organizações de energia, água e governo dos EUA, com interrupções
operacionais e perdas financeiras em múltiplas vítimas desde março de 2026. **Nota de atribuição:** a
nomeação explícita do grupo no texto oficial do advisório da CISA não foi confirmada de forma independente
nesta pesquisa — a atribuição acima vem de cobertura secundária especializada, e é tratada aqui com o mesmo
cuidado já aplicado às demais atribuições deste capítulo [69][70][74][75].

Em 19 de agosto de 2026, NSA, CISA, FBI, DOE e EPA publicaram um advisório conjunto distinto — **AA26-231A**,
*Defending Against an Active Threat to Siemens S7 Series PLCs* —, alertando sobre reconhecimento e
pré-posicionamento ativos contra CLPs da série Siemens S7 (variantes de S7-200 a S7-1500) expostos à
internet ou mal segmentados, usando *scripts* de exploração gerados por IA sobre a biblioteca `snap7`. O
advisório não nomeia nenhum grupo ou país responsável, mas pesquisadores independentes (Tenable; Claroty)
associam o padrão de atividade ao mesmo grupo vinculado ao IRGC rastreado como CyberAv3ngers — uma ligação
não confirmada oficialmente, distinta da atribuição explícita do advisório anterior AA26-097A. Uma síntese
de cobertura secundária lista o setor de energia entre os afetados, junto com manufatura crítica,
água/esgoto, química e alimentos, mas essa especificação setorial **não foi confirmada diretamente no
texto oficial** nesta pesquisa [87][88][89].

### Fundamentos técnicos: Modelo Purdue e IEC 62443

O **Modelo Purdue** (Purdue Enterprise Reference Architecture, 1991) organiza ambientes industriais em
níveis hierárquicos, do processo físico (Nível 0) à TI corporativa (Níveis 4–5). Devido à convergência
TI/OT, uma extensão amplamente adotada — originada de trabalho do Departamento de Energia dos EUA —
insere um **Nível 3,5, a DMZ industrial**, como zona-tampão obrigatória entre OT e TI, já que a separação
física original deixou de ser suficiente com o aumento do fluxo de dados entre a camada de processo e a
nuvem/TI corporativa [32][33]. A Figura 1 detalha os seis níveis e anota quatro vetores de ataque
típicos pelos quais uma ameaça desce da TI corporativa até a OT crítica.

| Nível | Camada                              | Exemplos típicos                             | Papel na disponibilidade/segurança                                  |
|:-------:|:--------------------------------------|:-----------------------------------------------|:-------------------------------------------------------------------------|
| 0      | Processo físico                       | Sensores, atuadores, disjuntores, válvulas    | Impacto físico direto — máxima criticidade de disponibilidade e segurança |
| 1      | Controle                              | PLCs, RTUs                                    | Execução direta de comandos de controle — zona crítica                  |
| 2      | Supervisão                            | SCADA, HMI                                    | Visibilidade e controle remoto do processo — ponto de pivô histórico     |
| 3      | Operações de manufatura               | MES, historiador de dados                     | Gestão de operações do site — ainda OT, mas sem controle direto do processo |
| 3,5    | DMZ industrial                        | *Jump servers*, proxies de dados              | Zona-tampão obrigatória TI↔OT (extensão pós-1991)                        |
| 4/5    | TI corporativa / Enterprise           | ERP, e-mail corporativo, internet             | Fora do perímetro de disponibilidade crítica                            |

![Modelo Purdue com os seis níveis (0 a 5, incluindo a DMZ industrial 3,5), zona crítica OT (níveis 0-1) destacada em vermelho, e quatro vetores de ataque anotados: pivô TI-OT, acesso remoto de terceiros, mídia removível e comprometimento de fornecedor](../assets/diagramas/03-modelo-purdue.svg)

*Figura 1 — Modelo Purdue (níveis 0–5, com a DMZ industrial no nível 3,5), zona crítica OT em destaque e
quatro vetores de ataque anotados pelos quais uma ameaça desce da TI corporativa até a OT — pivô TI→OT,
acesso remoto de terceiros, mídia removível e comprometimento de fornecedor/cadeia de suprimentos, todos
inspirados nos casos-marco discutidos acima [32][33].*

A série **ISA/IEC 62443** é o principal conjunto de normas internacionais de cibersegurança para sistemas
de automação e controle industrial (IACS), organizada em quatro grupos — Fundamentos, Políticas e
Procedimentos, Sistema e Componente —, com o modelo de **zonas e conduítes** construído diretamente sobre
a hierarquia do Modelo Purdue, mapeando cada nível a uma zona de segurança com um **Nível de Segurança
(SL 1 a 4)** correspondente [34][35]. A norma define sete requisitos fundamentais: controle de
identificação e autenticação, controle de uso, integridade do sistema, confidencialidade de dados,
restrição de fluxo de dados, resposta oportuna a eventos e disponibilidade de recursos [34][35]. A IEC
62443 é referenciada na Figura 2, adiante, como referência técnica internacional que operacionaliza, na
prática, as exigências mais genéricas da regulação brasileira.

## Recorte Brasil

O Brasil tem, desde 2021, um marco regulatório central de cibersegurança dedicado ao setor elétrico —
mas a fiscalização efetiva desse marco só começou a se materializar em 2025, e a camada operacional do
Operador Nacional do Sistema Elétrico (ONS) segue, segundo as fontes consultadas, em processo de
consolidação.

### Regulação do setor elétrico: ANEEL, ONS e o ARCiber

A **Resolução CNPE nº 24/2021** atribuiu à ANEEL a coordenação de ações setoriais de resposta a
incidentes cibernéticos, preparando o terreno para o marco regulatório propriamente dito: a **Resolução
Normativa ANEEL nº 964, de 14 de dezembro de 2021** (em vigor desde 1º de julho de 2022), que estabelece
diretrizes e conteúdo mínimo de políticas de segurança cibernética para concessionárias, permissionárias,
autorizadas e demais agentes do setor elétrico, incluindo o próprio ONS [36][37]. A resolução define o
**ARCiber (Ambiente Regulado Cibernético)**, composto pelos centros de operação dos agentes, pelos
equipamentos de infraestrutura de troca de dados/voz para o ambiente operacional do ONS ou de outros
agentes, e pelo próprio ambiente operacional do ONS [36][37].

Em paralelo, o ONS encaminhou à ANEEL, em 10 de dezembro de 2019, uma proposta de submódulo dos
**Procedimentos de Rede** destinada a estabelecer os controles técnicos de segurança cibernética a serem
implementados no ARCiber, com cronograma de implementação em ondas [38][39]. A proposta virou a **Rotina Operacional
RO-CB.BR.01** (rev. 00), *Controles mínimos de segurança cibernética para o Ambiente Regulado
Cibernético*, no **Submódulo 5.13** do Manual de Procedimentos da Operação, **vigente desde 9 de julho de
2021**, com duas ondas de implementação — 18 e 27 meses, ou seja, até janeiro e outubro de 2023, quando a
conformidade passou a ser exigida [66][67][68]. (Correção em 24/09/2026: versões anteriores deste
capítulo registravam como lacuna o número e a vigência do submódulo, e três ondas de 18, 27 e 36 meses.
Uma fonte data a publicação em 22/3/2023, provavelmente de revisão posterior; não se verificou se existe
revisão ≥ 01.)

A primeira fiscalização concreta veio somente quatro anos depois: por meio do **Despacho ANEEL nº 427,
de 17 de fevereiro de 2025**, os agentes do setor elétrico tiveram até **30 de junho de 2025** para
enviar à ANEEL as informações necessárias ao acompanhamento da implementação de suas políticas de
segurança cibernética, conforme exigido pela RN nº 964/2021 [40][41]. Em **2 de dezembro de 2025**, o ONS
abriu uma pesquisa com os agentes do setor para colher sugestões e pontos de atenção sobre a versão em
vigor da RO-CB.BR.01, como insumo para um ciclo de revisão **previsto para ocorrer ao longo de 2026**,
com foco em modernizar as exigências e incorporar práticas internacionais; até 7 de dezembro de 2026 não
havia texto revisado publicado nem cronograma definitivo de conclusão — a versão vigente (rev. 00,
9/7/2021) permanece em vigor [78][79]. A Figura 2 organiza essas camadas
regulatórias em linha do tempo, incluindo a referência técnica internacional da IEC 62443 (não é norma
brasileira, mas é amplamente usada para operacionalizar os requisitos mais genéricos da RN 964/2021) e o
submódulo de cibersegurança do ONS (Submódulo 5.13, vigente desde 9/7/2021).

![Mapa em linha do tempo das camadas regulatórias do setor elétrico brasileiro: Resolução CNPE nº 24/2021, RN ANEEL nº 964/2021 (ARCiber), IEC 62443 como referência técnica internacional, Despacho ANEEL nº 427/2025 e a lacuna do submódulo de cibersegurança do ONS ainda sem número/vigência final confirmados](../assets/diagramas/03-mapa-regulatorio-energia-br.svg)

*Figura 2 — Linha do tempo das camadas regulatórias e de referência técnica que incidem sobre o setor
elétrico brasileiro, de 2019 (proposta original do ONS) a 2026. A figura ainda representa o submódulo do ONS como lacuna; o
dado correto é o Submódulo 5.13, vigente desde 9/7/2021, e a figura será atualizada
[36][37][38][39][40][41][66].*

### Incidentes conhecidos no setor de energia brasileiro

No início de fevereiro de 2021, duas grandes empresas de energia brasileiras sofreram ataques de
*ransomware* na mesma semana. Na **Eletrobras**, o incidente ocorreu na subsidiária **Eletronuclear** e
afetou servidores da rede administrativa, sem impacto nas usinas nucleares Angra 1 e Angra 2 — fisicamente
desconectadas da rede administrativa — nem no Sistema Interligado Nacional [42][43]. Na **Copel**
(Companhia Paranaense de Energia), o ataque foi atribuído ao grupo de *ransomware* **DarkSide**, que
alegou ter roubado mais de **1.000 GB de dados**, incluindo informações de acesso a infraestrutura
sensível e dados pessoais de executivos e clientes — os atacantes alegaram ter obtido acesso à solução de
gestão de acessos privilegiados **CyberArk** da empresa e exfiltrado senhas em texto claro de sua
infraestrutura local e de internet [42][43]. Ambos os incidentes ilustram um padrão recorrente também
observado no setor financeiro (capítulo 02): sistemas administrativos de TI comprometidos, com
segmentação bem-sucedida evitando impacto nos sistemas de operação/OT críticos.

Em **14 de novembro de 2025**, o grupo de *ransomware*/extorsão **Everest** publicou em seu site de
vazamento a alegação de ter invadido a **Petrobras** e sua parceira **SAExploration** (contratada de
dados sísmicos), afirmando ter roubado mais de **176 GB** de dados de navegação sísmica, dos quais mais de
**90 GB** pertenceriam diretamente à Petrobras — incluindo posicionamento de embarcações, configurações
de equipamentos e leituras de hidrofones [44][45]. A Petrobras declarou que a violação envolve um
**terceiro** (a contratada) e que seus próprios sistemas permanecem íntegros [44][45]. **Esta divergência
entre a alegação do grupo atacante e a posição oficial da empresa permanece contestada** e não foi
possível arbitrá-la com certeza no escopo desta pesquisa — o mesmo padrão de contestação já registrado no
caso do Banco Neon, no capítulo 02.

Em **julho de 2026**, a Kaspersky descreveu a campanha **Armored Likho**, que combina espionagem e crime
contra órgãos de governo e o **setor elétrico** no Brasil, na Rússia e no Cazaquistão: *spear-phishing*,
o coletor BusySnake e o túnel Go2Tunnel, com um carregador que traz indícios de código gerado por IA. Não
há vítima brasileira nomeada nem impacto operacional relatado [71][72].

Em **14 de maio de 2026**, a **Cemig** (Companhia Energética de Minas Gerais) confirmou acesso não
autorizado a uma de suas bases de dados, resultando em vazamento de dados cadastrais — nome, CPF,
endereço, e-mail, telefone e valor de fatura — de cerca de **135 mil clientes** [57][58]. A empresa
afirmou que o incidente **não teve impacto operacional** e que o acesso indevido foi bloqueado assim que
detectado; o caso foi comunicado à ANPD, à ANEEL e à autoridade policial [57][58]. Diferentemente dos
casos Eletrobras/Copel e Petrobras/Everest, não houve reivindicação de grupo de *ransomware* nas fontes
consultadas — ainda assim, o caso segue o mesmo padrão recorrente de sistemas de TI corporativa/atendimento
ao cliente comprometidos sem impacto confirmado em OT.

## Ameaças × impacto no setor de energia

| Ameaça                                                    | Probabilidade | Impacto  | Evidência                                                                    |
|:-------------------------------------------------------------|:----------------:|:-----------:|:----------------------------------------------------------------------------------|
| *Ransomware* direto contra organizações industriais            | Alta            | Crítico    | Dragos: +64% a/a, 119 grupos, ~3.300 orgs. impactadas em 2025 [3][4]              |
| Manipulação de dados em ambientes Energia/Utilities            | Média-Alta      | Alto       | Técnica dominante, 3x mais frequente que a 2ª mais detectada (Nozomi) [7][8]      |
| Pré-posicionamento silencioso de ator estatal (Volt Typhoon)   | Média           | Crítico    | Caso LELWD: ~300 dias de permanência sem disrupção imediata [30][31]              |
| Malware *purpose-built* para ICS elétrico (classe Industroyer)  | Baixa           | Crítico    | Industroyer, Industroyer2, FrostyGoop — 3 casos documentados em 6 anos [16][17][22][23][26][27] |
| *Ransomware* em TI com impacto colateral em OT (padrão Colonial) | Alta           | Alto       | Colonial Pipeline: desligamento preventivo, 45% do combustível da Costa Leste dos EUA [20][21] |
| Comprometimento de fornecedor/terceiro (cadeia de suprimentos)  | Média          | Alto       | Petrobras/SAExploration (contestado); padrão já visto no setor financeiro [44][45] |
| Vazamento de dados em massa                                    | Média          | Médio-Alto | Caso Cemig (~135 mil clientes, mai/2026), sem impacto operacional [57][58]        |
| Espionagem APT contra o setor elétrico brasileiro             | Média          | Alto       | Armored Likho, jul/2026 [71][72] |

## Obrigações regulatórias do setor elétrico brasileiro

| Norma / iniciativa                                          | Órgão emissor            | Escopo                                             | Exigência-chave                                     | Prazo / status                             |
|:----------------------------------------------------------------|:------------------------------|:------------------------------------------------------|:-------------------------------------------------------|:-------------------------------------------------|
| LGPD (Lei nº 13.709/2018)                                    | Congresso Nacional / ANPD | Todos os setores, dados pessoais                   | Consentimento e governança de dados                  | Em vigor desde 2020 (transversal)                |
| Resolução CNPE nº 24/2021                                    | CNPE                       | Coordenação setorial de resposta a incidentes       | Atribui à ANEEL a coordenação setorial                | Em vigor                                          |
| RN ANEEL nº 964/2021                                        | ANEEL                      | Concessionárias, permissionárias, autorizadas, ONS  | Política de segurança cibernética + define o ARCiber  | Vigente desde 1º/7/2022                          |
| Submódulo 5.13 — RO-CB.BR.01 (ONS)                           | ONS / ANEEL                | Centros de operação e infraestrutura ONS↔agentes    | Controles mínimos de segurança cibernética no ARCiber | Vigente desde 9/7/2021; ondas de 18 e 27 meses (até out/2023); revisão em curso (consulta aberta em dez/2025, prevista ao longo de 2026, sem texto novo até dez/2026) |
| Despacho ANEEL nº 427/2025                                   | ANEEL                      | Todos os agentes sob a RN nº 964/2021               | Envio de informações sobre implementação da política  | Prazo encerrado em 30/6/2025                     |
| ISA/IEC 62443                                                | ISA/IEC (internacional)   | IACS em geral — referência técnica                  | Zonas, conduítes, Níveis de Segurança (SL 1–4)        | Referência técnica; não é lei brasileira         |

## Fontes

[1] Dragos. *Dragos Reports OT/ICS Cyber Threats Escalate Amid Geopolitical Conflicts and Increasing
Ransomware Attacks (2025 OT/ICS Cybersecurity Year in Review)*. Fevereiro de 2025.
https://www.dragos.com/resources/press-release/dragos-reports-ot-ics-cyber-threats-escalate-amid-geopolitical-conflicts-and-increasing-ransomware-attacks

[2] TechTarget. *Dragos: Ransomware attacks against industrial orgs up 87%*. 2025.
https://www.techtarget.com/searchsecurity/news/366619652/Dragos-Ransomware-attacks-against-industrial-orgs-up-87

[3] Dragos. *Dragos 2026 OT Report Shows Surge in Threat Groups and Ransomware*. Fevereiro de 2026.
https://www.dragos.com/resources/press-release/dragos-2026-year-in-review-new-ot-threats-ransomware

[4] Cybersecurity Magazine. *Dragos: Operational Tech Under Increasing Risk of Attack*. 2026.
https://cybermagazine.com/news/dragos-ot-ics-cybersecurity-report

[5] Fortinet. *2025 State of Operational Technology and Cybersecurity Report*. 2025.
https://www.fortinet.com/resources/reports/state-ot-cybersecurity

[6] Industrial Cyber. *OT cybersecurity becomes a board-level priority as industrial security maturity
rises, Fortinet finds*. 2025.
https://industrialcyber.co/industrial-cyber-attacks/ot-cybersecurity-becomes-a-board-level-priority-as-industrial-security-maturity-rises-fortinet-finds/

[7] Nozomi Networks. *OT/IoT Cybersecurity Trends & Insights, February 2025* / *Nozomi Networks Assesses
the 2025 OT/IoT Cybersecurity Threat Landscape (July 2025)*. 2025.
https://www.nozominetworks.com/ot-iot-cybersecurity-trends-insights-february-2025

[8] PR Newswire. *Nozomi Networks Labs Report Finds Wireless Networks Unprotected as Threats to Critical
Infrastructure Escalate*. 2025.
https://www.prnewswire.com/news-releases/nozomi-networks-labs-report-finds-wireless-networks-unprotected-as-threats-to-critical-infrastructure-escalate-302385820.html

[9] Forescout. *ICS Cybersecurity in 2026: Vulnerabilities and the Path Forward*. 19 de fevereiro de 2026.
https://www.forescout.com/blog/ics-cybersecurity-in-2026-vulnerabilities-and-the-path-forward/

[10] CISA. Repositório oficial de advisórios em CSAF (`cisagov/CSAF`, pasta `csaf_files/OT/white/2025`,
506 arquivos de 2025), consultado em 24 de setembro de 2026. https://github.com/cisagov/CSAF

[11] IBM. *Cost of a Data Breach Report 2025*. 2025. https://www.ibm.com/reports/data-breach

[12] DeepStrike. *Energy and Utilities Cybersecurity Statistics 2026: OT & Grid Risk*. 2026.
https://deepstrike.io/blog/energy-utilities-cybersecurity-statistics

[13] DataBreachCost.com. *Data Breach Cost by Industry (IBM 2025)*. 2025.
https://databreachcost.com/by-industry

[14] CISA. *Cyber-Attack Against Ukrainian Critical Infrastructure (IR-ALERT-H-16-056-01)*. 2016.
https://www.cisa.gov/news-events/ics-alerts/ir-alert-h-16-056-01

[15] E-ISAC / SANS ICS. *Analysis of the Cyber Attack on the Ukrainian Power Grid (TLP:White)*. 2016.
https://media.kasperskycontenthub.com/wp-content/uploads/sites/43/2016/05/20081514/E-ISAC_SANS_Ukraine_DUC_5.pdf

[16] SecurityWeek. *'Industroyer' ICS Malware Linked to Ukraine Power Grid Attack*. 2017.
https://www.securityweek.com/industroyer-ics-malware-linked-ukraine-power-grid-attack/

[17] Wikipedia. *Industroyer*. https://en.wikipedia.org/wiki/Industroyer

[18] Wikipedia. *Triton (malware)*. https://en.wikipedia.org/wiki/Triton_(malware)

[19] MIT Technology Review. *Triton is the world's most murderous malware, and it's spreading*. Março de
2019. https://www.technologyreview.com/2019/03/05/103328/cybersecurity-critical-infrastructure-triton-malware/

[20] Departamento de Energia dos EUA (DOE/CESER). *Colonial Pipeline Cyber Incident*.
https://www.energy.gov/ceser/colonial-pipeline-cyber-incident

[21] Wikipedia. *Colonial Pipeline ransomware attack*. https://en.wikipedia.org/wiki/Colonial_Pipeline_ransomware_attack

[22] ESET. *Industroyer2: Industroyer reloaded*. Abril de 2022.
https://www.welivesecurity.com/2022/04/12/industroyer2-industroyer-reloaded/

[23] Claroty Team82. *Industroyer2 Variant Surfaces in Foiled Attack Against Ukraine Electricity
Provider*. 2022. https://claroty.com/team82/blog/industroyer2-variant-surfaces-in-foiled-attack-against-ukraine-electricity-provider

[24] TheHackerNews. *US Warns of APT Hackers Targeting ICS/SCADA Devices*. Abril de 2022.
https://thehackernews.com/2022/04/us-warns-of-apt-hackers-targeting.html

[25] CyberScoop. *Feds warn about foreign government-connected hackers aiming to disrupt vital industrial
systems*. 2022. https://cyberscoop.com/cisa-doe-fbi-nsa-pipedream-chernovite-ics/

[26] Dragos. *How to Protect Against FrostyGoop: ICS Malware Targeting Operational Technology*. 2024.
https://www.dragos.com/blog/protect-against-frostygoop-ics-malware-targeting-operational-technology

[27] The Record (Recorded Future News). *FrostyGoop malware left 600 Ukrainian households without heat
this winter*. 2024. https://therecord.media/frostygoop-malware-ukraine-heat

[28] MITRE ATT&CK. *Sandworm Team, G0034*. https://attack.mitre.org/groups/G0034/

[29] Wikipedia. *Sandworm (hacker group)*. https://en.wikipedia.org/wiki/Sandworm_(hacker_group)

[30] CISA. *PRC State-Sponsored Actors Compromise and Maintain Persistent Access to U.S. Critical
Infrastructure (AA24-038A)*. Fevereiro de 2024.
https://www.cisa.gov/news-events/cybersecurity-advisories/aa24-038a

[31] SecurityWeek. *China's Volt Typhoon Hackers Dwelled in US Electric Grid for 300 Days*. 2026.
https://www.securityweek.com/chinas-volt-typhoon-hackers-dwelled-in-us-electric-grid-for-300-days/

[32] Fortinet. *What Is the Purdue Model? | Fortinet Cyberglossary*.
https://www.fortinet.com/resources/cyberglossary/purdue-model

[33] SentinelOne. *What Is the Purdue Model? Definition, Level & Best Practices*.
https://www.sentinelone.com/cybersecurity-101/cybersecurity/what-is-the-purdue-model/

[34] O Setor Elétrico. *IEC 62443: reforçando a segurança cibernética em infraestrutura crítica*.
https://www.osetoreletrico.com.br/iec-62443-reforcando-a-seguranca-cibernetica-em-infraestrutura-critica/

[35] ISA São Paulo Section. *Cibersegurança Industrial e a Norma ISA/IEC 62443: Essencial para
Engenheiros e Técnicos de Produção*.
https://isasp.org.br/ciberseguranca-industrial-e-a-norma-isa-iec-62443-essencial-para-engenheiros-e-tecnicos-de-producao/

[36] ANEEL. *Resolução normativa Aneel nº 964, de 14 de dezembro de 2021* (texto oficial).
https://www2.aneel.gov.br/cedoc/ren2021964.html

[37] PwC Brasil. *Resolução Normativa da Aneel 964: sua empresa está preparada para cumpri-la?*. 2022.
https://www.pwc.com.br/pt/estudos/setores-atividade/energia/2022/resolucao-normativa-da-aneel-964.html

[38] ONS. *ONS propõe Procedimento de Rede sobre segurança cibernética*. 2020.
https://www.ons.org.br/Paginas/Noticias/20200424-procedimentoderedesegurancacibernetica.aspx

[39] ANEEL. *Análise de Impacto Regulatório (AIR) sobre segurança cibernética no Setor*.
https://www2.aneel.gov.br/cedoc/air2021003srt.pdf

[40] ANEEL. *Agentes do setor elétrico têm até o dia 30 de junho para enviar informações sobre segurança
cibernética*. Fevereiro de 2025.
https://www.gov.br/aneel/pt-br/assuntos/noticias/2025/agentes-do-setor-eletrico-tem-ate-o-dia-30-de-junho-para-enviar-informacoes-sobre-seguranca-cibernetica

[41] ISC Brasil. *Aneel inicia fiscalização da segurança cibernética na redes de energia do país*. 2025.
https://www.iscbrasil.com.br/pt-br/blog/seguranca-publica/aneel-inicia-fiscalizacao-da-seguranca-cibernetica-na-redes-de-e.html

[42] BleepingComputer. *Eletrobras, Copel energy companies hit by ransomware attacks*. 2021.
https://www.bleepingcomputer.com/news/security/eletrobras-copel-energy-companies-hit-by-ransomware-attacks/

[43] Canaltech. *Eletrobras e Copel são vítimas de ataques de ransomware*. 2021.
https://canaltech.com.br/seguranca/eletrobras-e-copel-sao-vitimas-de-ataques-de-ransomware-178557/

[44] Hackread. *Everest Ransomware Says It Breached Brazilian Energy Giant Petrobras*. Novembro de 2025.
https://hackread.com/everest-ransomware-brazil-petrobras-breach/

[45] Cybernews. *Hackers claim oil giant Petrobras, alleging oil-rich maps theft*. 2025.
https://cybernews.com/security/brazil-petrobras-ransomware-attack/

[46] IBM Newsroom. *IBM Study: One in Four Malicious Breaches are AI-Enabled, Costing Companies $6
Million on Average*. 29 de julho de 2026.
https://newsroom.ibm.com/2026-07-29-ibm-study-one-in-four-malicious-breaches-are-ai-enabled,-costing-companies-6-million-on-average

[47] eDiscovery Today. *2026 Cost of a Data Breach Report by IBM*. 30 de julho de 2026.
https://ediscoverytoday.com/2026/07/30/2026-cost-of-a-data-breach-report-by-ibm-cybersecurity-trends/

[48] ESET WeLiveSecurity. *ESET Research: Sandworm behind cyberattack on Poland's power grid in late 2025*.
Janeiro de 2026.
https://www.welivesecurity.com/en/eset-research/eset-research-sandworm-cyberattack-poland-power-grid-late-2025/

[49] SecurityWeek. *Novel Private APN Pivot Let Hackers Sabotage Second Polish Energy Facility*. Agosto de
2026. https://www.securityweek.com/novel-private-apn-pivot-let-hackers-sabotage-second-polish-energy-facility/

[50] Kaspersky ICS CERT. *Threat landscape for industrial automation systems. Q4 2025* (2 de abril de 2026)
e *Q1 2026* (9 de junho de 2026). 2026.
https://ics-cert.kaspersky.com/publications/reports/2026/04/02/threat-landscape-for-industrial-automation-systems-q4-2025/
e https://ics-cert.kaspersky.com/publications/reports/2026/06/09/threat-landscape-for-industrial-automation-systems-q1-2026/

[51] BusinessWorld. *Malicious Objects Targeted 21.9% Of ICS Computers Globally In Q1 2025: Report*. 2025.
https://www.businessworld.in/article/malicious-objects-targeted-219-of-ics-computers-globally-in-q1-2025-report-557276

[52] ITWeb. *Kaspersky ICS CERT: The beginning of 2026 showed an increase in cyber attacks on the
manufacturing sector*. 8 de julho de 2026.
https://www.itweb.co.za/article/kaspersky-ics-cert-the-beginning-of-2026-showed-an-increase-in-cyber-attacks-on-the-manufacturing-sector/KzQenMjyX5j7Zd2r

[53] CNBC. *Small UK power plant shut down after Iran-linked cyberattack: report*. 23 de agosto de 2026.
https://www.cnbc.com/2026/08/23/small-uk-power-plant-shut-down-after-iran-linked-cyberattack-report.html

[54] SecurityWeek. *Iran-Linked Hackers Shut Down UK Power Plant for Four Days*. Agosto de 2026.
https://www.securityweek.com/iran-linked-hackers-shut-down-uk-power-plant-for-four-days/

[55] The White House. *Declaring a National Emergency to Secure the United States Bulk-Power System*. 26 de
agosto de 2026.
https://www.whitehouse.gov/presidential-actions/2026/08/declaring-a-national-emergency-to-secure-the-united-states-bulk-power-system/

[56] Holland & Knight. *Executive Order Declares National Emergency to Secure U.S. Bulk-Power System*.
Setembro de 2026.
https://www.hklaw.com/en/insights/publications/2026/09/executive-order-declares-national-emergency-to-secure-us

[57] CanalEnergia. *Cemig confirma vazamento de dados de 135 mil clientes após ataque cibernético*. Maio de
2026. https://www.canalenergia.com.br/noticias/53347138/cemig-confirma-vazamento-de-dados-de-135-mil-clientes-apos-ataque-cibernetico

[58] ConvergenciaDigital. *Cemig assume vazamento de dados de cerca de 135 mil clientes*. Maio de 2026.
https://convergenciadigital.com.br/mercado/cemig-assume-vazamento-de-dados-de-cerca-de-135-mil-clientes/

[59] Kaspersky ICS CERT / Securelist. *Threat landscape for industrial automation systems. Q2 2026*
(*Industrial threat report for Q2 2026*). 25 de agosto de 2026.
https://securelist.com/industrial-threat-report-q2-2026/121159/

[60] Security MEA. *Rise in Ransomware Targeting Industrial Control Systems*. 26 de agosto de 2026.
https://securitymea.com/2026/08/26/rise-in-ransomware-targeting-industrial-control-systems/

[61] Dragos. *Industrial Ransomware Analysis for Q2 2026*. 10 de agosto de 2026.
https://www.dragos.com/blog/dragos-industrial-ransomware-analysis-q2-2026

[62] Help Net Security. *Ransomware gangs don't need control system access to disrupt industrial
production*. 11 de agosto de 2026. https://www.helpnetsecurity.com/2026/08/11/industrial-ransomware-attacks-q2-2026/

[63] Fortinet. *While OT Security Is Maturing, Risk Is Not Slowing Down* (2026 State of Operational
Technology and Cybersecurity Report). 9 de junho de 2026.
https://www.fortinet.com/blog/operational-technology/while-ot-security-is-maturing-risk-is-not-slowing-down

[64] Cybersecurity Insiders. *Fortinet OT Cybersecurity Report: 53% of Industrial Orgs Now Under CISO*.
11 de junho de 2026. https://www.cybersecurity-insiders.com/fortinet-ot-cybersecurity-report-ciso-ownership/

[65] DataBreachCost.com. *IBM Cost of a Data Breach Report 2026: Key Findings*. 2026.
https://databreachcost.com/report/2026

[66] ONS. *Manual de Procedimentos da Operação, Módulo 5, Submódulo 5.13 — RO-CB.BR.01 rev. 00, Controles
mínimos de segurança cibernética para o Ambiente Regulado Cibernético* (vigência em 09/07/2021).
https://www.ons.org.br/acervodigitaldocumentosepublicacoes/ro-cb.br.01_rev.00.pdf

[67] Secureway. *ONS: agentes e operadores em conformidade com a rotina cibernética*. 2022.
https://secureway.com.br/ons-agentes-e-operadores-em-conformidade-com-a-rotina-cibernetica/

[68] EDR Tecnologia. *Submódulo 5.13 — Ambiente Regulado Cibernético (ARCiber) do Procedimento de Rede do
ONS*. https://www.edrtecnologia.com.br/post/subm%C3%B3dulo-5-13-ambiente-regulado-cibernetico-arciber-do-procedimento-de-rede-do-ons-o-que-signi

[69] CISA, FBI, NSA, EPA, DOE e CNMF. *AA26-097A — Iranian-Affiliated Cyber Actors Exploit Programmable
Logic Controllers Across US Critical Infrastructure*. 7 de abril de 2026 (atualizado em 22 de julho de
2026). https://www.cisa.gov/news-events/cybersecurity-advisories/aa26-097a

[70] Crowell & Moring. *Federal Agencies Warn of Iranian-Affiliated Cyber Actors Exploiting
Internet-Facing Operational Technology Devices*. Abril de 2026.
https://www.crowell.com/en/insights/client-alerts/federal-agencies-warn-of-iranian-affiliated-cyber-actors-exploiting-internet-facing-operational-technology-devices

[71] The Hacker News. *Armored Likho Targets Government Agencies, Power Sector with BusySnake Stealer*.
3 de julho de 2026. https://thehackernews.com/2026/07/armored-likho-targets-government.html

[72] SecurityWeek. *Armored Likho APT Targeting Government, Electric Power Entities*. 6 de julho de 2026.
https://www.securityweek.com/armored-likho-apt-targeting-government-electric-power-entities/

[73] Infosecurity Magazine. *Significant Rise in Ransomware Targeting Industrial Operations*. 17 de
fevereiro de 2026. https://www.infosecurity-magazine.com/news/rise-in-ransomware-targeting/

[74] Tenable. *What to Know About CyberAv3ngers: The IRGC-Linked Group Targeting Critical
Infrastructure*. 2026.
https://www.tenable.com/blog/what-to-know-about-cyberav3ngers-the-irgc-linked-group-targeting-critical-infrastructure

[75] Security Boulevard. *Iranian Attackers Are Targeting U.S. Energy, Water Systems, Federal Agencies
Say*. Abril de 2026.
https://securityboulevard.com/2026/04/iranian-attackers-are-targeting-u-s-energy-water-systems-federal-agencies-say/

[76] The Hacker News. *Russia-Aligned ELECTRUM Tied to December 2025 Cyber Attack on Polish Power Grid*.
Janeiro de 2026. https://thehackernews.com/2026/01/russian-electrum-tied-to-december-2025.html

[77] The Register. *Moscow likely behind wiper attack on Poland's power grid, experts say*. 26 de janeiro
de 2026. https://www.theregister.com/2026/01/26/moscow_likely_behind_wiper_attack/

[78] Cenário Energia. *ONS abre consulta para aprimorar rotina de segurança cibernética do setor
elétrico*. 2 de dezembro de 2025.
https://cenarioenergia.com.br/2025/12/02/ons-abre-consulta-para-aprimorar-rotina-de-seguranca-cibernetica-do-setor-eletrico/

[79] Brasil Energia / EnergiaHoje. *Novas rotinas de segurança cibernética do ONS começam a mexer com
agentes*. Dezembro de 2025.
https://brasilenergia.com.br/energia/operacao/novas-rotinas-de-seguranca-cibernetica-do-ons-comecam-a-mexer-com-agentes

[80] McGuireWoods. *DOE Issues Request for Information on Securing U.S. Bulk-Power System Under Executive
Order 14421*. Setembro de 2026.
https://www.mcguirewoods.com/client-resources/alerts/2026/9/doe-issues-request-for-information-on-securing-u-s-bulk-power-system-under-executive-order-14421/

[81] Davis Wright Tremaine (DWT). *U.S. Department of Energy Seeks Input on Bulk-Power System Executive
Order*. Setembro de 2026.
https://www.dwt.com/blogs/energy--environmental-law-blog/2026/09/doe-bulk-power-system-rfi-eo-14421

[82] Mayer Brown. *Department of Energy Issues Request for Information with a Deadline of October 9, 2026,
as First Step of Rulemaking Process for Restrictions on Foreign-Sourced Bulk Power Equipment*. Setembro de
2026. https://www.mayerbrown.com/en/insights/publications/2026/09/department-of-energy-issues-request-for-information-with-a-deadline-of-october-9-2026-as-first-step-of-rulemaking-process-for-restrictions-on-foreign-sourced-bulk-power-equipment

[83] Dragos. *Industrial Ransomware Analysis for Q3 2026*. Novembro de 2026.
https://www.dragos.com/blog/dragos-industrial-ransomware-analysis-q3-2026

[84] IT Brief Australia / SecurityBrief Australia. *Australia logs 20 industrial ransomware incidents in
Q3*. 17 de novembro de 2026. https://itbrief.com.au/story/australia-logs-20-industrial-ransomware-incidents-in-q3

[85] Waterfall Security Solutions (com ICS STRIVE). *2026 OT Cyber Threat Report*. Março de 2026.
https://waterfall-security.com/ot-insights-center/ot-cybersecurity-insights-center/2026-ot-cyber-threat-report/

[86] Dale Peterson. *Number of Cyber Incidents With a Physical Impact Down in 2025*. 31 de março de 2026.
https://dale-peterson.com/2026/03/31/number-of-cyber-incidents-with-a-physical-impact-down-in-2025/

[87] NSA, CISA, FBI, DOE e EPA. *AA26-231A — Defending Against an Active Threat to Siemens S7 Series
PLCs*. 19 de agosto de 2026.
https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4578318/nsa-and-others-release-report-on-active-threats-of-programmable-logic-controlle/

[88] Tenable. *Frequently asked questions about the active threat to Siemens S7 Series PLCs*. Agosto de
2026. https://www.tenable.com/blog/frequently-asked-questions-about-the-active-threat-to-siemens-s7-series-plcs

[89] SecurityAffairs. *NSA, CISA, FBI, DOE, and EPA Warn of Active AI-Assisted Attacks on Siemens S7
PLCs*. 19 de agosto de 2026.
https://securityaffairs.com/197566/ics-scada/nsa-cisa-fbi-doe-and-epa-warn-of-active-ai-assisted-attacks-on-siemens-s7-plcs.html

[90] computer-automation.de. *Kaspersky: Knapp jeder fünfte ICS-Computer von Cyberbedrohungen betroffen*
(cobertura independente do relatório Kaspersky ICS CERT Threat landscape for industrial automation
systems, Q3 2026). Dezembro de 2026.
https://www.computer-automation.de/safety-und-security/kaspersky-knapp-jeder-fuenfte-ics-computer-von-cyberbedrohungen-betroffen.htm

[91] Techora. *В III квартале промышленные киберугрозы выросли* (cobertura independente do mesmo
relatório). 1º de dezembro de 2026.
https://techora.ru/news/v-iii-kvartale-promyshlennye-kiberugrozy-vyrosli-2026-12-01
