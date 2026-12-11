// node --test tests/*.test.mjs   (sem dependências)
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { abasDoPerfil, veDadosAoVivo, ABAS_OPERACIONAIS } from '../src/perfis.js'

const ABAS = ['ameacas-ao-vivo', 'brasil', 'extorsao', 'visao-geral', 'financeiro', 'fontes'].map((id) => ({ id }))

test('admin e consultor veem tudo', () => {
  for (const p of ['admin', 'consultor']) {
    assert.deepEqual(abasDoPerfil(ABAS, p), ABAS)
    assert.equal(veDadosAoVivo(p), true)
  }
})

test('visitante não vê a camada operacional, e a primeira aba vira a Visão Geral', () => {
  const abas = abasDoPerfil(ABAS, 'visitante')
  assert.equal(abas.some((a) => ABAS_OPERACIONAIS.includes(a.id)), false)
  assert.equal(abas[0].id, 'visao-geral')
  assert.equal(veDadosAoVivo('visitante'), false)
})

test('perfil desconhecido é tratado como o mais restrito', () => {
  assert.equal(veDadosAoVivo('root'), false)
  assert.equal(abasDoPerfil(ABAS, 'root').length, 3)
})

test('sem serviço de login (desenvolvimento), mostra tudo', () => {
  assert.deepEqual(abasDoPerfil(ABAS, null), ABAS)
})
