# Etapa 9 — primeiras correções e preparação dos lotes

## Escopo

Preparação local da fila de revisão e dos lotes prioritários. O trabalho usou o
banco da Etapa 7, os resultados da Etapa 8, o glossário de nomes e o glossário
de termos. Não houve nova auditoria das 82.103 entradas, não houve tradução por
modelo, não houve alteração dos JSON públicos e nada foi integrado.

A ferramenta `tools/etapa9.py` apenas lê o banco e escreve em diretório privado.
Ela reutiliza a classificação mecânica da Etapa 8 e não aprova nenhum texto.

## Fila de revisão

| Grupo | Itens | Originais distintos | Prioridade |
|---|---:|---:|---|
| Sinais de PT-BR | 49 | 14 | P2 |
| Traduções literais suspeitas | 20 | 18 | P1 |
| Resíduos públicos | 84 | 84 | P2/P3 |
| **Total** | **153** | **116** | |

Distribuição operacional:

- **20 P1**: correções literais claras, com proposta determinística baseada no
  glossário de nomes ou no inglês oficial.
- **49 P2**: 6 termos a verificar e 43 decisões de nome.
- **3 P2**: resíduos ativos (jurídico, roadmap e tutorial técnico).
- **81 P3**: 54 notas de patch históricas, 26 itens de questionário e 1 crédito
  de autor.

Cada item registra: tabela, ID, contexto, tipo, origem, original chinês, inglês
auxiliar, texto atual, recomendação, justificativa, checagens mecânicas e os
cinco estados de aprovação. A proposta é sempre uma sugestão; não é aprovação.

Critérios editoriais da revisão: português brasileiro natural, sem decalque do
chinês ou do inglês; ambientação Xianxia preservada; termos do glossário
respeitados quando o contexto exigir; nomes próprios decididos por política, não
por substituição automática; tags, números e variáveis intactos.

## Sobreposições e economia

- Nenhum ID é compartilhado entre fila de revisão, resíduos, lote de 932 e lote
  de 65.
- Os 69 itens PT/literal correspondem a 32 originais distintos. Oito grupos
  repetidos concentram 45 IDs; uma decisão de nome pode cobrir várias entradas.
- Os 932 itens correspondem a 573 originais distintos; 359 IDs repetem um
  original já presente no lote.
- Os 65 itens em chinês são todos originais distintos.
- Os 84 resíduos são todos originais distintos.
- 45 dos 65 itens em chinês também têm aviso histórico de destino vazio. O
  aviso permanece; a tradução futura não o encerra automaticamente.
- As 3 exceções `C4_C4b_pendente_de_jogo` continuam preservadas.

## Lotes futuros

### 932 entradas iguais ao inglês oficial

| Sub-lote | Entradas | Originais distintos | Leitura |
|---|---:|---:|---|
| Prosa e conteúdo funcional | 233 | 161 | prioridade alta |
| Interface | 74 | 66 | revisar antes de traduzir |
| Nomes e desconhecidos | 625 | 373 | decisão de política de nomes |

Os 625 nomes não são automaticamente prosa para tradução em massa. Muitos são
nomes próprios repetidos, com forma atual em pinyin. A decisão de localizar ou
manter o pinyin precisa vir antes da tradução.

### 65 entradas ainda em chinês

| Sub-lote | Entradas | Originais distintos | Leitura |
|---|---:|---:|---|
| Notas de patch | 64 | 64 | histórico; menor prioridade |
| Outros | 1 | 1 | revisar contexto |

### Fora dos lotes de prosa

- 291 nomes confirmados no glossário, na forma inglesa/pinyin.
- 67 nomes/pinyin sem confirmação no glossário.
- 9 textos latinos sem sinal claro de PT-BR.
- 7 rótulos/códigos curtos.

Esses grupos exigem decisão de política de nomes ou revisão de rótulo, não
tradução de prosa em massa.

## Terminologia por contexto

Nove termos simples do glossário apresentaram divergência detectável entre o
termo chinês no original e a forma esperada no destino. O resultado foi agrupado
por contexto: notas de patch, diálogo, item, interface, questionário, missão,
habilidade, nome e outros.

O arquivo traz a contagem por grupo de contexto e por contexto exato, para que a
decisão não seja tomada a partir de uma contagem agregada. O agrupamento deixa
claro que:

- notas de patch históricas concentram parte das divergências e não devem
  orientar substituição global;
- diálogo e interface podem usar variantes naturais que precisam de decisão
  editorial;
- a mesma forma esperada pode ser obrigatória em um contexto e inadequada em
  outro.

Nenhuma substituição foi aplicada.

## Verificação local

Checagens mecânicas executadas em todos os 153 itens:

| Checagem | Falhas |
|---|---:|
| Tags/variáveis | 0 |
| Placeholders | 0 |
| Números | 29 |
| Destino com CJK | 84 |
| Tamanho fora da faixa | 11 |
| Conflito com termo do glossário | 0 |

As 29 falhas de números são quase todas notas de patch com datas em formato
diferente; são candidatas a falso positivo, não prova de erro. As 84 falhas de
CJK são os próprios resíduos públicos. A checagem não verifica sentido,
naturalidade ou ambientação.

## Governança

`validacao.json` confirma que os 153 IDs existem, os originais conferem e não há
duplicidade. Isso é **validação estrutural da fila**, não validação linguística.

Estados usados:

- **Estruturalmente validado:** referências e unicidade da fila.
- **Linguisticamente revisado:** pendente para todos os itens.
- **Aprovado por humano:** pendente para todos os itens.
- **Autorizado para integração:** não.
- **Testado dentro do jogo:** não.

## Decisões pendentes

1. Política de nomes: manter tradução semântica atual ou adotar a forma do
   glossário.
2. Tratamento das notas de patch históricas: traduzir, congelar ou remover.
3. Prioridade do questionário de hardware (`wenjuan`).
4. Revisão jurídica do texto de `mod_tiaokuan`.
5. Autorização para revisão humana ou tradução por modelo externo.

## Reprodução

```text
python -B tools/etapa9.py preparar --db <privado>/memoria.sqlite3 \
  --saida <privado>/TraduTale-Etapa9-Revisao
```

O diretório de saída contém a fila em JSON e TSV, os lotes futuros, a
terminologia por contexto, as sobreposições, o resumo e a validação. Nada disso
autoriza integração.
