# Etapa 19 — Encerramento temporário e ponto de retomada

**Retomada: terça-feira, 08/12/2026, pela homologação da v1.1 RC1.** Nada de novas traduções, auditorias ou melhorias até lá.

## Versão instalada (experimental)
**v1.1 RC1, build r2.** É a RC1-r1 com a linha de abertura (20377) atualizada.

| Arquivo do mod | SHA-256 |
|---|---|
| LocalText | `27908d3715855902dfcec6702b984b0537f2a009d73bf2cd6973e7f6017e8a61` |
| RoleLogLocal | `e13f8b83f832d2fddb5fe5e75a62d64efc7ea4828ff3f4007806e4a5864350e6` (= v5) |
| BattleSkillPrefixName | `fd790e39d5134c46f41aa147636c926006b1525632125da58931dcc8a73361f9` (= v5) |

ItemProps, TaskBase, `ModExportData.cache`, ModAssets e o ID do mod não foram tocados.

## RC1-r2: linha de abertura (20377)
- **Texto:** "TraduTale-PTBR — v1.1 RC1 · Tradução PT-BR por <g>ViktorHSO</g> · Atualizações: <g>https://github.com/ViktorHSO/TraduTale-PTBR</g>".
- **Disposição:** ficou em uma linha porque o campo original (`game_jiangkangzonggao`, o aviso da tela inicial) é de uma linha. O encaixe é conferido no teste A6.
- **Validador:** a abertura continua protegida por digest.
  - Fora do modo reprodução, só o texto RC1 exato (`OPENING["rc1"]`) é aceito, sobre a base pública 1.0 ou sobre a própria RC1.
  - Qualquer outro texto, inclusive o da 1.0, é `critico`. O modo reprodução não mudou.
  - Os testes positivos e negativos estão em `tests/test_translation_qa.py`; a suíte passou 56/56.
- **Validação:**
  - 2 construções idênticas; 0 críticos;
  - diferença para a RC1-r1 = só o 20377, nos dados, no manifesto e no lote;
  - diferença para a v5 = 60 decisões, só em LocalText.

## Repositório
| Ref | Commit | Estado |
|---|---|---|
| `main` / tag `v1.0.0` | `75993fc` | Intactas (versão pública 1.0). |
| `release/v1.1-rc1` | ver `git log` (antes deste documento: `68007cd`) | Enviada ao GitHub, sem force push, merge ou release. |
| `etapa19/validacao-final` | `126980a` | Só local; ancestral da release. |

**Conteúdo da release:**
- `ModExcel/` atualizado para a RC1: LocalText com 3.183 textos revisados, 89 novos e 3 de volta ao oficial; RoleLogLocal com 33 revisados e 67 novos. ItemProps e TaskBase não mudaram.
- `README.md` marca a versão como candidata experimental, e há um `CHANGELOG.md` novo.
- `tools/`, `tests/` e `docs/` vêm das etapas 7–19.

Antes do envio, o histórico foi varrido em busca de caminhos pessoais, e-mails, credenciais, saves e bancos SQLite: não havia nada.

## Testes pendentes (`ROTEIRO-TESTES-1.1.md`, no pacote da candidata)
| Categoria | Testes | Tipo |
|---|---|---|
| A: Enciclopédia e menus | A1–A6 | texto (A6 = linha de abertura) |
| B: combate | B1–B6 | mecânica: alcance dos atributos, fênix (51971), cura de Wuluo, rede elétrica (53130), "sino de vime", "Nirvana Oculto" |
| C: progressão | C1–C5 | fase 10/11, Elixir das Três Flores no Avanço, métodos de Alma Nascente, cor do 37299, nome de seita |

Nenhum teste conta como aprovado sem evidência.

## Decisões já aprovadas pelo usuário
- Instalações experimentais da v5, da RC1-r1 e da RC1-r2.
- Revisão independente da v6: 57 de 59 aceitas; a regressão do 52016 foi corrigida na RC1.
- Linha de abertura 20377 e mudança estrita da sua referência no validador.
- Push da branch `release/v1.1-rc1`.

Não existe aprovação linguística formal registrada.

## Reversão (jogo fechado; scripts no pacote da candidata)
- `reverter-rc1-r2.ps1`: volta à RC1-r1.
- `reverter-v6.1-rc1.ps1`: volta à v5.
- `reverter-v5.ps1` (pacote da Etapa 18): volta à v4.

## Próximas etapas
1. O usuário manda as evidências dos testes.
2. Ajustar só o que os testes comprovarem, como o 51971 e o 53130, e revalidar.
3. Com autorização, preparar a 1.1 pública: release, pacote exportado e merge na `main`.
