# Etapa 19 — Validação final da candidata 1.1

**Estado:**
- a v5 está **instalada** em caráter experimental (05/12), com autorização do usuário;
- a candidata v6 tem 11 correções e está **preparada, não instalada**: aguarda autorização;
- os testes no jogo estão pendentes;
- nada foi publicado.

## 1. Reauditoria da v5 (resumo)
- **Decisões:** das 170, 165 aceitas, 1 regressão pequena (38311) e 4 dúvidas (52211, 52222, 53122, 53130).
- **Ações obrigatórias:** das 44, 36 confirmadas, 2 exceções aceitas (A04 26869, A11 20377), 4 parciais (A08, A45, A46, A52) e 2 abertas (A31 13771, A59 37299).

## 2. Instalação da v5
Procedimento:
1. Jogo fechado: nenhum processo sob a pasta do jogo.
2. Os 23 hashes do pacote foram conferidos.
3. Os scripts `instalar-v5.ps1` e `reverter-v5.ps1` foram revisados.
4. O script de instalação:
   1. conferiu se o mod estava na v4;
   2. fez o backup completo de `Mod_a21Qjs` e o verificou arquivo a arquivo (7 arquivos, igual a `hashes-mod-depois-v4.sha256`);
   3. trocou só LocalText e RoleLogLocal.

Depois da instalação:
- LocalText `0fc3d780…` e RoleLogLocal `e13f8b83…`, iguais à v5.
- BattleSkillPrefixName, ItemProps, TaskBase, `ModExportData.cache` e ModAssets estão com hash idêntico ao de antes.
- Os 3 arquivos de tradução decodificam igual à leve v5.
- O ID do mod está preservado: o nome da pasta e o `.cache` não mudaram em nenhum byte.
  O teste de substring "a21Qjs" no `.cache` dá falso porque o arquivo é codificado; isso já era assim na v4.
- A reversão é por `reverter-v5.ps1`.

## 3. Pendências investigadas
| Pendência | Evidência | Resultado |
|---|---|---|
| **52211/52222: escopo de 所有资质** | No DLC, 资质 nomeia exatamente 12 campos do painel: os 6 de arma (50726–50731 `*zizhi`) e os 6 de Raiz (50732–50737 `*zizhi`). Vida, Ataque, Defesa e Esquiva têm chaves próprias, sem `zizhi`. As variáveis usam o mesmo prefixo `bas` para armas (`basUp`, `bladeBasUp`) e para Raízes (`basFireUp`, `210131_bas` = 所有灵根), e 44101 é `basAllUp`. No jogo principal, 资质 também se divide em 功法资质 e 灵根资质 (407–409). | **Resolvido.** v6: "Todos os Atributos de arma e todas as Raízes" / "os Atributos de arma e as Raízes funcionam com apenas X%". 51411 (所有功法资质 `wpBasUp`) foi alinhado para "Todos os Atributos de arma" (como 12390 全武器资质). Confirmação de comportamento: T1. |
| **38311: dono do atributo** | Linhas irmãs: 38241 (`自身最高战斗资质`), 38244/38245 (`自身每有1000点念力/灵力上限`). Foco e Energia Máxima são atributos do jogador, então 自身 = o jogador. A regressão da v5 era o possessivo "seu", ligado ao alvo. | **Resolvido.** v6: "calculado pelo atributo de habilidade mais alto que você tiver". |
| **13771: elixir do Núcleo Dourado G5** | 14328 (`必要材料：三花丹`), a receita 6051501 (`三花丹…突破至五品金丹`) e o diálogo 8394 indicam que o G5 exige o **Elixir das Três Flores**. A fonte repete `{itemLink1011531}` (六品云中丹, Elixir das Nuvens G6). O equivalente G6 das Três Flores é 1011541 (a G4 usa 1011531 com "ou mais alto"). | **Resolvido; o defeito é da fonte.** v6 usa `{itemLink1011541}` com a exceção estrita `FONTE_CORRIGIDA`. Confirmação na tela de Avanço: T7. |
| **51774: Agilidade (速度)** | O painel do DLC não tem atributo "速度": só 攻击速度 (50739) e 移动速度 (50742). Na mesma família de Habilidades Mentais (116xx, Madeira), 11605 usa 攻击速度 explicitamente, e a variável `11612_one` não diz nada. | **Não resolvível estaticamente; não inventado.** Mantido "Agilidade" (PROV). Teste T2 (painel antes e depois de comprar "sino de vime"). |
| **37299: `<r>…</g>`** | O par é incoerente no chinês e no inglês. Pelo ensaio da reauditoria, a regra de inventário impedia a correção. | **Preparado.** v6 fecha com `</r>`, com a exceção estrita por assinatura. Renderização: T9. |
| **Regressão pequena (38311)** | Ver acima. | Corrigida na v6. |
| **53122 (Wuluo)** | O inglês oficial explicita a cura: Wuluo recupera Vida igual a 7% do dano da invocação. O chinês 可为武罗吸血7% é compatível. | v6: "sempre que causa dano, Wuluo recupera Vida igual a 7% desse dano". T5. |
| **53130 (rede elétrica)** | O chinês tem um verbo faltando (`并周围的敌人`). O inglês afirma dano e expansão a cada ocorrência, mas o chinês não confirma a expansão. | Mantido "atinge" (sem inventar dano nem expansão). T4 decide. A v6 só renomeia a habilidade (53115). |
| **53466 (fases)** | `关卡超过10` = fase acima de 10. Não se sabe se a fase conta como atingida ou concluída. | v6: "estar acima da fase 10 ao fim da campanha" (literal, sem decidir). O item desbloqueado é a Túnica Cerúlea (52113). T3. |
| **13773 (四种, três métodos)** | O chinês anuncia quatro e lista três; o inglês e o PT dizem três. | Sem mudança; não se inventa um quarto método. T8. |
| **32728 ({#kong})** | É igual ao inglês oficial; a chave está vazia. | Sem mudança. T11. |
| **Trocas de `<size>`/`<space>`** | São herdadas: um espaço entre `</voffset>` e `<space>`. | Sem mudança. T10. |

Também corrigido, por coerência:
- 14328: "Elixir das Três Flores", igual ao nome do item;
- 53115/53188: os nomes das habilidades passam a bater com os destinos 52022/52018 ("Barragem Trovejante", "Forma Emplumada") e com o inglês oficial.

## 4. Validador
- **Exceção nova.** `FONTE_CORRIGIDA` é uma exceção estrita por assinatura de [inglês, chinês, destino]. Só vale para LocalText 13771 e 37299, e só com o texto exato.
- **Testes novos:**
  - o texto exato vira `excecao`;
  - outro texto no mesmo ID, ou o mesmo texto em outra tabela, continua `critico`;
  - a lista registrada está travada.
- **Sem efeito na v5.** O relatório da v5 com o validador novo é idêntico ao anterior.

## 5. Observações novas (fora do escopo congelado; não alteradas)
- **Destinos do DLC (`fateDesc`) com tradução fraca.** Vêm da 1.0, com o mesmo padrão de A09:
  - 52028–52036 ("Cada lança terá…", "Palm", "Fiery Flame", "Lightning");
  - 52203 ("pode invocar dano");
  - 52212 (frase quebrada).
- **Nomes das habilidades supremas do DLC:** 53116, 53117 ("Cogumelo Vermelho Skyfall", com resíduo em inglês), 53118, 53189.
- **Rótulos de interface:**
  - 37320 "Custo de Fundição" (施法消耗);
  - 39924 "Cobrar" (仙法蓄力时间);
  - 52354 "Poderes mágicos" (神通, na seleção de personagem do DLC).

  Recomendação: decidir se entram na 1.1 como um lote pequeno ou ficam para depois.

  **Atualização:** o usuário autorizou estes itens; foram tratados no lote de acabamento (`docs/etapa19-acabamento.md`). 53116, 53118 e 53189 seguem fora.

## 6. Fora do escopo (não feito)
- Instalar a v6.
- Novos lotes de tradução.
- Os 201 inconclusivos de baixo risco, que seguem na fila.
- Push, merge ou publicação.
