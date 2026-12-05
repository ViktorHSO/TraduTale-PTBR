# Etapa 15 — padronização contextual (híbrida v2)

Estado: híbrida v2 **instalada em 05/12** com autorização do usuário, após as decisões terminológicas
adicionais (só `LocalText.json` e `RoleLogLocal.json`; SHA-256 e decodificação conferidos; demais arquivos
do mod idênticos; backup verificado da Etapa 14 fora do diretório do mod). **Aguarda teste manual.**
Base operacional: a híbrida da Etapa 14, instalada e validada no jogo pelo usuário em 05/12
(método de atualização direta validado). Decisões: `docs/etapa15-decisoes.json`
(`etapa: 15`, 455 `ajustes`, 1 `reverter_oficial`). Saída privada: `TraduTale-Etapa15-Hibrida`.

## Construção
```
python -B tools/hibrida.py --jogo <Etapa12>/staging2/jogo --base <Etapa14-Hibrida>/completa \
  --manifesto <Etapa14-Hibrida>/manifesto-hibrida.json --decisoes docs/etapa15-decisoes.json --saida <vazia>
```
Duas construções geram bytes idênticos. Validador: 0 críticos, `integravel: true`. Testes: 50/50.
Manifesto: 681 registros (455 ajustados na Etapa 15, 118 adicionados, 90 equivalentes, 14 revertidos, 4 da Etapa 14).

## O que mudou (contagem por motivo; um registro pode ter mais de um)
| Motivo | Registros |
|---|---|
| 体力 = Vida (afixos, destinos, efeitos, tooltips, dificuldade, Kuafu) | 112 |
| 阿夸 = A Kua (inclui "Vovô Kua" para 夸爷 e os títulos de missão) | 67 |
| 武罗 = Wuluo (feminino; "a jovem Wuluo", "na bela Wuluo") | 49 |
| Resíduos em inglês de gameplay (Increase…, Wind Blades, Execute, Stamina, Bone Shield, Mind Sea…) | 28 |
| 蛊雕 = Gudiao (masculino; artigos ajustados) | 12 |
| 心法 = Habilidade Mental | 11 |
| 雷劫 = Tribulação do Raio | 11 |
| 精力 = Vigor (Kuafu e RoleLog) | 9 |
| 炼妖壶 = Cabaça Mítica | 7 |
| 逆天改命, primeira passada (depois revista pela decisão do usuário abaixo) | 5 |
| 仙祠 = Santuário; 道号 = Título Taoísta | 2 + 2 |
| 道心 = Mente Taoísta (50694) | 1 |
| Decisão do usuário: 逆天改命 = Reescrita do Destino (mecânica) / Reescrever o Destino (ação) | 96 |
| Decisão do usuário: 道心果 = Fruto da Mente Taoísta (com concordância masculina) | 56 |
| IDs pontuais: 54717 (Vale Caído), RoleLog 10310976 ("De fato.") | 2 |
| Revertido ao oficial: 32728 (`{#kong}`) | 1 |

Comparação com a Etapa 14 instalada: LocalText 415 alterados, 12 adicionados, 1 removido; RoleLogLocal 27
alterados, 1 adicionado; BattleSkillPrefixName idêntico. Nenhuma diferença fora das decisões.

## Ferramentas
- `hibrida.py`: campo opcional `etapa` nas decisões (rótulo `ajustado_etapaN` e produto); preserva o
  `motivo` e o estado `revertido_oficial` herdados do manifesto anterior.
- `translation_qa.py`: sem inglês oficial, o chinês é a referência dos marcadores `{#…}`
  (falso crítico em 54717); erro de aninhamento cujas tags são idênticas às da fonte oficial vira
  aviso (37299 `<r>…</g>` vem do próprio jogo).

## Fora do escopo (mantido)
Notas de patch, questionário (`wenjuan`), termos de uso e textos do editor de mods (`mod*`).
Diálogos com 体力/师父/道心 em sentido natural ("trabalho braçal", "ele", "coração") ficaram como estão.

## Decisões do usuário (05/12)
- 13578–13583: G6–G1 até confirmação visual. 7380: "Mente" provisório (espaço de UI).
- 道心果 = Fruto da Mente Taoísta; 逆天改命 = Reescrita do Destino / Reescrever o Destino.
- Editor de mods em prioridade baixa (23542 e 25174 ainda dizem "Reescrever Destino").

Próxima fila: `docs/etapa16-fila.md`.
