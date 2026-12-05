# Etapa 8 — recuperação controlada e auditoria de cobertura

## Escopo

Execução local e determinística, sem modelos, sem rede e sem alteração dos
JSON públicos. O banco SQLite e o staging ficam em diretório privado, fora do
Git. Nenhuma tradução foi aprovada ou integrada.

## Divergência de nove registros (2.151 × 2.142)

Funil reproduzido a partir do banco e dos IDs públicos:

| Critério | Registros |
|---|---:|
| IDs omitidos dos JSON públicos | 3.542 |
| Origem chinesa não vazia | 3.483 |
| Sem placeholder puro | 3.446 |
| Não exclusivamente numérico | 2.142 |

A diferença de 9 não é conteúdo perdido. Existem dois grupos de exatamente
nove placeholders: `{#battle_unit_nameN}` e `{#buildingNName_N}`. Qualquer um
deles explica a contagem histórica, mas a fonte original do número 2.151 não
está disponível para confirmar qual foi usado. A hipótese é registrada como
**não confirmada**.

Evidência complementar: as 1.440 entradas omitidas que contêm caracteres
chineses já possuem tradução com o mesmo hash do original. Não há indício de
nove textos reais ocultos.

## Confiabilidade das 1.440 “recuperáveis”

O rótulo `recuperavel` da Etapa 7 significava apenas “existe texto não vazio
com hash igual ao original”. Ele não media idioma nem qualidade. A auditoria
da Etapa 8 separou as classes:

| Classe mecânica | Registros | Leitura |
|---|---:|---|
| `igual_ingles_oficial` | 932 | texto idêntico ao inglês oficial; não é PT-BR |
| `nome_glossario_igual_en` | 291 | nome confirmado no glossário, mas na forma inglesa/pinyin |
| `nome_latim` | 67 | nome/pinyin sem confirmação no glossário |
| `pt_provavel` | 49 | contém sinais de PT-BR; exige revisão |
| `pt_literal_suspeita` | 20 | provável tradução literal de nome (ex.: “Espada um”) |
| `latim_outro` | 9 | texto latino sem sinal claro de PT-BR |
| `rotulo_curto` | 7 | rótulo/código de 1–2 caracteres |
| `cjk_nao_traduzido` | 65 | destino ainda em chinês |
| **Total** | **1.440** | |

Consequências:

- **932 (64,7%)** são o inglês oficial copiado, não uma tradução.
- **291 (20,2%)** são nomes confirmados pelo glossário; aproveitáveis como
  nome, não como prosa PT-BR.
- **49 (3,4%)** são a única faixa com sinais claros de PT-BR, e ainda assim
  exigem revisão.
- As demais 108 (7,5%) são nomes não confirmados, literais, rótulos ou chinês
  residual.
- Todas as 1.440 vêm do snapshot comunitário; nenhuma veio da fonte pública ou
  do histórico do editor.
- 651 têm reuso permitido (um contexto); 789 estão bloqueadas por contexto
  distinto.
- Não há tradução vazia, igual ao chinês ou com hash desatualizado entre as
  1.440.

Portanto, o potencial de recuperação automática é muito menor do que o número
1.440 sugere. Aprovar em massa esse acervo repetiria inglês e erros de tradução
literal.

### As 702 entradas sem necessidade de tradução

As 702 foram separadas por regra mecânica e não têm caracteres chineses:

| Subcategoria | Registros | Exemplos |
|---|---:|---|
| Pontuação/símbolos | 518 | `？？？`, `…`, `!`, `%`, parênteses |
| Rótulos latinos | 142 | teclas `Esc`, `A`–`Z`, comandos de interface |
| Mistura sem CJK | 42 | emoticons, `\n`, rótulos como `0 NPC-A` |

Elas não são dívida de tradução. Permanecem no banco apenas para rastreabilidade
e não foram marcadas como revisadas ou aprovadas.

## Lote experimental de 50

Arquivos privados em `TraduTale-Etapa8-Recuperacao/staging/`:

- 50 entradas: 47 `LocalText` e 3 `RoleLogLocal`.
- 40 propostas: 5 com sinais de PT-BR, 23 nomes confirmados no glossário e 12
  nomes/pinyin sem confirmação.
- 10 dúvidas: 7 textos iguais ao inglês oficial, 2 textos com sinais de PT-BR
  bloqueados por contexto e 1 nome confirmado bloqueado por contexto.
- Tipos: 15 diálogos, 14 nomes, 14 itens, 2 interfaces, 2 desconhecidos, 1
  habilidade e 2 missões.
- Nenhuma entrada foi aprovada; `nao_integrar: true`.

Validações executadas:

- `tools.lotes`: estrutura e correspondência entre entrada e proposta, código 0.
- `tools/translation_qa.py --lote` sobre candidata completa e leve montadas em
  staging privado: **`integravel: true`**, **0 críticos**, **129 avisos**
  herdados e **3 exceções** `C4_C4b_pendente_de_jogo`.
- `python -B -m unittest discover -s tests -q`: 21 testes aprovados.

O aceite é estrutural. Ele não aprova a tradução nem autoriza integração.

## Cobertura conhecida

### Resíduos nas três tabelas principais

Em 78.561 linhas públicas com hash atual:

| Situação | Ocorrências |
|---|---:|
| Destino ainda com caracteres chineses | 61 |
| Destino igual ao original chinês | 23 |
| **Total residual real** | **84** |

Todas as 84 são `LocalText`. Os 61 casos de chinês no destino são
principalmente notas de patch antigas que mantiveram trechos do original. Há
ainda 11 destinos idênticos ao inglês oficial, quase todos rótulos técnicos
(`Qi`, `s`, `EXP:`, `Normal`), separados dos 84 para não inflar o resíduo.

### Termos do glossário com divergência detectável

Foram comparados apenas termos simples, sem parênteses, barras ou reticências.
Nove termos apresentaram divergência entre o chinês presente no original e a
forma esperada no destino:

| Termo | Esperado | Ocorrências divergentes |
|---|---|---:|
| 逆天改命 | Reescrever Destino | 172 |
| 体力 | Vida | 152 |
| 道心 | Mente Taoísta | 136 |
| 心法 | Habilidade Mental | 68 |
| 雷劫 | Tribulação do Raio | 50 |
| 师父 | Mestre | 43 |
| 仙祠 | Santuário | 27 |
| 道号 | Título Taoísta | 22 |
| 炼妖壶 | Cabaça Mítica | 19 |

São candidatos a revisão terminológica, não correções automáticas. Variantes
legítimas de contexto ainda precisam ser separadas de erros.

### Conteúdo fora das três tabelas principais

A varredura das 758 tabelas originais restantes encontrou texto chinês direto
em apenas quatro arquivos:

- `NpcNameLast.json`: 1.882 componentes de nome.
- `NpcNameFirst.json`: 468 componentes.
- `HerdNPCNameFirst.json`: 5 componentes.
- `DLCBattleSkillBase.json`: 1 comentário técnico em `skillDire`.

Os 2.355 componentes de nome são conteúdo relevante que pode aparecer no jogo
sem passar pelas três tabelas. A tradução desses componentes é dependente de
contexto e não foi automatizada. `ItemProps.json` e `TaskBase.json` públicos têm
uma linha cada e não carregam texto direto: apenas chaves resolvidas por
`LocalText`.

### Avisos e exceções

- 129 avisos herdados preservados em fila própria: 60 de aninhamento, 45 de
  destino vazio e 24 de inventário de tags.
- 3 exceções `C4_C4b_pendente_de_jogo` preservadas: `RoleLogLocal` 120121,
  121422 e 1101158.
- Nenhuma correção automática foi aplicada.
- 0 alterações de original e 0 traduções com hash desatualizado.

## Reprodução

```text
python -B tools/etapa8.py auditar --db <privado>/memoria.sqlite3 \
  --publica ModExcel --originais <privado>/tabelas-originais \
  --auditoria <privado>/publica-sem-mudanca.json \
  --saida <privado>/auditoria.json

python -B tools/etapa8.py lote --db <privado>/memoria.sqlite3 \
  --saida <privado>/staging

python -B -m tools.lotes <privado>/staging/entrada.json \
  <privado>/staging/proposta-recuperada.json
```

Para o `translation_qa.py --lote`, montar em staging privado uma candidata
completa (pública + lote) e uma pasta leve com as linhas traduzidas, além do
manifesto de IDs autorizados. O lote desta etapa passou com 0 críticos; o
resultado não autoriza integração.

## Pendências reais

1. Confirmar ou descartar definitivamente a origem histórica do número 2.151.
2. Revisar humanamente as 49 entradas com sinais de PT-BR e os 20 literais
   suspeitos; não tratar nome confirmado como prosa traduzida.
3. Decidir o tratamento dos 2.355 componentes de nome gerados fora das três
   tabelas.
4. Resolver os 9 termos do glossário com divergência, separando variante
   legítima de erro.
5. Manter os 129 avisos e as 3 exceções em fila; não corrigir sem evidência.
6. Corrigir o dossiê da Etapa 6 sobre retenção/treinamento da DeepSeek antes de
   qualquer envio de texto real.
7. Esclarecer a cláusula de extração automatizada dos Termos do OpenCode.
8. Não instalar modelos, não baixar pesos, não alterar JSON públicos, não
   executar o jogo e não fazer push sem autorização.
