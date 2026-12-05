# Etapa 16 — tradução da fila de gameplay (híbrida v3)

Estado: híbrida v3 gerada e validada por script em 05/12 e **instalada em caráter experimental no mesmo dia**, com autorização do usuário (só LocalText e RoleLogLocal; backup verificado da v2; SHA-256 e decodificação conferidos). Aguarda teste no jogo. As traduções não estão aprovadas linguisticamente.
Base operacional: a híbrida v2 (Etapa 15), instalada e validada no jogo pelo usuário em 05/12.
Decisões: `docs/etapa16-decisoes.json` (`etapa: 16`, 1.984 `ajustes`: 1.979 em LocalText e 5 em RoleLogLocal).
Fila de origem: `docs/etapa16-fila.md`. Tradução feita do chinês; o inglês oficial serviu só de apoio.

## Construção
```
python -B tools/hibrida.py --jogo <Etapa12>/staging2/jogo --base <Etapa15-Hibrida>/completa \
  --manifesto <Etapa15-Hibrida>/manifesto-hibrida.json --decisoes docs/etapa16-decisoes.json --saida <vazia>
```
Duas construções geram bytes idênticos. Validador: 0 críticos, `integravel: true`; os 149 avisos são
exatamente os mesmos da v2 (nenhum aviso novo). Testes: 52/52. Manifesto: 2.642 registros.
Comparação com a v2 instalada (decodificada): LocalText 1.974 alterados, 3 adicionados e 2 removidos da leve
(o texto ficou igual ao oficial: 经 = "Sutra"); RoleLogLocal 5 alterados; BattleSkillPrefixName idêntico.
Nenhuma diferença fora das decisões.

## O que mudou (registros / textos chineses únicos)
| Grupo | Registros | Únicos | Antes → depois (exemplo) |
|---|---:|---:|---|
| `skillPrefixName` (afixo de habilidade, 1 caractere) | 1.139 | 125 | 飞 "Voar" → "Voo"; 落 "Cair" → "Queda" |
| `ability_name` (partes de nome de Habilidade Mental) | 125 | 125 | 破元 "Falência" → "Rompe-Origem"; 残仞 "Remanescente" → "Lâmina Partida" |
| `ability_name_last` (sufixos) | 5 | 5 | 劲 "Mover" → "Força"; 诀 "Guia" → "Fórmula"; 秘卷 → "Manual Secreto" |
| `storePropName*` (mesmos sufixos na loja) | 15 | 8 | 经 "Através" → "Sutra"; 大法 "Dafa" → "Grande Arte" |
| `prefixDescS` (descrição de afixo) | 491 | 490 | "O poder desta habilidade é &x&" → "Poder da habilidade &x&"; "Taxa de sanguessuga" → "Taxa de sugar sangue" |
| `unlockDesc` (condições de desbloqueio) | 93 | 59 | "no momento da liquidação" → "ao fim da campanha"; "entrada final" → "Afixo Supremo" |
| Narrativa: 突破 traduzido como "descoberta" | 107 | 106 | "Durante sua descoberta" → "Durante seu Avanço" |
| Resíduos e decalques pontuais | 9 | 8 | "Shuang Ling's Dwelling" → "Morada de Shuang Ling"; autor "Wayfarer" → "Andarilho Errante" |
| **Total** | **1.984** | **896** | |

`prefixDescS`: 584 registros no grupo; 140 seguem o padrão 此技能威力 + rótulo (gerados por regra) e os
demais foram reescritos um a um. Textos já corretos ficaram como estavam (ex.: "Cada &x& de Vida Máxima altera
o CRIT DMG…"). Termos aplicados: 闪避 = Esquiva, 暴击概率 = Chance de Crítico, 暴击倍率 = CRIT DMG,
移动速度 = Agilidade, 资质 = Atributo (de Lâmina/Lança/Espada/Punho/Palma/Dedo), 修为 = EXP, 灵根 = Raiz
(de Fogo/Água/Raio/Vento/Terra/Madeira), 霜冻 = Geada, 内伤 = Ferimento Interno, 封灵 = Selo Espiritual,
灵爆 = Explosão Espiritual, 烈焰 = Labareda, 小花妖 = Pequena Fada das Flores, 土傀儡 = Golem de Terra,
大妖兽 = Besta Mítica, 关卡 = fase, 秒 = "s".

Narrativa: dos 115 registros sinalizados, 107 tinham 突破 = Avanço traduzido como "descoberta"
(destinos `fateStoryDesc`, falas e logs). Os outros 8 usam "descoberta" no sentido próprio
(发现, 领悟, 有所获) e ficaram como estavam.

## Ferramentas
- `translation_qa.py`: `inventario_tags` divergente vira aviso quando o texto mudou, mas a sequência de tags é
  **idêntica** à da versão aprovada anterior (36574: emoticons `>_<` lidos como tag). Tag nova, removida,
  duplicada ou trocada continua crítica.
- Testes novos: `test_tags_quebradas_da_fonte_nao_aceitam_nova_estrutura` (a tolerância de aninhamento herdado
  só vale para a sequência idêntica à da fonte; `<r>…</r></g>`, `<g>…</r>` etc. seguem críticos) e
  `test_inventario_herdado_da_versao_anterior`.

## Pendências e ambiguidades
- Nomes gerados de Habilidade Mental: o jogo concatena prefixo + sufixo ("Rompe-Origem Sutra"). A ordem não
  pode ser invertida pela tradução; conferir no jogo o comprimento e a leitura.
- `skillPrefixName`: 125 dos 165 caracteres mudaram; os outros já estavam adequados.
- Livro 36574: corrigidos o autor e o nome da Aldeia; o restante do livro continua com a tradução antiga
  (revisão manual de narrativa).
- Fora desta etapa: revisão manual dos diálogos (RoleLog 8220802+ e `drama_*`), editor de mods, notas de patch.

## Pendências registradas na instalação
- **Composição dos nomes gerados** (`ability_name*` + `ability_name_last*`; também `skill_name_first/middle/second`, `skillPrefixName`, `stepPrefixName`): investigar se existe tabela ou modelo de formatação que permita reordenar em português (ex.: "Rompe-Origem Sutra" → "Sutra Rompe-Origem"). Sem modificar executáveis. O cache do AutoTranslator mostra nomes em pinyin ("Gui Wu Sutra"), o que também precisa ser explicado.
- **149 avisos históricos do validador** (60 aninhamento, 45 destino vazio, 24 inventário de tags, 20 quebra literal): revisar um a um, separando problemas reais de falsos positivos.
- **`stepPrefixName`** (78 afixos de técnica de movimento): ainda com decalques ("Desabilitado", "Por", "Doença").
- **Rótulos do painel do modo DLC** (`D_playerInfo_*`, `D_selFate_*`, `D_store_*`): divergem dos afixos ("Taxa de Roubo de Vida" × "sugar sangue", "Velocidade de movimento" × "Agilidade", "Multiplicador de Crit" × "CRIT DMG") e têm resíduos ("Leilingen", "Feng Linggen", "Tulingen", "Sortudo", "quebrar {0}"). Decidir o termo único com o usuário antes de alinhar.
