# Etapa 17: padronização de mecânicas e interface (híbrida v4)

Base: a híbrida v3 (Etapa 16), instalada e validada no jogo pelo usuário em 05/12.
Decisões: `docs/etapa17-decisoes.json`, com 851 registros (LocalText 850, RoleLogLocal 1).
Tudo foi traduzido a partir do chinês, com o glossário e a memória SQLite. **A v4 não está instalada.**

| Grupo | Registros / únicos | O que mudou |
|---|---|---|
| `stepPrefixName` | 57 / 37 | Afixos de Habilidade de Movimento, com as mesmas palavras de `skillPrefixName` (飞 Voo, 疾 Celeridade, 冥 Submundo…). Novos: 驱 Impulso, 祈 Prece, 移形 Translocação, 魅影 Espectro, 万象 Miríade, 虚空 Vácuo. Os 78 foram revisados; 21 já estavam corretos. |
| termos | 657 / 522 | Termos preferidos, trocados só onde o chinês contém o termo (narrativa excluída). |
| painel-dlc | 63 / 63 | Rótulos e descrições do painel de atributos do modo DLC, alinhados às descrições das habilidades. |
| resíduos | 54 / 35 | 资质 "qualificação" → Atributo; 秘籍 "cheats" → manual; 召唤 "convocação" → invocação; 击退 "knockback" → Repulsão; sufixos do editor de mods. |
| crítico/lentidão | 20 / 20 | 暴击率 "taxa de Crit" → Chance de Crítico; 暴击倍率 → Dano Crítico; 减速 "redução de Agilidade" → Lentidão. |

## Termos (atributos mecanicamente distintos ficam com nomes distintos)
| Chinês | PT | Observação |
|---|---|---|
| 吸血 | Roubo de Vida | "sugar sangue" e "sanguessuga" eliminados nos textos mecânicos |
| 移动速度 / 移速 | Velocidade de Movimento | antes "Agilidade" ou "velocidade de movimento". 速度 sozinho não foi tocado |
| 暴击倍率 / 暴击倍数 / 暴击伤害 / 会心倍率 / 会心强度 | Dano Crítico | a chave `player_huixinbeilv` = 暴击倍数 mostra que é o mesmo atributo |
| 暴击概率 / 暴击率 | Chance de Crítico | já era o termo do glossário |
| 会心 | Crítico | atributo de crítico do jogo principal (antes "CRIT", "Crit", "compreensão", "autoconsciência") |
| 护心 | Resistência a Crítico | resiste ao 会心 (antes "CRIT RES") |
| 抗暴倍数 / 护心强度 | Redução de Dano Crítico | reduz o multiplicador de crítico recebido (antes "CRIT DR"). **Não** é o mesmo que 护心 |
| 内伤 | Ferimento Interno | antes "Lesão Interna" |
| 烈焰 | Labareda | |
| 终极词条 | Afixo Supremo | |
| 灵根 (painel DLC) | Raiz de Fogo/Água/Raio/Vento/Terra/Madeira | antes "Leilingen", "Feng Linggen", "Tulingen", "raiz de fogo" |
| 幸运 | Sorte | antes "Sortudo" |
| 突破{0} (escolha de destino) | Avanço para {0} | antes "quebrar {0}" |
| 刷新 (loja DLC) | Atualizar | antes "para atualizar" |

Também foi corrigido o modelo dos talentos de Espírito de Artefato (164 registros): o quebrado
"X do artefato este Artefato Espírito é combinado com +N%" virou "X do Artefato fundido a este Espírito de Artefato +N%", e
"Artefato combinado com este Espírito de Artefato" virou "Artefato fundido a este Espírito de Artefato" (所融合法宝).
A concordância foi ajustada ("sua/da Velocidade de Movimento", "sua Redução de Dano Crítico").
Abreviações de interface sem equivalente nesta etapa (ATK, DEF, EXP) foram preservadas.

## Composição dos nomes gerados (investigação)
- **Não há modelo de formatação nas tabelas.** No LocalText, o único modelo só com marcadores é
  `troubleDesc10601` (`{2}{3}{1}`), que não tem relação com nomes de técnicas. Os nomes são concatenados pelo código do jogo
  (`[prefixo] [nome base]`, `[ability_name] [sufixo]`, `skill_name_first/middle/second`, `step_name_*`).
- `BattleSkillPrefixName` tem só `id`, `index` (1 ou 2, a posição do caractere, 200 de cada) e `text`/`en`, sem campo de ordem.
  O inglês oficial usa formas que só funcionam antes do nome ("Hoverer's", "Clouded").
- **Limitação:** a ordem é definida internamente pelo jogo e não dá para reordenar pelas tabelas exportadas
  ("Rompe-Origem Sutra" continua nessa ordem). Os executáveis não foram modificados. O que dá para fazer é escolher palavras
  que leiam bem na posição fixa, como na v3.
- **Pinyin:** os nomes em pinyin ("Gui Wu Sutra") vêm de `BattleSkillPrefixName`, que está em pinyin por decisão de etapas
  anteriores (mesma regra das seitas geradas). O sufixo vem traduzido de `ability_name_last`.

## Os 149 avisos do validador (v3 e v4: os mesmos)
Classificação feita por `avisos.py`, só leitura (pasta de trabalho). O validador não foi alterado.
| Motivo | Qtde. | Classe | Detalhe |
|---|---|---|---|
| `destino_vazio` | 45 | herdado | `startGameTipDesc` (notas de patch internas): inglês oficial vazio, chinês com texto. DEF: manter. |
| `quebra_literal` | 20 | herdado | 19 `startGameTipDesc` + 1 `ThanksTips`: o `\n` literal já vem da fonte. DEF: manter. |
| `aninhamento` | 60 | herdado do jogo | Tags mal aninhadas idênticas às do chinês (36) ou do inglês oficial (24). Exemplos: `taoistHeartTips` ×21, RoleLogLocal ×22, `item_desc` ×4. Corrigir as tags criaria divergência de inventário. |
| `inventario_tags` | 24 | herdado da versão pública | `<size=…>` acrescentado pela versão pública aprovada para caber na interface (ex.: `common_shuxing`, `playerInfo_shenfa`). |

**Erros reais: 0.** Falsos positivos estritos: 0 (os 24 de inventário são ajustes intencionais herdados).

## Cache do AutoTranslator (só diagnóstico; não é fonte de tradução)
`cache_at.py` (pasta de trabalho) classifica as entradas em inglês:
- 155 do Cheat Menu Plus (outro mod; fora do escopo);
- 56 nomes gerados em pinyin com o sufixo antigo ("Guia", "Poder divino", "Manual secreto"), que já estão corrigidos na v3;
- 32 inglês oficial de registros hoje traduzidos (entradas antigas);
- 17 do editor de mods ou da exportação;
- 10 de notas de atualização de versões novas (DEF);
- cerca de 100 sem correspondência nas tabelas exportadas, na maioria tooltips do Cheat Menu Plus e alguns textos fixos no código
  (ex.: "Reduces the chance of monsters initiating attacks.", a descrição do Suanni).

Os textos fixos no código não podem ser traduzidos pelas tabelas do mod.

## Validação
- 2 construções idênticas.
- `translation_qa`: 0 críticos, `integravel: true`, os mesmos 149 avisos da v3, 106 info, 3 exceções.
- 52/52 testes.
- Diferença para o mod instalado (v3): exatamente as decisões (LocalText 830 alterados + 20 adicionados; RoleLogLocal 1).
- BattleSkillPrefixName idêntico.

## Pendências
- Testar no jogo o comprimento de "Resistência a Crítico", "Redução de Dano Crítico" e "Velocidade de Movimento" nos painéis
  do jogo principal (antes "CRIT RES", "CRIT DR", "Agilidade").
- 速度 sozinho ("Agilidade" em `role_feature_*_tips` e `prefixDescS`): conferir no jogo se é o mesmo atributo de 移动速度 antes de unificar.
- Revisão narrativa abrangente (próxima etapa, a pedido do usuário).
