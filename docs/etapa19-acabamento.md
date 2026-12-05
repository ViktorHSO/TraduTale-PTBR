# Etapa 19 — Lote de acabamento da candidata 1.1

**Estado:**
- a candidata v6 está **preparada, não instalada**: aguarda a revisão independente e a autorização;
- a v5 continua instalada;
- nada foi publicado.

## 1. Escopo autorizado
O usuário autorizou correções pontuais, conferidas no chinês original (o inglês oficial serviu de complemento):
- **Destinos do DLC** semanticamente errados, incluindo 52028–52036, 52203 e 52212, e as recorrências diretas confirmadas;
- **Nomes de habilidades do DLC** com inglês residual;
- **Rótulos errados** ("Custo de Fundição", "Cobrar", "Poderes mágicos").

Fora do escopo: diálogos, narrativa, nomes cosméticos, notas de patch e qualquer substituição global.

## 2. Resultado
**48 registros novos** de LocalText em `docs/etapa19-decisoes.json`. Somados aos 11 da Etapa 19, são **59 no total**.

| Grupo | IDs | Problema típico na v5 |
|---|---|---|
| Destinos `X法资质…每点…可使` | 52028–52030, 52032–52034, 52036, 52037, 52203 | "Cada lança terá X% do seu alcance" (sentido invertido); "Palm", "Fiery Flame" e "Lightning" em inglês; "pode invocar dano". Padronizados pelo modelo 52031: "Atributo de X … Cada ponto … concede …". |
| Destinos com erro de sentido | 51973, 52208, 52217, 52225, 52212, 52213 | 51973 com os tokens de limiar invertidos; 52208 com 抗性 traduzido como "força física"; 52217 com 当康 lido como "quando Kang"; 52225 com 修为 como "reparo"; 52212 com a frase quebrada e sem o `%`; 52213 com "dano do invocador". |
| Destinos com frase quebrada ou termo fora do glossário | 51971, 51975, 51977, 51981, 51982, 51985, 51987, 51989, 51995, 51998, 51999, 52001, 52002, 52010–52012, 52015, 52016, 52040, 52204, 52206, 52209, 52214, 52215, 52218, 52219, 52226 | "espadas Daofei" (道 + 飞剑); "yards" e "HP" em inglês; "Raiz do espírito da madeira"; verbos no lugar de rótulos ("esquive-se, resista"); "punho de colapso" em vez de Punho Quebra-Colinas. |
| Nomes com inglês residual | 53117, 53106 | "Cogumelo Vermelho Skyfall" → "Chuva de Cogumelos Rubros"; "…de Night Rain" → "…de Chuva Noturna". |
| Rótulos | 37320, 39923, 39924, 52354 | "Custo de Fundição" → "Custo de lançamento"; "Recarrega:" → "Recarga:"; "Cobrar:" → "Tempo de carregamento:"; "Poderes mágicos" → "Habilidade Suprema" (神通 DEF). |

Cada decisão tem justificativa e evidência no campo `motivo`, com os IDs relacionados que confirmam o termo: 51621 jardas, 39473 Rainha das Fadas das Flores, 51769 Ferrão Venenoso, 51474 Vento da Palma, 50818 Execução, 51539 Raio de coleta, 18527 tempo de carregamento, 52240 Chuva Noturna.

Recorrências verificadas e **não alteradas**, porque já estão corretas:
- 20389 "Custo:";
- 41575 "Recarga de Arte Celestial";
- os demais 蓄力时间 ("Tempo de carregamento/carga").

## 3. Investigação 51763/51765
**Não houve perda de conteúdo.** A v5 tem as duas linhas de cada texto:
- 51763: "Dano … / Máximo de Pequenas Fadas das Flores …";
- 51765: "Chance de Crítico … / Dano das invocações …".

O falso alarme veio de um filtro de linha na inspeção. Nada foi corrigido.

## 4. Validação
- **Construções:** 2 independentes, com saída idêntica.
- **QA:** `integravel` = sim; 0 críticos; 124 avisos; 5 exceções; 106 infos. O conjunto de ocorrências é **idêntico** ao da v6 inicial.
- **Testes:** 54/54.
- **Checagem extra:** tokens, tags, números e glossário dos 59. Só 13771 e 37299 divergem do chinês, por desenho.
- **Manifesto:** a diferença para a v5 instalada é exatamente igual às 59 decisões. RoleLogLocal e BattleSkillPrefixName estão idênticos; o codificado decodifica igual à leve.
- **Exceções estritas (teste de mutação):** alterar o link de 13771, uma palavra de 37299 ou a tag de 37298 gerou `critico` (`placeholders`, `inventario_tags`, `aninhamento`).
- **Assinaturas:** os textos de 13771 e 37299 não mudaram neste lote, então as assinaturas de `FONTE_CORRIGIDA` continuam válidas.

## 5. Pacote e testes
- **Pacote:** `TraduTale-Etapa19-Candidata`. A build anterior está arquivada em `_arquivados/v6-inicial`, com os hashes conferidos.
- **Revisão independente:**
  - `reauditoria/PROMPT-REVISAO-V6.md`;
  - `reauditoria/revisao-v5-v6.jsonl` (chinês, inglês, v5, v6, justificativa e evidência).
- **Roteiro:** T10 foi atualizado; T12 (destinos) e T13 (nomes e rótulos) são novos.

## 6. Fora do escopo (não alterado)
- 53116 "Corpo Profundo Sangue Verdadeiro", 53118 "Verdadeiro Diabo" e 53189 "Espírito de batalha Haoyu" (também citado em 52019). São nomes fracos, mas sem inglês residual.
- Os 201 inconclusivos.
- Push, merge ou publicação.
