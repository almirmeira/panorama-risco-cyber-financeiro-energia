/**
 * Perfis de acesso do painel — regras puras, sem React, para testar com node.
 *
 * Quem impõe as regras é o servidor (nginx + serviço de login em dashboard/auth/):
 * o visitante recebe 403 em /data/. Aqui só se esconde da interface o que o
 * perfil não pode abrir, para ele não dar de cara com abas quebradas.
 */

// Camada operacional: indicadores de ataque e empresas brasileiras nomeadas
// como vítimas reivindicadas. O visitante vê só a síntese estratégica.
export const ABAS_OPERACIONAIS = ['ameacas-ao-vivo', 'brasil', 'extorsao']

const PERFIS_COMPLETOS = ['admin', 'consultor']

/**
 * `perfil` null = não há serviço de login respondendo (desenvolvimento local,
 * `vite dev`): mostra tudo. Perfil desconhecido é tratado como o mais restrito.
 */
export function veDadosAoVivo(perfil) {
  return perfil == null || PERFIS_COMPLETOS.includes(perfil)
}

export function abasDoPerfil(abas, perfil) {
  return veDadosAoVivo(perfil) ? abas : abas.filter((aba) => !ABAS_OPERACIONAIS.includes(aba.id))
}
