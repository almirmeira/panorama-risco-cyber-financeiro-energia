"""Lote de visitantes e planilha .xlsx (stdlib). Rodar em dashboard/:
python3 -m unittest discover -s auth -t . -v

O que esta suíte NÃO prova: que o Excel abre o que escrevemos. Essa prova é
externa, em scripts/verificar-planilha.py (openpyxl), que também gera o
testdata/preenchido-openpyxl.xlsx lido aqui; testdata/preenchido-excel.xlsx foi
salvo pelo próprio Excel a partir do modelo (o modelo e as credenciais abriram
no Excel, via COM, sem pedido de reparo, em 2026-12-15)."""

import io
import os
import tempfile
import time
import unittest
import zipfile

from auth import lote
from auth import nucleo as n
from auth import planilha

AQUI = os.path.dirname(os.path.abspath(__file__))


def setUpModule():
    n.ITERACOES = 1000


def xlsx(linhas):
    """Planilha com a primeira aba = linhas (usa o nosso escritor)."""
    return planilha.escrever_xlsx([("Visitantes", {"linhas": linhas})])


CAB = list(lote.CABECALHOS)


class Planilha(unittest.TestCase):
    def test_ida_e_volta(self):
        dados = xlsx([CAB, ["ana", "Ana Lima", "ana@x.com"], [], ["bia", "Bia <&>", ""]])
        self.assertEqual(planilha.ler_primeira_aba(dados), [
            (1, CAB), (2, ["ana", "Ana Lima", "ana@x.com"]), (4, ["bia", "Bia <&>"])])

    def test_le_o_que_o_openpyxl_grava(self):
        with open(os.path.join(AQUI, "testdata", "preenchido-openpyxl.xlsx"), "rb") as fh:
            contas, erros = lote.analisar(fh.read(), [])
        self.assertEqual(erros, [])
        self.assertEqual([c["usuario"] for c in contas], ["maria.silva", "12345", "joao"])

    def test_le_o_que_o_excel_grava(self):
        # Modelo aberto, preenchido e salvo pelo Excel (COM, 2026-12-15). Zeros à
        # esquerda sobrevivem porque o modelo formata a coluna como Texto.
        with open(os.path.join(AQUI, "testdata", "preenchido-excel.xlsx"), "rb") as fh:
            contas, erros = lote.analisar(fh.read(), [])
        self.assertEqual(erros, [])
        self.assertEqual([(c["usuario"], c["email"]) for c in contas],
                         [("maria.silva", "maria@empresa.com.br"), ("00123", "")])

    def test_caracteres_ilegais_no_xml_nao_quebram_o_arquivo(self):
        dados = xlsx([["a\x00b\x1fc"]])
        self.assertEqual(planilha.ler_primeira_aba(dados), [(1, ["abc"])])

    def test_nao_e_xlsx(self):
        for dados in (b"nome;email\nana;a@x", b"PK\x03\x04lixo", b""):
            with self.assertRaises(planilha.ErroPlanilha):
                planilha.ler_primeira_aba(dados)

    def test_recusa_doctype_e_entidades(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("xl/workbook.xml", '<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "aaaa">]>'
                                          '<workbook><sheets><sheet name="a"/></sheets></workbook>')
        with self.assertRaises(planilha.ErroPlanilha):
            planilha.ler_primeira_aba(buf.getvalue())

    def test_parte_gigante_recusada(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("xl/workbook.xml", b" " * (planilha.PARTE_MAXIMA + 10))   # zip-bomb pequena
        self.assertLess(len(buf.getvalue()), 100_000)
        with self.assertRaises(planilha.ErroPlanilha):
            planilha.ler_primeira_aba(buf.getvalue())


def pacote(partes, metodo=zipfile.ZIP_DEFLATED):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", metodo) as z:
        for nome, dados in partes.items():
            z.writestr(nome, dados)
    return buf.getvalue()


_WB = (b'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
       b'<sheets><sheet name="a"/></sheets></workbook>')


class PlanilhaHostil(unittest.TestCase):
    """Achados da revisão adversarial de 2026-12-15: todo defeito vira ErroPlanilha, rápido."""

    def test_aninhamento_profundo_para_cedo(self):
        profundo = b"<a>" * 500_000 + b"</a>" * 500_000
        dados = pacote({"xl/workbook.xml": _WB, "xl/worksheets/sheet1.xml": profundo})
        self.assertLess(len(dados), 20_000)
        t = time.time()
        with self.assertRaises(planilha.ErroPlanilha):
            planilha.ler_primeira_aba(dados)
        self.assertLess(time.time() - t, 2)

    def test_muitos_elementos(self):
        largo = b"<a>" + b"<b/>" * (planilha.MAX_ELEMENTOS + 10) + b"</a>"
        with self.assertRaises(planilha.ErroPlanilha):
            planilha.ler_primeira_aba(pacote({"xl/workbook.xml": _WB, "xl/worksheets/sheet1.xml": largo}))

    def test_entidade_em_utf16_e_doctype_tardio(self):
        utf16 = '<?xml version="1.0" encoding="UTF-16"?><!DOCTYPE a [<!ENTITY x "y">]><a>&x;</a>'.encode("utf-16")
        tardio = b"<?xml version='1.0'?><!--" + b"x" * 5000 + b'--><!DOCTYPE a [<!ENTITY x "y">]><a/>'
        estranho = b'<?xml version="1.0" encoding="x-foo"?><a/>'
        for xml in (utf16, tardio, estranho):
            with self.assertRaises(planilha.ErroPlanilha):
                planilha.ler_primeira_aba(pacote({"xl/workbook.xml": xml}))

    def test_zip_corrompido(self):
        bom = pacote({"xl/workbook.xml": _WB * 50})
        meio = len(bom) // 3
        estragado = bom[:meio] + bytes(b ^ 0xFF for b in bom[meio:meio + 40]) + bom[meio + 40:]
        guardado = pacote({"xl/workbook.xml": _WB}, zipfile.ZIP_STORED)
        crc = guardado.replace(b"<sheets>", b"<sheetz>", 1)            # CRC não confere
        for dados in (estragado, crc):
            with self.assertRaises(planilha.ErroPlanilha):
                planilha.ler_primeira_aba(dados)


class Analisar(unittest.TestCase):
    def test_modelo_vazio(self):
        contas, erros = lote.analisar(lote.modelo(), [])
        self.assertEqual(contas, [])
        self.assertIn("nenhuma pessoa", erros[0])

    def test_normaliza(self):
        contas, erros = lote.analisar(xlsx([CAB, ["  Ana.Lima ", "  Ana   Lima ", " ANA@X.COM "]]), [])
        self.assertEqual(erros, [])
        self.assertEqual(contas, [{"linha": 2, "usuario": "ana.lima", "nome": "Ana Lima", "email": "ana@x.com"}])

    def test_cabecalho_sem_acento_e_em_outra_linha(self):
        dados = xlsx([["Lista do evento"], ["EMAIL", "usuario", "Nome"], ["a@x.com", "ana", "Ana"]])
        contas, erros = lote.analisar(dados, [])
        self.assertEqual((erros, contas[0]["linha"]), ([], 3))

    def test_sem_cabecalho(self):
        self.assertIn("cabeçalho", lote.analisar(xlsx([["ana", "Ana"]]), [])[1][0])

    def test_problemas_por_linha(self):
        existentes = [{"usuario": "con", "email": "con@x.com"}]
        dados = xlsx([CAB,
                      ["ok1", "Ok Um", ""],
                      ["", "Sem Usuário", ""],
                      ["Maria Silva", "Espaço", ""],
                      ["con", "Já existe", ""],
                      ["ok1", "Repetido", ""],
                      ["sem.nome", "", ""],
                      ["e1", "E-mail ruim", "nao-e-email"],
                      ["e2", "E-mail de outro", "CON@x.com"],
                      ["e3", "E-mail ok", "e@x.com"],
                      ["e4", "E-mail repetido", "e@x.com"]])
        contas, erros = lote.analisar(dados, existentes)
        self.assertEqual(len(erros), 8, erros)
        texto = "\n".join(erros)
        for esperado in ("Linha 3: falta o usuário", "Linha 4: usuário “maria silva” inválido",
                         "Linha 5: o usuário “con” já existe", "Linha 6: o usuário “ok1” se repete (linha 2)",
                         "Linha 7: falta o nome completo", "Linha 8: e-mail “nao-e-email” inválido",
                         "Linha 9: o e-mail “con@x.com” já está cadastrado para “con”",
                         "Linha 11: o e-mail “e@x.com” se repete (linha 10)"):
            self.assertIn(esperado, texto)

    def test_limite_de_linhas(self):
        linhas = [CAB] + [[f"u{i}", f"Pessoa {i}"] for i in range(lote.MAX_LINHAS + 1)]
        contas, erros = lote.analisar(xlsx(linhas), [])
        self.assertEqual(contas, [])
        self.assertIn(f"limite é {lote.MAX_LINHAS}", erros[0])


class CriarVarios(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.arm = n.Armazem(os.path.join(d.name, "usuarios.json"))
        self.arm.criar("adm", "Admin", "admin", "senha do admin 1", trocar_senha=False)

    def test_cria_todos_como_visitante_em_paralelo(self):
        contas = [{"usuario": f"v{i}", "nome": f"V {i}", "email": f"v{i}@x.com", "senha": f"senha temporaria {i}"}
                  for i in range(6)]
        self.arm.criar_varios(contas, "visitante", paralelos=2)
        for i in range(6):
            u = self.arm.obter(f"v{i}")
            self.assertEqual((u["perfil"], u["trocarSenha"], u["email"]), ("visitante", True, f"v{i}@x.com"))
            self.assertTrue(n.conferir_senha(f"senha temporaria {i}", u["hash"]))

    def test_tudo_ou_nada(self):
        contas = [{"usuario": "novo", "nome": "Novo", "senha": "x" * 12},
                  {"usuario": "adm", "nome": "Colide", "senha": "x" * 12}]
        with self.assertRaises(n.ErroUsuario):
            self.arm.criar_varios(contas, "visitante")
        self.assertIsNone(self.arm.obter("novo"))
        self.assertEqual(self.arm.obter("adm")["perfil"], "admin")

    def test_email_unico_tambem_sob_a_trava(self):
        self.arm.criar("ana", "Ana", "visitante", "x" * 12, email="ana@x.com")
        with self.assertRaises(n.ErroUsuario):
            self.arm.criar("ana2", "Ana 2", "visitante", "x" * 12, email="ANA@x.com")
        with self.assertRaises(n.ErroUsuario):
            self.arm.criar_varios([{"usuario": "b1", "nome": "B", "email": "b@x.com", "senha": "x" * 12},
                                   {"usuario": "b2", "nome": "B", "email": "b@x.com", "senha": "x" * 12}],
                                  "visitante")
        self.assertIsNone(self.arm.obter("ana2"))
        self.assertIsNone(self.arm.obter("b1"))

    def test_nome_sem_controle_nem_invisiveis(self):
        self.assertEqual(n.limpar_nome("ad\u202emin\u200b\x85 Silva\x00"), "admin Silva")

    def test_email_invalido_no_individual(self):
        with self.assertRaises(n.ErroUsuario):
            self.arm.criar("ana", "Ana", "visitante", "x" * 12, email="ana@")


class Credenciais(unittest.TestCase):
    def test_conteudo(self):
        dados = lote.credenciais([{"usuario": "ana", "nome": "Ana", "email": "", "senha": "abcde-fghij"}])
        linhas = planilha.ler_primeira_aba(dados)
        self.assertEqual(linhas[1], (2, ["ana", "Ana", "", "abcde-fghij", lote.ENDERECO_PAINEL]))


if __name__ == "__main__":
    unittest.main()
