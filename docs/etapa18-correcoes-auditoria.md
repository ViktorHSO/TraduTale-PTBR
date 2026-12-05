# Etapa 18 — Correções da auditoria independente da v4

**Estado:** híbrida v5 construída e validada, **não instalada**. Aguarda reauditoria, autorização e teste no jogo. É candidata à 1.1.

- **Base:** híbrida v4 (Etapa 17), instalada.
- **Decisões:** `etapa18-decisoes.json`, 170 registros (LocalText 167, RoleLogLocal 3). Cada `motivo` cita o achado (A01–A65), a recorrência ou o inconclusivo que justifica a mudança.
- **Matriz dos 65 achados:** `etapa18-matriz-resolucao.md`.

## Método
- **Sem aceite automático.** Nenhuma proposta da auditoria foi aceita sem checagem. Cada achado foi conferido no chinês, no inglês oficial, nas tabelas relacionadas e no glossário.
- **Divergências.** Quando a proposta divergia da evidência, adotou-se outra solução (registrada na matriz) ou o achado foi rejeitado.
- **Recorrências.** Os padrões foram procurados no resto da tabela. Só se corrigiu o que o chinês confirma no próprio registro.

## Resultado dos 65 achados
| Estado | Nº | Achados |
|---|---|---|
| corrigido | 58 | todos os demais |
| rejeitado com justificativa | 2 | A04 (26869: {0} é reino; "obtida em {0}" está certo), A11 (20377: créditos da tradução, decisão do projeto protegida pelo validador) |
| pendente de validação | 5 | A21 (53466, contagem de fases), A27 (32728, {#kong}), A31 (13771, link duplicado na fonte), A32 (13773, 四种 com três métodos), A59 (37299, `<r>…</g>` da fonte) |

## Correções parciais ou divergentes da proposta
- **A08/A18 — 最高战斗资质.** "Aptidão de Combate" não foi adotada porque 资质 = Atributo (DEF). Segue-se a convenção das linhas irmãs (38236/38240/38241): "seu atributo de habilidade mais alto".
- **A45/A46 — 所有资质.** "aptidões" foi rejeitada. No modo DLC, 资质 cobre os Atributos de arma e as Raízes (chaves `D_playerInfo_*zizhi`, p. ex. `huozizhi` = 火灵根). Adotado "Atributos e Raízes".
- **A26 — 痕 em stepPrefixName.** "Rastro" não foi adotado; usou-se "Marca", que a família já usava (skill_name_second, ultimate_base_name, 1.0).
- **A57 — 夺.** "Arrebatamento", forma nominal coerente com os demais prefixos, em vez de "Arrebatar".
- **A10.** O inventário de tags agora é igual ao do chinês. A ordem segue a frase em português.

## Recorrências corrigidas (com confirmação no chinês)
- **次 como contagem:** 15321, 15461, 37566, 37577, 37585, 52009, 18252; e 41821 (o sujeito estava invertido: as unidades sofrem o dano).
- **达到 = pelo menos:** 53421, 53425, 53435, 53457, 53461, 53464. Ficaram como estão:
  - 53427 (100%);
  - 53472/53477 (contagem de campanhas), sem ganho.
- **友方召唤物 = invocações aliadas:** 19366, 26781, 26782, 15465 (antes "invocador aliado"), 42998, 53122 (com Wuluo e 7% de Roubo de Vida para Wuluo).
- **Crítico:**
  - 暴击概率/暴击率 = Chance de Crítico; 暴击倍率 = Dano Crítico: 20 registros de substituição exata (27893, 29143, 30141/30333/30379/30414, 30234…30432, 37644…37689) e mais 27959, 33463;
  - 会心倍率/护心倍率: 23609, 23610, 25882, 43899.
- **Prefixos de um caractere:** 痕 Marca (28 skill + 2 step + 1 ability), 仞 Ren (14), 夺 Arrebatamento (2), 川 Rio (ability + skill_name_second), 岳 Montanha (só ability_name 20097; os prefixos 岳 = Pico ficam).

## Tags (25 incompatibilidades estáticas)
- **Corrigidas (24):** 3661–3663 e 35374–35394. A sequência ou o inventário agora são idênticos ao chinês, e o validador já reconhece isso: os 24 avisos sumiram sem mudança no validador.
- **37299:** fica como pendência do renderizador. O chinês e o inglês têm `<r>…</g>`, e trocar para `</r>` daria um inventário diferente das duas fontes. Não houve mudança no validador para aceitar isso.
- **Trocas de `<size>` (36553, 37319, 37320, 39923, 39924):** dependem do renderizador e entram no roteiro de teste.

## Inconclusivos (206)
- **Resolvidos (4):**
  - 1 corrigido: 30346, junto com o irmão 30143. A passiva reduz o 暴击倍率 dos inimigos (30141).
  - 3 mantidos com justificativa: 11612 prefixDescS, D_playerInfoDesc_BXshuaxinsudu, 断狱.
- **Pendente (1):** 32728 ({#kong}).
- **Mantidos (201), risco baixo:**
  - 199 nomes cosméticos de um ou dois caracteres;
  - 2 interjeições de diálogo.

  Nenhuma tabela relacionada prova outra leitura. Ficam para a revisão de nomes.

Classificação completa: `inconclusivos-classificacao.tsv` no pacote de reauditoria.

## Validação
- 2 construções idênticas.
- Validador: 0 críticos, `integravel: true`, 125 avisos (v4: 149; saíram os 24 de tags, nenhum novo).
- 52/52 testes.
- Diferença para o mod instalado igual às decisões.
- Checagem extra dos 170 registros (tokens, números, quebras, tags, termos proibidos): sem problemas.

## Fora do escopo (não feito)
- Instalar a v5.
- Revisão narrativa abrangente.
- Mudanças no validador.
- Push, merge ou publicação.
