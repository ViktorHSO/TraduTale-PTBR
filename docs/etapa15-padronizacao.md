# Etapa 15 — padronização contextual (híbrida v2)

Estado: híbrida v2 gerada e validada por script. **Não instalada**; aguarda autorização.
Base operacional: a híbrida da Etapa 14, instalada e validada no jogo pelo usuário em 05/12
(método de atualização direta validado). Decisões: `docs/etapa15-decisoes.json`
(`etapa: 15`, 309 `ajustes`, 1 `reverter_oficial`). Saída privada: `TraduTale-Etapa15-Hibrida`.

## Construção
```
python -B tools/hibrida.py --jogo <Etapa12>/staging2/jogo --base <Etapa14-Hibrida>/completa \
  --manifesto <Etapa14-Hibrida>/manifesto-hibrida.json --decisoes docs/etapa15-decisoes.json --saida <vazia>
```
Duas construções geram bytes idênticos. Validador: 0 críticos, `integravel: true`. Testes: 49/49.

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
| 逆天改命 = Reescrever Destino (incl. a tela de dificuldade 22667) | 5 |
| 仙祠 = Santuário; 道号 = Título Taoísta | 2 + 2 |
| 道心 = Mente Taoísta (50694) | 1 |
| IDs pontuais: 54717 (Vale Caído), RoleLog 10310976 ("De fato.") | 2 |
| Revertido ao oficial: 32728 (`{#kong}`) | 1 |

Comparação com o instalado: LocalText 278 alterados, 12 adicionados, 1 removido; RoleLogLocal 18
alterados, 1 adicionado; BattleSkillPrefixName idêntico. Nenhuma diferença fora das decisões.

## Ferramentas
- `hibrida.py`: campo opcional `etapa` nas decisões (rótulo `ajustado_etapaN` e produto); preserva o
  `motivo` e o estado `revertido_oficial` herdados do manifesto anterior.
- `translation_qa.py`: sem inglês oficial, o chinês é a referência dos marcadores `{#…}`
  (falso crítico em 54717).

## Fora do escopo (mantido)
Notas de patch, questionário (`wenjuan`), termos de uso e textos do editor de mods (`mod*`).
Diálogos com 体力/师父/道心 em sentido natural ("trabalho braçal", "ele", "coração") ficaram como estão.

## Pendências e decisões abertas
1. 13578–13583 (`itemLevelDesc`): mantido o oficial G6–G1; confirmar no jogo onde aparece.
2. 7380 `playerInfo_xinfa` "Mente": rótulo curto de UI; "Habilidade Mental" pode não caber.
3. 道心果: nome de item inconsistente ("Fruto de Habilidade" etc.); proposta "Fruto da Mente Taoísta".
4. 逆天改命 como substantivo na UI: hoje há "Destino", "Destino Reescrito" e "Reescrita de Destino"
   (22671, 26469, 26865–26869, 34235, 36419, 53493). Decidir uma forma única.
5. Editor de mods: cerca de 20 textos com inglês residual (Destiny, Skill, Fire…), de baixa prioridade.
