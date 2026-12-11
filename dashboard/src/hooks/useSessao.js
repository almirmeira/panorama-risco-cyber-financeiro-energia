import { createContext, useContext, useEffect, useState } from 'react'

/**
 * Sessão de quem está vendo o painel, lida de /api/sessao (serviço de login).
 *
 * Estados: 'carregando' | 'ok' (sessao preenchida) | 'ausente' (não há serviço
 * de login, como no `vite dev`). Se a sessão expirou com a página aberta, a
 * API responde 401 e mandamos a pessoa de volta para o login.
 */
export const SessaoContext = createContext({ estado: 'ausente', sessao: null })

export function useSessao() {
  return useContext(SessaoContext)
}

export function useCarregarSessao() {
  const [valor, setValor] = useState({ estado: 'carregando', sessao: null })

  useEffect(() => {
    let vivo = true
    fetch('/api/sessao', { cache: 'no-store', credentials: 'same-origin' })
      .then(async (resp) => {
        if (resp.status === 401) {
          window.location.assign(`/login?volta=${encodeURIComponent(window.location.pathname)}`)
          return
        }
        const tipo = resp.headers.get('content-type') || ''
        if (!resp.ok || !tipo.includes('application/json')) throw new Error(`HTTP ${resp.status}`)
        const sessao = await resp.json()
        if (vivo) setValor({ estado: 'ok', sessao })
      })
      .catch(() => {
        if (vivo) setValor({ estado: 'ausente', sessao: null })
      })
    return () => {
      vivo = false
    }
  }, [])

  return valor
}
