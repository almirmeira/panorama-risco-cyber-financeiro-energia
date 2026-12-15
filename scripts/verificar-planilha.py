"""Prova EXTERNA do .xlsx escrito à mão em dashboard/auth/planilha.py.

A suíte do auth (stdlib) não prova que outro programa abre o que escrevemos,
nem que lemos o que outro programa escreve. Aqui o openpyxl faz os dois papéis:
1. lê o modelo e a planilha de credenciais gerados e confere célula a célula;
2. escreve planilhas como o Excel grava (textos compartilhados, números,
   linhas vazias, colunas fora de ordem) e o nosso leitor tem de devolver o mesmo.

Uso (fora da VM, onde há openpyxl):  python3 scripts/verificar-planilha.py
Com --regravar (ou se faltar), grava dashboard/auth/testdata/preenchido-openpyxl.xlsx, usado na suíte.
"""
import io
import os
import sys

import openpyxl

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "dashboard"))
from auth import lote, planilha  # noqa: E402

falhas = []


def confere(cond, msg):
    print(("ok   " if cond else "FALHA ") + msg)
    if not cond:
        falhas.append(msg)


# 1. O que escrevemos, o openpyxl lê ---------------------------------------
wb = openpyxl.load_workbook(io.BytesIO(lote.modelo()))
confere(wb.sheetnames == ["Visitantes", "Instruções"], f"abas do modelo: {wb.sheetnames}")
ws = wb["Visitantes"]
confere([c.value for c in ws[1]] == list(lote.CABECALHOS), f"cabeçalho: {[c.value for c in ws[1]]}")
confere(ws.max_row == 1, "modelo sem linhas de exemplo")
confere(ws.freeze_panes == "A2", f"cabeçalho congelado: {ws.freeze_panes}")
confere(ws.column_dimensions["A"].number_format == "@" or ws["A1"].number_format == "@",
        "coluna como texto (@)")
confere(ws["A1"].font.b, "cabeçalho em negrito")
instr = [r[0].value for r in wb["Instruções"].iter_rows() if r[0].value]
confere(any("Visitante" in t for t in instr), "instruções citam o perfil Visitante")

contas = [{"usuario": "ana", "nome": "Ana <&> \"Ç\"", "email": "ana@x.com.br", "senha": "abcde-fghij"},
          {"usuario": "bia", "nome": "=1+1", "email": "", "senha": "kmnpq-rstuv"}]
wb = openpyxl.load_workbook(io.BytesIO(lote.credenciais(contas)))
linhas = [[c.value for c in r] for r in wb["Credenciais"].iter_rows()]
confere(linhas[1][:4] == ["ana", "Ana <&> \"Ç\"", "ana@x.com.br", "abcde-fghij"], f"credenciais linha 2: {linhas[1]}")
confere(linhas[2][1] == "=1+1" and wb["Credenciais"]["B3"].data_type == "s",
        "texto que começa com = fica texto, não fórmula")

# 2. O que o openpyxl escreve, nós lemos -----------------------------------
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Visitantes"
ws.append(["E-mail", "Usuário", "Nome completo"])            # ordem trocada de propósito
ws.append(["Maria@Empresa.com.br", " Maria.Silva ", "Maria  Silva"])
ws.append([None, None, None])                                # linha vazia no meio
ws.append(["", 12345, "Número como usuário"])
ws["C5"] = "Ação Ünica"
ws["B5"] = "joao"
wb.create_sheet("Outra").append(["não deve ser lida"])
buf = io.BytesIO()
wb.save(buf)
dados = buf.getvalue()
destino = os.path.join(RAIZ, "dashboard", "auth", "testdata", "preenchido-openpyxl.xlsx")
if "--regravar" in sys.argv or not os.path.exists(destino):    # o openpyxl grava data: evita ruído no git
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "wb") as fh:
        fh.write(dados)

lidas = planilha.ler_primeira_aba(dados)
confere(lidas[0] == (1, ["E-mail", "Usuário", "Nome completo"]), f"cabeçalho lido: {lidas[0]}")
confere(lidas[2] == (4, ["", "12345", "Número como usuário"]), f"número vira texto sem .0: {lidas[2]}")
confere(len(lidas) == 4 and lidas[3][0] == 5, f"linha vazia omitida, numeração do Excel mantida: {[l[0] for l in lidas]}")
contas, erros = lote.analisar(dados, [])
confere(not erros, f"sem erros: {erros}")
confere([(c["usuario"], c["nome"], c["email"]) for c in contas] ==
        [("maria.silva", "Maria Silva", "maria@empresa.com.br"), ("12345", "Número como usuário", ""),
         ("joao", "Ação Ünica", "")], f"contas: {contas}")

print("\n" + ("TUDO OK" if not falhas else f"{len(falhas)} FALHA(S)"))
sys.exit(1 if falhas else 0)
