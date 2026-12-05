# Etapa 10 — revisão linguística e primeiro lote

## Escopo

Primeiro lote de correções concretas após a fila da Etapa 9. Foram revisados
20 registros P1 (18 originais distintos) e 43 registros de decisão de nome
(9 nomes), totalizando 63 propostas sobre 27 originais distintos.

Nenhum JSON público foi alterado, nenhuma proposta foi integrada e nenhum texto
foi enviado a outro provedor. A revisão ocorreu na sessão autorizada, com o
modelo indicado pelo usuário.

## Método

Para cada registro:

1. leitura do chinês original;
2. conferência do inglês apenas como auxiliar;
3. comparação com o texto atual e com o contexto da tabela;
4. consulta ao glossário de termos e ao glossário de nomes;
5. contagem das formas já usadas na memória pública, para medir divergência;
6. proposta com base editorial e justificativa;
7. checagem mecânica de tags, números, placeholders, CJK no destino e conflito
   de glossário.

O parecer registra aceite, aceite com correção ou decisão de nome aplicada.
Nenhum parecer equivale a aprovação humana.

## Resultados

| Lote | Registros | Originais distintos | Natureza |
|---|---:|---:|---|
| P1 — correções | 20 | 18 | atributo de sistema e nomes próprios |
| Nomes | 43 | 9 | alinhamento de nove nomes |
| **Total** | **63** | **27** | |

No lote P1, a maior parte dos registros era ruído de tradução automática em um
atributo de sistema já definido no glossário. A forma correta é a abreviação
consagrada, não a tradução literal do chinês. Os demais registros eram nomes
próprios traduzidos por sentido, com formas já consolidadas na memória pública.

No lote de nomes, a política híbrida foi aplicada assim:

- pessoas e nomes próprios em pinyin, sobrenome primeiro;
- criaturas pelo pinyin consagrado ou pelo nome oficial já usado na memória;
- espíritos de artefato em pinyin;
- prefixos de seitas geradas em pinyin;
- nome fixo de evento conforme o glossário;
- nenhuma substituição global.

## Divergências registradas

Três decisões de nome precisam de confirmação humana porque o glossário de nomes
e a memória pública apontam formas diferentes:

1. uma criatura tem forma portuguesa majoritária na memória, mas o glossário
   registra a forma inglesa;
2. outra criatura tem forma portuguesa majoritária, mas o glossário registra um
   decalque inglês;
3. uma terceira tem duas linhas no glossário, uma semântica e uma em pinyin.

As propostas adotam a forma mais natural em português e majoritária na memória,
com a divergência anotada para atualização futura do glossário. A decisão final
é humana.

## Validação

| Checagem | Falhas |
|---|---:|
| Tags e variáveis | 0 |
| Números | 0 |
| Placeholders | 0 |
| CJK no destino | 0 |
| Conflito com termo do glossário | 0 |
| Aviso de tamanho | 9 |

Os nove avisos de tamanho são dois no lote P1 e sete no lote de nomes: o
original tem dois ou três caracteres e a forma latina é mais longa. É artefato
da regra de proporção, não erro de tradução.

## Estados

| Estado | Situação |
|---|---|
| Tradução | proposta |
| Revisão linguística | revisada pelo agente |
| Validação estrutural | ok nos 63 registros |
| Aprovação humana | pendente |
| Integração | não autorizada |
| Teste no jogo | não testado |

`validacao estrutural ok` significa apenas que tags, números, placeholders e
referências conferem. Não significa aprovação linguística nem autorização de
integração.

## O que permanece fora deste lote

- As 69 entradas públicas que ainda usam tradução literal do atributo de sistema
  ficam para o lote de divergência terminológica contextualizada.
- As notas de patch históricas continuam congeladas.
- Os questionários `wenjuan` continuam fora do escopo prioritário.
- O texto jurídico `mod_tiaokuan` continua em fila separada.
- As 233 entradas de prosa e as 74 de interface são o próximo lote, depois da
  aprovação deste.
- Nada foi integrado ou testado no jogo.

## Próximo passo

1. Confirmar as três divergências de nome.
2. Aprovar, corrigir ou rejeitar as 63 propostas.
3. Preparar o lote seguinte com 3 resíduos ativos e as primeiras 20–25 entradas
   de prosa.
4. Só depois de aprovação humana e autorização específica, preparar a
   integração.

## Reprodução

Os arquivos do lote ficam no diretório privado da etapa, fora do Git:
`lote-01-p1.json/tsv/md`, `lote-02-nomes.json/tsv/md` e
`resumo-etapa10.json`. O relatório privado traz as strings reais e as
justificativas completas.
