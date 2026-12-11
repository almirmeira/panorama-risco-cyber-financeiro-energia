#!/usr/bin/env python3
"""Testes da coleta autenticada do ThreatFox. Rodar: python3 -m unittest -v (nesta pasta)."""

import io
import json
import os
import tempfile
import unittest
import urllib.error
from datetime import datetime, timedelta, timezone
from unittest import mock

import ingest_threat_intel as ing


def ioc(id_, dias_atras, **extra):
    quando = datetime.now(timezone.utc) - timedelta(days=dias_atras)
    return {"id": str(id_), "ioc": f"mau{id_}.example", "ioc_type": "domain",
            "threat_type": "botnet_cc", "malware": "win.grandoreiro",
            "malware_printable": "Grandoreiro", "confidence_level": 100,
            "first_seen": quando.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "tags": ["banker", "br"], **extra}


class ThreatFox(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cache = os.path.join(tmp.name, "tf.json")

    def coletar(self, corpo, chave="k-secreta", dias=14):
        self.pedidos = []

        def abrir(req, timeout=None):
            self.pedidos.append(req)
            if isinstance(corpo, Exception):
                raise corpo
            return io.BytesIO(json.dumps(corpo).encode())

        with mock.patch.object(ing.urllib.request, "urlopen", abrir):
            return ing.coletar_threatfox(dias, chave, self.cache)

    def http(self, codigo):
        return urllib.error.HTTPError(ing.THREATFOX_URL, codigo, "x", {}, None)

    def test_chave_vai_no_cabecalho_e_nunca_na_url(self):
        self.coletar({"query_status": "ok", "data": [ioc(1, 1)]})
        req = self.pedidos[0]
        self.assertEqual(req.get_header("Auth-key"), "k-secreta")
        self.assertNotIn("k-secreta", req.full_url)
        self.assertEqual(json.loads(req.data), {"query": "get_iocs", "days": 7})

    def test_traduz_os_campos_da_api(self):
        r = self.coletar({"query_status": "ok", "data": [ioc(1, 1)]})[0]
        self.assertEqual(r["valor"], "mau1.example")
        self.assertEqual(r["familiaBruta"], "Grandoreiro")
        self.assertEqual(r["tags"], ["banker", "br"])
        self.assertEqual(r["fonte"], "ThreatFox (abuse.ch)")

    def test_tags_nulas(self):
        r = self.coletar({"query_status": "ok", "data": [ioc(1, 1, tags=None)]})
        self.assertEqual(r[0]["tags"], [])

    def test_sem_chave_nem_tenta(self):
        with self.assertRaisesRegex(RuntimeError, "chave"):
            self.coletar({"query_status": "ok", "data": []}, chave="")
        self.assertEqual(self.pedidos, [])

    def test_chave_recusada_tem_mensagem_clara(self):
        for codigo in (401, 403):
            with self.assertRaisesRegex(RuntimeError, "recusou a chave"):
                self.coletar(self.http(codigo))

    def test_outro_erro_http_passa_adiante(self):
        with self.assertRaises(urllib.error.HTTPError):
            self.coletar(self.http(503))

    def test_erro_com_http_200_nao_vira_zero_indicadores(self):
        for corpo in ({"query_status": "unknown_auth_key"}, {"query_status": "ok"}, ["x"]):
            with self.assertRaises(RuntimeError):
                self.coletar(corpo)

    def test_sem_resultado_e_legitimo(self):
        self.assertEqual(self.coletar({"query_status": "no_result"}), [])

    def test_a_memoria_completa_os_14_dias(self):
        # 10 dias atrás a API ainda entregava o item; hoje ela só cobre 7.
        self.coletar({"query_status": "ok", "data": [ioc(1, 10), ioc(2, 20)]})
        r = self.coletar({"query_status": "ok", "data": [ioc(3, 1)]})
        self.assertEqual({i["valor"] for i in r}, {"mau1.example", "mau3.example"})

    def test_a_memoria_nao_disfarca_fonte_fora_do_ar(self):
        self.coletar({"query_status": "ok", "data": [ioc(1, 1)]})
        with self.assertRaises(urllib.error.HTTPError):
            self.coletar(self.http(503))

    def test_memoria_corrompida_nao_derruba_a_coleta(self):
        with open(self.cache, "w") as fh:
            fh.write("[lixo")
        self.assertEqual(len(self.coletar({"query_status": "ok", "data": [ioc(1, 1)]})), 1)


if __name__ == "__main__":
    unittest.main()
