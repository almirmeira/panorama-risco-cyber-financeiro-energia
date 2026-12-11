// Config só do teste de tela (tests/tela-por-perfil.jsx). Empacota as
// dependências no bundle SSR: o echarts-for-react é CommonJS e, importado
// direto pelo node, chega como objeto em vez de componente.
import { defineConfig, mergeConfig } from 'vite'
import base from '../vite.config.js'

export default mergeConfig(base, defineConfig({ ssr: { noExternal: true } }))
