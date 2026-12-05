# Fila para concluir a tradução (preparada em 05/12, ainda não executada)

Base: a híbrida v2 da Etapa 15, instalada. Contagem somente leitura sobre `completa` × tabelas oficiais.
**Não contam como pendência:** textos só com marcadores, números ou tags; nomes próprios iguais ao
oficial por decisão do glossário (Dangkang, Lan You, Muke…); G1–G6; teclas protegidas.
Formato: registros / textos chineses únicos.

## 1. Conteúdo de gameplay (prioridade 1)
Quase tudo já está em PT. O que falta é tradução **artificial** em grupos conhecidos:
| Grupo | Registros / únicos | Problema |
|---|---|---|
| `skillPrefixName*` | 1.584 / 165 | prefixos de habilidade palavra por palavra ("Cidade", "Bola", "Quieto") |
| `prefixDescS*` | 162 / 162 | decalque "O poder desta habilidade é…", "Esquivar", "Faixa de habilidade" |
| `ability_name*` + `ability_name_last*` | 156 / 156 | nomes gerados de Habilidade Mental ("Falência", "Você Ying") |
| `storePropNameS*` + `D_storePropName*` | 147 / 144 | "força", "através", "Modo", "Dafa"… |
| `unlockDesc*` | 59 / 25 | "no momento da liquidação" (结算 = fim da campanha) |
| `spriteSub_*`, `fateDesc*`, `ruleDesc*` | 6 / 6 | decalques pontuais |
| Resíduo real | 2 / 1 | `fortuitous_event_name101002/101015` "Shuang Ling's Dwelling" |

## 2. Diálogos e narrativa (prioridade 2, revisão manual)
Traduzidos, mas ainda **não revisados à mão** (continuação do plano M7+):
| Faixa | Registros / únicos |
|---|---|
| RoleLogLocal 8220802–8999999 | 4.793 / 4.105 |
| RoleLogLocal 9000000–10299999 | 2.197 / 2.084 |
| RoleLogLocal 10300000+ | 4.647 / 3.703 |
| LocalText `drama_dialogue*` / `drama_option*` | 14.838 / 10.370 |
Dentro deles, 115 registros (112 únicos) têm decalques comprovados ("descoberta" por 突破 etc.).
Há também 1 resíduo: o autor "Wayfarer" do livro 36574.

## 3. Traduções artificiais ou semanticamente incorretas
São os grupos da seção 1 (2.114 registros / 607 únicos) mais os 115 dos diálogos. Já listados em
"Erros vistos em jogo": a concordância "meu {relation}" (≈4.000 falas) e "Calamities Retreat".

## 4. Nomes e componentes fora das três tabelas
Cache do AutoTranslator: ≈64 entradas com inglês real, das quais cerca de 40 são da interface do jogo
("Add to list", "Close Archive", "Difficulty of this save"…). O restante pertence ao Cheat Menu Plus
(outro mod, que não deve ser alterado). As demais entradas do cache já estão em PT ou são numéricas.

## 5. Resíduos em inglês e chinês (fora de patch, questionário, editor e legal)
Gameplay: 2 registros (item 1); chinês: 1 nome de jogador (`dress_custom1`), que não exige tradução.

## 6. Notas de patch (DEF: manter)
94 em inglês, 74 em chinês e 45 vazias, todas únicas.

## 7. Questionários (DEF: manter)
26 registros em chinês.

## 8. Editor de mods (prioridade baixa)
36 registros: 29 com inglês misto, 3 em inglês, 3 com decalque e 1 em chinês. Inclui "Reescrever Destino" em 23542 e 25174.

## 9. Conteúdo legal (DEF: manter)
1 registro (`mod_tiaokuan5`, termos do editor, em chinês).

## Ordem sugerida dos próximos lotes (após o teste manual da v2)
1. `skillPrefixName` (165 únicos, maior impacto visual por registro).
2. `ability_name*` e `storePropName*` (≈300 únicos).
3. `prefixDescS` e `unlockDesc` (≈190 únicos).
4. Revisão manual dos diálogos a partir do RoleLog 8220802, em lotes de ≈500.
