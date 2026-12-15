"""Planilha .xlsx mínima, só com biblioteca padrão: escrever (modelo do cadastro
em lote e credenciais geradas) e ler a primeira aba (planilha enviada pelo admin).

O serviço de login não tem dependências fora da stdlib, e a VM não precisa de
openpyxl para isto. O que este módulo NÃO prova sozinho: que o Excel abre o que
ele escreve. A prova vem de fora, em scripts/verificar-planilha.py (openpyxl lê
o arquivo e confere célula a célula) e de abrir o modelo no Excel.

Leitura defensiva: o arquivo vem do navegador. ZIP com teto de tamanho
descompactado por parte, XML sem DOCTYPE (sem entidades, sem XXE), número
máximo de linhas e colunas lidas.
"""

import io
import re
import xml.etree.ElementTree as ET
import zipfile
import zlib
from xml.sax.saxutils import escape

TIPO_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

_NS_MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_NS_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_NS_PKG = "http://schemas.openxmlformats.org/package/2006/relationships"

# Caracteres que o XML 1.0 não aceita (Excel recusa o arquivo inteiro).
_ILEGAIS_XML = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f￾￿]")


class ErroPlanilha(ValueError):
    """Mensagem que pode ir para a tela."""


# --------------------------------------------------------------------------
# Escrita
# --------------------------------------------------------------------------

def _texto(valor):
    return escape(_ILEGAIS_XML.sub("", str(valor)))


def _coluna(indice):
    """0 -> A, 25 -> Z, 26 -> AA."""
    letras = ""
    indice += 1
    while indice:
        indice, resto = divmod(indice - 1, 26)
        letras = chr(65 + resto) + letras
    return letras


# Estilos (índices de cellXfs): 0 normal, 1 cabeçalho, 2 texto (@), 3 texto com quebra.
ESTILO_NORMAL, ESTILO_CABECALHO, ESTILO_TEXTO, ESTILO_QUEBRA = 0, 1, 2, 3

_ESTILOS = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="{_NS_MAIN}">
<fonts count="3"><font><sz val="11"/><name val="Calibri"/><family val="2"/></font><font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/><family val="2"/></font><font><b/><sz val="13"/><name val="Calibri"/><family val="2"/></font></fonts>
<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF1898A5"/><bgColor indexed="64"/></patternFill></fill></fills>
<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="5"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="49" fontId="1" fillId="2" borderId="0" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1"/><xf numFmtId="49" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/><xf numFmtId="49" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1" applyAlignment="1"><alignment wrapText="1" vertical="top"/></xf><xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs>
<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
</styleSheet>"""
ESTILO_TITULO = 4


def _aba_xml(aba):
    """aba: {"linhas": [[valor | (valor, estilo)]], "larguras": [..],
    "estiloColuna": int|None, "congelar": bool}"""
    linhas = aba["linhas"]
    larguras = aba.get("larguras") or []
    estilo_coluna = aba.get("estiloColuna")
    partes = []
    if aba.get("congelar"):
        partes.append('<sheetViews><sheetView workbookViewId="0" tabSelected="{}">'
                      '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
                      '<selection pane="bottomLeft" activeCell="A2" sqref="A2"/></sheetView></sheetViews>'
                      .format(1 if aba.get("ativa") else 0))
    else:
        partes.append('<sheetViews><sheetView workbookViewId="0"{}/></sheetViews>'
                      .format(' tabSelected="1"' if aba.get("ativa") else ""))
    if larguras:
        cols = "".join(
            f'<col min="{i + 1}" max="{i + 1}" width="{w}" customWidth="1"'
            + (f' style="{estilo_coluna}"' if estilo_coluna is not None else "") + "/>"
            for i, w in enumerate(larguras))
        partes.append(f"<cols>{cols}</cols>")
    corpo = []
    for r, linha in enumerate(linhas, start=1):
        celulas = []
        for c, valor in enumerate(linha):
            estilo = None
            if isinstance(valor, tuple):
                valor, estilo = valor
            if valor is None or valor == "":
                continue
            s = f' s="{estilo}"' if estilo else ""
            celulas.append(f'<c r="{_coluna(c)}{r}" t="inlineStr"{s}>'
                           f'<is><t xml:space="preserve">{_texto(valor)}</t></is></c>')
        corpo.append(f'<row r="{r}">{"".join(celulas)}</row>')
    partes.append(f'<sheetData>{"".join(corpo)}</sheetData>')
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            f'<worksheet xmlns="{_NS_MAIN}" xmlns:r="{_NS_REL}">{"".join(partes)}</worksheet>')


def escrever_xlsx(abas):
    """abas: lista de (nome, aba) na ordem em que aparecem. Devolve bytes."""
    tipos = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/styles.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>']
    planilhas, rels = [], []
    for i, (nome, _) in enumerate(abas, start=1):
        tipos.append(f'<Override PartName="/xl/worksheets/sheet{i}.xml" '
                     'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>')
        planilhas.append(f'<sheet name="{_texto(nome[:31])}" sheetId="{i}" r:id="rId{i}"/>')
        rels.append(f'<Relationship Id="rId{i}" '
                    f'Type="{_NS_REL}/worksheet" Target="worksheets/sheet{i}.xml"/>')
    rels.append(f'<Relationship Id="rId{len(abas) + 1}" Type="{_NS_REL}/styles" Target="styles.xml"/>')
    tipos.append("</Types>")

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", "".join(tipos))
        z.writestr("_rels/.rels",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                   f'<Relationships xmlns="{_NS_PKG}">'
                   f'<Relationship Id="rId1" Type="{_NS_REL}/officeDocument" Target="xl/workbook.xml"/>'
                   '</Relationships>')
        z.writestr("xl/workbook.xml",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                   f'<workbook xmlns="{_NS_MAIN}" xmlns:r="{_NS_REL}">'
                   '<bookViews><workbookView activeTab="0"/></bookViews>'
                   f'<sheets>{"".join(planilhas)}</sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                   f'<Relationships xmlns="{_NS_PKG}">{"".join(rels)}</Relationships>')
        z.writestr("xl/styles.xml", _ESTILOS)
        for i, (_, aba) in enumerate(abas, start=1):
            z.writestr(f"xl/worksheets/sheet{i}.xml", _aba_xml({**aba, "ativa": i == 1}))
    return buf.getvalue()


# --------------------------------------------------------------------------
# Leitura
# --------------------------------------------------------------------------

PARTE_MAXIMA = 2 * 1024 * 1024      # descompactado, por parte do pacote
MAX_LINHAS_LIDAS = 1000
MAX_COLUNAS_LIDAS = 20
# A árvore inteira vai para a memória: sem teto, 32 KB compactados de XML
# aninhado viravam 720 MB de RSS (revisão de 2026-12-15).
MAX_PROFUNDIDADE = 32
MAX_ELEMENTOS = 200_000


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def _ler_parte(z, nome):
    try:
        info = z.getinfo(nome)
    except KeyError:
        return None
    if info.file_size > PARTE_MAXIMA:
        raise ErroPlanilha("Planilha grande demais.")
    with z.open(info) as fh:
        dados = fh.read(PARTE_MAXIMA + 1)
    if len(dados) > PARTE_MAXIMA:
        raise ErroPlanilha("Planilha grande demais.")
    return dados


_DECLARACAO = re.compile(r'^\s*<\?xml[^>]*encoding\s*=\s*["\']([^"\']+)', re.I)


def _xml(dados):
    """XML de uma parte do pacote -> árvore, com defesas:
    - só UTF-8 (o Excel grava assim): o filtro abaixo não é burlado por UTF-16
      nem por codificação que o expat não conheça;
    - sem DOCTYPE/ENTITY em lugar nenhum: fecha XXE e "billion laughs" mesmo
      se o expat da máquina for antigo;
    - profundidade e número de elementos com teto, medidos durante a leitura."""
    try:
        texto = dados.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ErroPlanilha("Arquivo .xlsx inválido.") from None
    maiusculo = texto.upper()
    declarada = _DECLARACAO.match(texto)
    if ("<!DOCTYPE" in maiusculo or "<!ENTITY" in maiusculo
            or (declarada and declarada.group(1).lower().replace("_", "-") not in ("utf-8", "utf8"))):
        raise ErroPlanilha("Arquivo .xlsx inválido.")
    leitor = ET.XMLPullParser(events=("start", "end"))
    profundidade = elementos = 0
    raiz = None
    try:
        for i in range(0, len(dados), 65536):
            leitor.feed(dados[i:i + 65536])
            for evento, elemento in leitor.read_events():
                if evento == "start":
                    if raiz is None:
                        raiz = elemento
                    profundidade += 1
                    elementos += 1
                    if profundidade > MAX_PROFUNDIDADE or elementos > MAX_ELEMENTOS:
                        raise ErroPlanilha("Planilha grande ou complexa demais.")
                else:
                    profundidade -= 1
        leitor.close()
        for _ in leitor.read_events():
            pass
    except ET.ParseError:
        raise ErroPlanilha("Arquivo .xlsx inválido ou corrompido.") from None
    if raiz is None:
        raise ErroPlanilha("Arquivo .xlsx inválido.")
    return raiz


def _resolver(base, alvo):
    """Target de um .rels relativo a xl/ (ou absoluto a partir da raiz)."""
    if alvo.startswith("/"):
        return alvo.lstrip("/")
    partes = base.split("/")[:-1]
    for p in alvo.split("/"):
        if p == "..":
            if partes:
                partes.pop()
        elif p and p != ".":
            partes.append(p)
    return "/".join(partes)


def _indice_coluna(ref):
    letras = re.match(r"[A-Za-z]+", ref or "")
    if not letras:
        return None
    n = 0
    for ch in letras.group(0).upper():
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def _numero_como_texto(v):
    try:
        f = float(v)
    except ValueError:
        return v
    if f.is_integer() and abs(f) < 1e15:
        return str(int(f))
    return v


def ler_primeira_aba(dados):
    """Bytes de um .xlsx -> lista de linhas [(numero_da_linha, [texto, ...])].

    Só texto: número vira texto ("123" e não "123.0"), fórmula vale pelo valor
    guardado, booleano e erro viram texto cru. Linhas vazias são omitidas.
    Qualquer defeito do arquivo vira ErroPlanilha (mensagem para a tela)."""
    try:
        return _ler_primeira_aba(dados)
    except ErroPlanilha:
        raise
    except (zipfile.BadZipFile, zlib.error, RuntimeError, NotImplementedError, LookupError,
            EOFError, OSError, ValueError, KeyError, IndexError, TypeError):
        # CRC errado, deflate corrompido, ZIP cifrado, compressão desconhecida...
        raise ErroPlanilha("Arquivo .xlsx inválido ou corrompido.") from None


def _ler_primeira_aba(dados):
    try:
        z = zipfile.ZipFile(io.BytesIO(dados))
    except (zipfile.BadZipFile, ValueError):
        raise ErroPlanilha("O arquivo não é uma planilha .xlsx (salve como “Pasta de Trabalho do Excel”).") from None
    with z:
        if len(z.infolist()) > 500:
            raise ErroPlanilha("Arquivo .xlsx inválido.")
        workbook = _ler_parte(z, "xl/workbook.xml")
        if workbook is None:
            raise ErroPlanilha("O arquivo não é uma planilha .xlsx (salve como “Pasta de Trabalho do Excel”).")
        wb = _xml(workbook)
        primeira = next((e for e in wb.iter() if _local(e.tag) == "sheet"), None)
        if primeira is None:
            raise ErroPlanilha("A planilha não tem nenhuma aba.")
        rid = primeira.get(f"{{{_NS_REL}}}id") or next(
            (v for k, v in primeira.attrib.items() if _local(k) == "id"), None)

        alvo_aba, alvo_textos = None, None
        rels = _ler_parte(z, "xl/_rels/workbook.xml.rels")
        if rels is not None:
            for r in _xml(rels).iter():
                if _local(r.tag) != "Relationship":
                    continue
                tipo = r.get("Type", "")
                if r.get("Id") == rid:
                    alvo_aba = _resolver("xl/workbook.xml", r.get("Target", ""))
                elif tipo.endswith("/sharedStrings"):
                    alvo_textos = _resolver("xl/workbook.xml", r.get("Target", ""))
        alvo_aba = alvo_aba or "xl/worksheets/sheet1.xml"
        alvo_textos = alvo_textos or "xl/sharedStrings.xml"

        compartilhados = []
        bruto = _ler_parte(z, alvo_textos)
        if bruto is not None:
            for si in _xml(bruto):
                if _local(si.tag) != "si":
                    continue
                # Texto com formatação mista vem em vários <r><t>; a fonética (<rPh>) não conta.
                pedacos = []
                for e in si.iter():
                    if _local(e.tag) == "rPh":
                        break
                    if _local(e.tag) == "t":
                        pedacos.append(e.text or "")
                compartilhados.append("".join(pedacos))

        bruto = _ler_parte(z, alvo_aba)
        if bruto is None:
            raise ErroPlanilha("Arquivo .xlsx inválido: a primeira aba não foi encontrada.")
        aba = _xml(bruto)

    linhas = []
    proxima_linha = 1
    for row in aba.iter():
        if _local(row.tag) != "row":
            continue
        try:
            numero = int(row.get("r")) if row.get("r") else proxima_linha
        except ValueError:
            numero = proxima_linha
        proxima_linha = numero + 1
        if len(linhas) >= MAX_LINHAS_LIDAS:
            break
        valores = {}
        proxima_coluna = 0
        for c in row:
            if _local(c.tag) != "c":
                continue
            col = _indice_coluna(c.get("r"))
            col = proxima_coluna if col is None else col
            proxima_coluna = col + 1
            if col >= MAX_COLUNAS_LIDAS:
                continue
            tipo = c.get("t", "n")
            texto = None
            if tipo == "inlineStr":
                texto = "".join(e.text or "" for e in c.iter() if _local(e.tag) == "t")
            else:
                v = next((e.text for e in c if _local(e.tag) == "v"), None)
                if v is None:
                    continue
                if tipo == "s":
                    try:
                        texto = compartilhados[int(v)]
                    except (ValueError, IndexError):
                        raise ErroPlanilha("Arquivo .xlsx inválido ou corrompido.") from None
                elif tipo == "n":
                    texto = _numero_como_texto(v)
                else:
                    texto = v
            valores[col] = texto
        if any((t or "").strip() for t in valores.values()):
            largura = max(valores) + 1
            linhas.append((numero, [valores.get(i, "") or "" for i in range(largura)]))
    return linhas
