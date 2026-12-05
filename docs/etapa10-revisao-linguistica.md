# Etapa 10 — revisão linguística e lotes

## Escopo

Depois da fila da Etapa 9, a Etapa 10 passou a produzir propostas concretas. Esta revisão
cobriu três frentes:

| Lote | Registros | Originais distintos | Natureza |
|---|---:|---:|---|
| P1 | 20 | 18 | atributo de sistema e nomes próprios |
| Nomes | 43 | 9 | alinhamento de nove nomes |
| Resíduos e prosa | 26 | 26 | 2 resíduos ativos + 24 falas |
| **Total** | **89** | **53** | |

Nenhum JSON público foi alterado, nenhuma proposta foi integrada e nenhum texto foi enviado a
outro provedor. O texto jurídico do editor de MOD permanece na fila especializada e não foi
traduzido neste lote.

## Método

Para cada registro:

1. leitura do chinês original;
2. conferência do inglês apenas como auxiliar;
3. comparação com o contexto e com o texto atual;
4. consulta ao glossário de termos e ao glossário de nomes;
5. decisão editorial com base declarada;
6. checagem mecânica de tags, números, placeholders, CJK no destino e conflito de glossário.

A frequência de uma forma na memória pública foi usada para medir divergência, não como prova
de qualidade. A origem de cada forma foi rastreada: decisão do glossário, inglês oficial, tabela
de nomes ou herança da memória.

## Política de nomes revista

A política passou a distinguir três casos:

- **nome próprio de pessoa ou de espírito de artefato:** pinyin;
- **criatura mítica específica:** pinyin, preservando a identidade cultural chinesa;
- **espécie genérica:** tradução semântica.

Com isso, formas que eram apenas invenções do inglês oficial deixaram de ser tratadas como
decisão editorial. Duas espécies genéricas passaram a ter nome semântico; três criaturas míticas
específicas passaram a pinyin. Nenhuma substituição global foi feita: cada decisão vale apenas
para os IDs do lote.

O glossário recebeu uma seção nova separando **decisões** de **propostas pendentes de
confirmação**, para não confundir forma aprovada com forma herdada da memória.

## Resultados

No lote P1, a maior parte dos registros era ruído de tradução automática em um atributo de
sistema já definido no glossário. Dois casos exigiram investigação: um nome de espírito de
artefato que poderia ser função ou título, confirmado como nome próprio; e um nome de personagem
cuja forma em inglês era uma adaptação, não a romanização do chinês.

No lote de nomes, a revisão mudou cinco das nove decisões anteriores. As quatro formas já
aprovadas pelo usuário foram mantidas.

No lote de resíduos e prosa, dois resíduos ativos foram traduzidos. O terceiro é jurídico e
continua separado. As 24 falas escolhidas incluem as cinco linhas longas de lore; em várias
delas o inglês auxiliar estava desalinhado, e a tradução foi feita do chinês.

## Validação

| Checagem | Falhas |
|---|---:|
| Tags e variáveis | 0 |
| Números | 0 |
| Placeholders | 0 |
| Conflito com termo do glossário | 0 |
| CJK no destino | 1, intencional |
| Aviso de tamanho | 15 |

O único caso de CJK no destino é um caminho de pasta que precisa bater com o disco. Os avisos de
tamanho vêm de nomes curtos, de um roadmap e de uma linha longa de lore; não são erro estrutural.

## Estados

| Estado | Situação |
|---|---|
| Tradução | proposta |
| Revisão linguística | revisada pelo agente |
| Validação estrutural | ok nos 89 registros |
| Aprovação humana | pendente |
| Integração | não autorizada |
| Teste no jogo | não testado |

`Validação estrutural ok` significa apenas que tags, números, placeholders e referências
conferem. Não significa aprovação linguística nem autorização de integração.

## Pendências

1. Confirmar os cinco nomes de criatura reavaliados.
2. Confirmar a romanização do nome do gigante e autorizar a aplicação nas demais entradas.
3. Decidir um nome de personagem que hoje oscila entre a forma inglesa e uma forma pinyin.
4. Confirmar o título da história principal que hoje aparece como decalque do inglês.
5. As entradas que ainda usam tradução literal do atributo de sistema ficam para o lote de
   terminologia contextualizada.
6. Nomes derivados de criaturas (itens, sopros, espíritos) ficam fora deste lote, sem
   substituição global.

## O que permanece fora

- As notas de patch históricas continuam congeladas.
- Os questionários `wenjuan` continuam fora do escopo prioritário.
- O texto jurídico `mod_tiaokuan` continua em fila separada.
- As 233 entradas de prosa e as 74 de interface seguem como próximo trabalho, por lotes.
- Nada foi integrado ou testado no jogo.

## Reprodução

Os arquivos dos lotes ficam no diretório privado da etapa, fora do Git:
`lote-01-p1.json/tsv/md`, `lote-02-nomes.json/tsv/md`,
`lote-03-residuos-prosa.json/tsv/md` e `resumo-etapa10.json`. O relatório privado traz as
strings reais e as justificativas completas.
