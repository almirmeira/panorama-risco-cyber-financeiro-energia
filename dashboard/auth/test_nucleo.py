"""Testes do núcleo de autenticação. Rodar em dashboard/: python3 -m unittest discover -s auth -v"""

import json
import os
import stat
import tempfile
import unittest

from auth import nucleo as n

SEGREDO = b"s" * 32


def setUpModule():
    # Custo baixo só nos testes; o número de iterações viaja dentro do hash.
    n.ITERACOES = 1000


class Senha(unittest.TestCase):
    def test_hash_confere_e_recusa(self):
        h = n.gerar_hash("uma senha bem longa")
        self.assertTrue(n.conferir_senha("uma senha bem longa", h))
        self.assertFalse(n.conferir_senha("uma senha bem longX", h))

    def test_sal_diferente_a_cada_hash(self):
        self.assertNotEqual(n.gerar_hash("igual igual igual"), n.gerar_hash("igual igual igual"))

    def test_hash_malformado_nao_explode(self):
        for ruim in ("", "lixo", "pbkdf2_sha256$x$y$z", None):
            self.assertFalse(n.conferir_senha("qualquer coisa", ruim))

    def test_politica(self):
        self.assertIsNotNone(n.validar_nova_senha("curta", "ana"))
        self.assertIsNotNone(n.validar_nova_senha("ana-ana-ana-ana", "ana-ana-ana-ana"))
        self.assertIsNone(n.validar_nova_senha("doze caracteres ok", "ana"))

    def test_senha_temporaria_passa_na_politica(self):
        s = n.gerar_senha_temporaria()
        self.assertGreaterEqual(len(s), 16)
        self.assertIsNone(n.validar_nova_senha(s, "ana"))


class Token(unittest.TestCase):
    def test_ida_e_volta(self):
        t = n.emitir_token(SEGREDO, "ana", 3, agora=1000, duracao=60)
        self.assertEqual(n.ler_token(SEGREDO, t, agora=1030), {"u": "ana", "g": 3, "exp": 1060})

    def test_expirado(self):
        t = n.emitir_token(SEGREDO, "ana", 1, agora=1000, duracao=60)
        self.assertIsNone(n.ler_token(SEGREDO, t, agora=1061))

    def test_adulterado_ou_outro_segredo(self):
        t = n.emitir_token(SEGREDO, "ana", 1, agora=1000, duracao=60)
        corpo, assinatura = t.split(".")
        falso = n._b64(json.dumps({"u": "admin", "g": 1, "exp": 9999}).encode())
        for ruim in (f"{falso}.{assinatura}", t + "x", "", "a.b.c", "semponto"):
            self.assertIsNone(n.ler_token(SEGREDO, ruim, agora=1001), ruim)
        self.assertIsNone(n.ler_token(b"o" * 32, t, agora=1001))

    def test_csrf_depende_da_sessao(self):
        a = n.emitir_token(SEGREDO, "ana", 1, agora=1, duracao=60)
        b = n.emitir_token(SEGREDO, "bia", 1, agora=1, duracao=60)
        self.assertNotEqual(n.csrf_da_sessao(SEGREDO, a), n.csrf_da_sessao(SEGREDO, b))
        self.assertTrue(n.csrf_confere(SEGREDO, a, n.csrf_da_sessao(SEGREDO, a)))
        self.assertFalse(n.csrf_confere(SEGREDO, a, n.csrf_da_sessao(SEGREDO, b)))
        self.assertFalse(n.csrf_confere(SEGREDO, a, ""))


class Autorizacao(unittest.TestCase):
    def test_dados_ao_vivo_so_para_admin_e_consultor(self):
        self.assertTrue(n.autorizar("admin", "/data/threat-live.json?t=1"))
        self.assertTrue(n.autorizar("consultor", "/data/threat-live.json"))
        self.assertFalse(n.autorizar("visitante", "/data/threat-live.json"))
        self.assertFalse(n.autorizar("visitante", "/data"))
        self.assertFalse(n.autorizar("visitante", "/%64ata/threat-live.json"))

    def test_painel_para_todos(self):
        for p in n.PERFIS:
            self.assertTrue(n.autorizar(p, "/"))
            self.assertTrue(n.autorizar(p, "/assets/index-abc.js"))

    def test_perfil_desconhecido_nada(self):
        self.assertFalse(n.autorizar("root", "/"))

    def test_volta_so_aceita_caminho_interno(self):
        self.assertEqual(n.caminho_volta_seguro("/?aba=1"), "/?aba=1")
        for ruim in ("//evil.com", "/\\evil.com", "https://evil.com", "evil", "", None,
                     "/login", "/login?volta=/x", "/%2F%2Fevil.com", "/\r\nSet-Cookie:x"):
            self.assertEqual(n.caminho_volta_seguro(ruim), "/", ruim)


class Limitador(unittest.TestCase):
    def test_bloqueia_e_libera(self):
        lim = n.Limitador(maximo=3, janela=900, bloqueio=900)
        for _ in range(3):
            self.assertEqual(lim.bloqueado("u:ana", agora=100), 0)
            lim.registrar_falha("u:ana", agora=100)
        self.assertGreater(lim.bloqueado("u:ana", agora=100), 0)
        self.assertEqual(lim.bloqueado("u:bia", agora=100), 0)
        self.assertEqual(lim.bloqueado("u:ana", agora=100 + 901), 0)

    def test_falhas_antigas_saem_da_janela(self):
        lim = n.Limitador(maximo=2, janela=10, bloqueio=900)
        lim.registrar_falha("x", agora=0)
        lim.registrar_falha("x", agora=20)
        self.assertEqual(lim.bloqueado("x", agora=20), 0)

    def test_sucesso_limpa(self):
        lim = n.Limitador(maximo=2, janela=900, bloqueio=900)
        lim.registrar_falha("x", agora=0)
        lim.limpar("x")
        lim.registrar_falha("x", agora=1)
        self.assertEqual(lim.bloqueado("x", agora=1), 0)


class LimitadorAtomico(unittest.TestCase):
    def test_tentar_reserva_antes_de_conferir(self):
        lim = n.Limitador(maximo=3, janela=900, bloqueio=900)
        self.assertEqual([lim.tentar("x", agora=1) for _ in range(5)], [0, 0, 0, 901, 901])

    def test_sucesso_devolve_a_vaga(self):
        lim = n.Limitador(maximo=2, janela=900, bloqueio=900)
        lim.tentar("x", agora=1)
        lim.limpar("x")
        self.assertEqual(lim.tentar("x", agora=2), 0)


class TravaEntreProcessos(unittest.TestCase):
    def test_duas_instancias_nao_apagam_a_escrita_uma_da_outra(self):
        with tempfile.TemporaryDirectory() as d:
            a = n.Armazem(os.path.join(d, "u.json"))
            b = n.Armazem(os.path.join(d, "u.json"))
            a.criar("ana", "Ana", "consultor", "x" * 12)
            b.obter("ana")                       # b carrega o estado
            a.criar("bia", "Bia", "consultor", "x" * 12)
            b.encerrar_sessoes("ana")            # b precisa reler antes de gravar
            self.assertIsNotNone(n.Armazem(os.path.join(d, "u.json")).obter("bia"))
            self.assertTrue(os.path.exists(os.path.join(d, "u.json.lock")))


class ArmazemTeste(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dir = d.name
        self.a = n.Armazem(os.path.join(d.name, "usuarios.json"))

    def test_cria_e_persiste_com_permissao_restrita(self):
        self.a.criar("ana", "Ana", "consultor", "senha temporaria 123")
        u = n.Armazem(self.a.caminho).obter("ana")
        self.assertEqual((u["perfil"], u["ativo"], u["trocarSenha"]), ("consultor", True, True))
        with open(self.a.caminho) as fh:
            self.assertNotIn("senha temporaria 123", fh.read())
        self.assertEqual(stat.S_IMODE(os.stat(self.a.caminho).st_mode), 0o600)

    def test_valida_entrada(self):
        with self.assertRaises(n.ErroUsuario):
            self.a.criar("Ana Maria", "Ana", "consultor", "x" * 12)
        with self.assertRaises(n.ErroUsuario):
            self.a.criar("ana", "Ana", "root", "x" * 12)
        self.a.criar("ana", "Ana", "consultor", "x" * 12)
        with self.assertRaises(n.ErroUsuario):
            self.a.criar("ana", "Outra", "consultor", "x" * 12)

    def test_mudancas_incrementam_geracao(self):
        self.a.criar("adm", "Adm", "admin", "x" * 12)
        self.a.criar("ana", "Ana", "consultor", "x" * 12)
        g = self.a.obter("ana")["geracao"]
        self.a.definir_perfil("ana", "visitante")
        self.a.definir_senha("ana", "nova senha boa 1")
        self.a.definir_ativo("ana", False)
        self.a.encerrar_sessoes("ana")
        self.assertEqual(self.a.obter("ana")["geracao"], g + 4)
        self.assertFalse(self.a.obter("ana")["trocarSenha"])

    def test_protege_o_ultimo_admin(self):
        self.a.criar("adm", "Adm", "admin", "x" * 12)
        with self.assertRaises(n.ErroUsuario):
            self.a.definir_perfil("adm", "consultor")
        with self.assertRaises(n.ErroUsuario):
            self.a.definir_ativo("adm", False)
        self.a.criar("adm2", "Adm 2", "admin", "x" * 12)
        self.a.definir_ativo("adm", False)          # sobra o adm2
        with self.assertRaises(n.ErroUsuario):
            self.a.definir_perfil("adm2", "visitante")

    def test_rele_quando_outro_processo_grava(self):
        self.a.criar("ana", "Ana", "consultor", "x" * 12)
        outro = n.Armazem(self.a.caminho)
        outro.definir_perfil("ana", "visitante")
        os.utime(self.a.caminho, ns=(1, 10**18))     # garante mtime diferente
        self.assertEqual(self.a.obter("ana")["perfil"], "visitante")


class ResolverSessao(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.a = n.Armazem(os.path.join(d.name, "u.json"))
        self.a.criar("ana", "Ana", "consultor", "x" * 12)
        self.a.definir_senha("ana", "senha nova da ana")

    def token(self, **kw):
        u = self.a.obter("ana")
        return n.emitir_token(SEGREDO, "ana", kw.get("g", u["geracao"]), agora=100, duracao=60)

    def test_sessao_valida(self):
        s = n.resolver_sessao(SEGREDO, self.a, self.token(), agora=110)
        self.assertEqual((s["usuario"], s["perfil"], s["trocarSenha"]), ("ana", "consultor", False))

    def test_geracao_antiga_desativado_ou_apagado(self):
        t = self.token()
        self.a.encerrar_sessoes("ana")
        self.assertIsNone(n.resolver_sessao(SEGREDO, self.a, t, agora=110))
        t = self.token()
        self.a.definir_ativo("ana", False)
        self.assertIsNone(n.resolver_sessao(SEGREDO, self.a, t, agora=110))
        self.assertIsNone(n.resolver_sessao(SEGREDO, self.a, None, agora=110))

    def test_token_tecnico_vale_pouco_e_como_consultor(self):
        t = n.emitir_token_tecnico(SEGREDO, agora=100)
        s = n.resolver_sessao(SEGREDO, self.a, t, agora=150)
        self.assertEqual(s["perfil"], "consultor")
        self.assertIsNone(n.resolver_sessao(SEGREDO, self.a, t, agora=100 + 301))


if __name__ == "__main__":
    unittest.main()
