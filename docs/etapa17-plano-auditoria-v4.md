# Plano de auditoria independente — TraduTale-PTBR híbrida v4 (candidata à versão pública 1.1)

**Estado: preparado em 05/12. NÃO executado.** A execução depende da autorização do usuário.
Agente sugerido: GPT via OpenCode, independente do agente que fez as traduções.

## 1. Objetivo
Comparar a versão original com a atual e avaliar cada diferença.
- **Original:** chinês do jogo, inglês oficial e PT da versão pública 1.0.
- **Atual:** PT da v4.

Critérios de avaliação:
1. **Fidelidade ao chinês:** sentido completo, sem omissões nem acréscimos; números e condições preservados.
2. **Naturalidade:** português brasileiro fluido; concordância e regência corretas; sem calque do inglês.
3. **Terminologia:** conforme `referencia/Glossário.md`, respeitando os estados DEF e PROV.
4. **Precisão das mecânicas:** o texto descreve o efeito real (gatilho, alvo, duração, acúmulo, limite). Atributos distintos com nomes distintos.
5. **Consistência:** o mesmo chinês no mesmo contexto tem o mesmo PT; rótulo e descrição do mesmo atributo concordam.
6. **Regressões:** casos em que a v4 ficou pior que a 1.0 (sentido perdido, termo trocado indevidamente, texto mais longo sem ganho, marcador alterado).

## 2. Escopo e arquivos (tudo em `auditoria/`, nesta pasta)
| Arquivo | Conteúdo |
|---|---|
| `dados/diferencas-publica-v4.jsonl` (e `.tsv` para Excel) | Os **3.306** registros em que a v4 difere da 1.0. Campos: `tabela`, `id`, `chave`, `origem` (estado no manifesto), `motivo`, `ch`, `en_oficial`, `pt_publica_1_0`, `pt_v4` |
| `dados/amostra-estratificada.jsonl` | Os 116 registros de fora das Etapas 15–17 (adicionados, revertidos, Etapa 14). Por serem poucos, entram todos. |
| `dados/resumo.json` | Contagem por tabela e origem |
| `referencia/Glossário.md`, `referencia/Mecânicas.md` | Terminologia (DEF/PROV) e funcionamento do jogo |
| `referencia/etapa14…17*.md` | O que cada etapa mudou e por quê (decisões e limitações aceitas) |
| `referencia/translation-qa-v4.json` | Saída do validador estrutural: 0 críticos e 149 avisos, todos classificados como herdados em `etapa17-padronizacao.md` |

Fontes completas, se o auditor precisar de contexto ao redor de um ID (somente leitura):
- v4: `..\completa\LocalText.json`, `..\completa\RoleLogLocal.json`, `..\completa\BattleSkillPrefixName.json`
- 1.0: pasta `ModExcel\` do repositório Git TraduTale-PTBR
- Tabelas oficiais: `TraduTale-Etapa12-Experimental01\staging2\jogo\`

### Distribuição (de `resumo.json`)
- Etapa 17 (mecânicas e interface): 848
- Etapa 16 (afixos, prefixos, `prefixDescS`, desbloqueios, narrativa 突破): 1.920
- Etapa 15 (padronização): 422
- Outros (adicionados, Etapa 14, revertidos ou equivalentes ao oficial): 116

## 3. Prioridades e método
| Prioridade | Lote | Cobertura |
|---|---|---|
| P1 | Etapa 17: painel do modo DLC, `stepPrefixName`, crítico/lentidão, resíduos | 100% |
| P1 | Etapa 17, termos (657, aplicados por regra) | 100% leitura rápida; atenção a concordância, frase quebrada pela substituição e 会心 fora de contexto de atributo |
| P2 | Etapa 16: `prefixDescS`, `unlockDesc`, `skillPrefixName`, `ability_name` | 100% |
| P2 | Etapa 16: narrativa com 突破 = Avanço (107) | 100% |
| P3 | Etapa 15 | 100% |
| P4 | Outros (116) | 100% |

Procedimento por registro:
1. Ler o `ch` primeiro e só depois o `pt_v4`.
2. Usar `en_oficial` apenas como apoio; ele tem erros conhecidos.
3. Comparar com `pt_publica_1_0` para detectar regressão.
4. Conferir que todos os marcadores ficaram idênticos: `&…&`, `{0}`, `{#…}`, `$…$`, `<tag>`, `\n`.
5. Agrupar textos repetidos (o mesmo `ch` com o mesmo `pt_v4`) e avaliar uma vez só.

Verificações transversais:
- Listar todo `ch` com mais de uma tradução na v4 dentro do mesmo prefixo de chave.
- Conferir que 会心/护心/暴击倍数/抗暴倍数/暴击概率 nunca se misturam.
- Conferir que nenhum termo PROV foi tratado como DEF.

## 4. O que NÃO é achado
Os itens abaixo são decisões já tomadas e não devem ser reportados como erro:
- A ordem dos nomes compostos ("Rompe-Origem Sutra") e os prefixos em pinyin (`BattleSkillPrefixName`): limitação aceita pelo usuário.
- 速度 sozinho = "Agilidade": PROV, mantida por decisão do usuário.
- Os 149 avisos herdados do validador (notas de patch, tags do jogo, `<size>` da versão pública).
- Notas de patch (`startGameTipDesc`), questionários (`wenjuan*`) e termos legais (`mod_tiaokuan*`): DEF, manter como estão.
- Abreviações ATK, DEF e EXP na interface.

## 5. Saída esperada (em `auditoria/resultado/`, a criar pelo auditor)
- `achados.jsonl`: um achado por linha, com os campos
  `{"tabela","id","criterio":"fidelidade|naturalidade|terminologia|mecanica|consistencia|regressao","severidade":"critica|alta|media|baixa","pt_v4","proposta","justificativa"}`.
  - **crítica:** mecânica errada ou marcador quebrado.
  - **alta:** sentido errado ou regressão.
  - **média:** termo ou consistência.
  - **baixa:** estilo.
- `relatorio.md`:
  - totais por critério e severidade, por lote;
  - os 20 achados mais graves;
  - padrões recorrentes;
  - recomendação objetiva: "v4 apta para 1.1", "apta com correções listadas" ou "não apta".

Propostas são sugestões: nenhuma vira decisão sem a aprovação do usuário.

## 6. Regras para o auditor
- Somente leitura. Não editar nenhum arquivo fora de `auditoria/resultado/`.
- Não instalar, não alterar o mod, os saves, os executáveis, outros mods, o validador ou o repositório Git. Não fazer commit, push nem publicação.
- Não usar o cache do AutoTranslator como fonte.
- Não rodar o jogo.
- O pacote contém apenas textos do jogo e documentação do projeto; os caminhos locais com nome de usuário foram removidos.
  O envio desses textos ao provedor do modelo (OpenAI, via OpenCode) é uma decisão do usuário.

## 7. Prompt sugerido para o OpenCode
Ver `PROMPT-OPENCODE.md`.
