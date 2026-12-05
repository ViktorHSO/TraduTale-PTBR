# Etapa 19 — Candidata final v6.1 (RC1) da versão 1.1

**Estado:**
- a RC1 está **instalada em caráter experimental** (05/12), com autorização do usuário;
- os testes no jogo estão pendentes;
- nada foi publicado.

## 1. Revisão independente da v6
| Resultado | Quantidade | IDs |
|---|---|---|
| Aceitas | 57 de 59 | — |
| Regressão pequena de consistência | 1 | 52016 |
| Inconclusiva | 1 | 51971 |

A nota no mesmo recorte de 59 registros subiu de 6,7 (v5) para 8,6 (v6). A revisão não recomendou rejeitar nenhum registro.

## 2. Correção pontual (RC1)
- **52016** (`fateDesc100034`): "uma Sombra Inflexível" passa a "um Espírito Inflexível". Motivo:
  - 不屈之影 só aparece em 52016 e no título 51906 (`fateName100034`, "Espírito Inflexível");
  - o inglês oficial usa "Unyielding Spirit" nas duas linhas;
  - é a mesma entidade, então vale a nomenclatura já estabelecida.
- **51971 não foi alterado.** O chinês (`次数达到…次`) não prova que o contador reinicia; o caso vai para o teste B2 do roteiro.

## 3. Validação
- **Construções:** 2 independentes, idênticas byte a byte.
- **QA:** 0 críticos; 124 avisos; 5 exceções; 106 infos. As ocorrências são idênticas às da v6 reauditada.
- **Testes:** 54/54.
- **Checagem extra:** só 13771 e 37299 divergem do chinês, por desenho. As assinaturas de `FONTE_CORRIGIDA` continuam válidas, porque os textos não mudaram.
- **Manifesto:**
  - diferença para a v5 = 59 decisões, só em LocalText;
  - diferença para a v6 reauditada = só o 52016, no texto e no `motivo` do manifesto; o lote é idêntico;
  - o codificado decodifica igual à leve.
- **Identificação:** a RC1 tem scripts próprios (`instalar-v6.1-rc1.ps1`, `reverter-v6.1-rc1.ps1`, `conferir_instalacao_rc1.py`) e hashes próprios (`hashes-v6.1-rc1.sha256`). A v6 reauditada está arquivada sem alteração em `_arquivados/v6-reauditada`, com os 20 hashes conferidos.

## 4. Instalação experimental
1. O jogo estava fechado: nenhum processo sob a pasta do jogo.
2. O script fez o backup completo da v5 e o verificou arquivo a arquivo (7 arquivos, iguais aos hashes da v5).
3. Trocou **só** `LocalText.json`: `0fc3d780…` → `dd4ac36a…`.

Depois da instalação:
- Os 3 arquivos de tradução decodificam igual à leve RC1 (51.980 / 26.335 / 400 registros).
- RoleLogLocal, BattleSkillPrefixName, ItemProps, TaskBase, `ModExportData.cache` e ModAssets estão com hash idêntico ao de antes.
- O nome da pasta e o `.cache` estão inalterados, então o ID do mod está preservado.
- Nenhum outro mod, save ou executável foi tocado.
- A reversão é por `reverter-v6.1-rc1.ps1`, que volta à v5.

## 5. Roteiro definitivo
O `ROTEIRO-TESTES-1.1.md` foi reorganizado em três categorias:
- **A:** Enciclopédia e menus;
- **B:** situações de combate;
- **C:** progressão e missões.

Cada teste separa **[TEXTO]** de **[MECÂNICA]** e diz o caminho, o resultado esperado e a evidência a coletar. Nenhum teste fica aprovado sem evidência.

Todas as pendências anteriores (T1–T13 e as conferências da v5) foram preservadas. Há um teste novo, **B2** (o contador da fênix, 51971).

## 6. Fora do escopo
- Novas revisões linguísticas.
- 53116, 53118 e 53189.
- Os 201 inconclusivos.
- Push, merge ou publicação.
- A versão pública 1.1, que aguarda os resultados dos testes do usuário.
