// Monta o painel de verdade (renderToString) para cada perfil.
// Rodar: vite build -c tests/vite.ssr.config.js --ssr tests/tela-por-perfil.jsx --outDir node_modules/.cache/ssr-teste && node node_modules/.cache/ssr-teste/tela-por-perfil.js
import assert from 'node:assert/strict'
import { renderToString } from 'react-dom/server'
import { Painel } from '../src/App.jsx'
import { SessaoContext } from '../src/hooks/useSessao.js'

function montar(sessao) {
  return renderToString(
    <SessaoContext.Provider value={{ estado: sessao ? 'ok' : 'ausente', sessao }}>
      <Painel sessao={sessao} />
    </SessaoContext.Provider>,
  )
}
const sessao = (perfil, rotuloPerfil) => ({ usuario: perfil, nome: `Pessoa ${perfil}`, perfil, rotuloPerfil, csrf: 'tok123' })
const OPERACIONAIS = ['Ameaças ao Vivo', 'Extorsão &amp; Exploração', '>Brasil<']

const vis = montar(sessao('visitante', 'Visitante'))
for (const r of OPERACIONAIS) assert.ok(!vis.includes(r), `visitante não deveria ver ${r}`)
assert.ok(vis.includes('Visão Geral') && vis.includes('Fontes &amp; Método'))
assert.ok(!vis.includes('Ameaças ao vivo:'), 'visitante não deveria ver a pílula ao vivo')
assert.ok(!vis.includes('href="/admin"'))
assert.ok(vis.includes('name="csrf" value="tok123"') && vis.includes('action="/sair"'))

const con = montar(sessao('consultor', 'Consultor'))
for (const r of OPERACIONAIS) assert.ok(con.includes(r), `consultor deveria ver ${r}`)
assert.ok(con.includes('Ameaças ao vivo:') && !con.includes('href="/admin"'))

const adm = montar(sessao('admin', 'Administrador'))
assert.ok(adm.includes('href="/admin"') && adm.includes('Pessoa admin'))

const dev = montar(null)
for (const r of OPERACIONAIS) assert.ok(dev.includes(r))
assert.ok(!dev.includes('action="/sair"'))

for (const tela of [vis, con, adm, dev]) assert.ok(tela.includes('marca/cecyber-claro.png') && tela.includes('alt="CECyber"'), 'logo da CECyber no cabeçalho')

console.log('ok: telas de visitante, consultor, admin e desenvolvimento conferidas')
