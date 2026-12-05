# Etapa 7 — memória de tradução e triagem

## Escopo

Implementação local, sem modelos, sem rede e sem alteração dos JSON públicos.
O banco SQLite fica em um diretório privado fora do Git
(`<privado>/TraduTale-Etapa7-Memoria/`),
fora do Git.

## Uso

```text
python -B tools/memoria.py init --db <privado>\memoria.sqlite3
python -B tools/memoria.py importar --db <privado>\memoria.sqlite3 --fontes <privado>\fontes.json
python -B tools/memoria.py triar --db <privado>\memoria.sqlite3 --nomes <cofre>\03_GLOSSARIO_NOMES.tsv
python -B tools/memoria.py avisos --db <privado>\memoria.sqlite3 --qa-json <QA>\publica-sem-mudanca.json
python -B tools/memoria.py relatorio --db <privado>\memoria.sqlite3 --saida <privado>\relatorio
python -B tools/memoria.py verificar --db <privado>\memoria.sqlite3
```

As etapas registram índice e estado em `execucao`; podem ser retomadas após
interrupção. `aprovacoes` e os gatilhos SQLite protegem traduções aprovadas.
Nenhuma entrada é automaticamente marcada como revisada ou aprovada.

## Estrutura

`fontes`, `entradas`, `traducoes`, `aprovacoes`, `historico_aprovacoes`,
`alteracoes_originais`, `triagem`, `fila_avisos`, `execucao`,
`reaproveitamento` e `memoria_textual`.

O reuso exato só é classificado como recuperável quando o hash do original
coincide. Quando o mesmo texto aparece em contextos distintos, a ferramenta
marca ambiguidade e bloqueia o reuso automático.

## Execução desta etapa

- Importadas 82.103 linhas das três tabelas originais.
- Fontes importadas: pública do checkout, comunitária, histórico do editor e
  dicionários manuais de runtime.
- Triagem determinística do universo omitido: 2.142 linhas com conteúdo não
  vazio após excluir placeholders puros e conteúdo exclusivamente numérico.
- O pedido histórico menciona 2.151; a diferença de 9 será mantida como
  discrepância de auditoria, não preenchida por inferência.
- 1.440 traduções foram classificadas como recuperáveis; 702 não necessitam de
  tradução segundo regras mecânicas. Nenhuma foi aprovada automaticamente.
- Foram detectados 10.638 textos de tradução repetidos em mais de uma entrada;
  970 grupos de original se repetem, e 295 atravessam contextos distintos,
  portanto o reuso automático permanece bloqueado nesses grupos.
- 129 avisos e 3 exceções foram copiados para fila separada, sem correção.

Os resultados detalhados estão em `relatorio/relatorio-etapa7.md` na pasta
privada. Os 2.142 itens não são autorização para tradução efetiva.

> **Correção da Etapa 8:** `recuperavel` significa apenas “texto não vazio com
> hash igual ao original”, não tradução PT-BR. A auditoria de confiabilidade
> mostrou que 932 das 1.440 são o inglês oficial, 291 são nomes confirmados no
> glossário, 49 têm sinais de PT-BR, 20 são literais suspeitos e 65 seguem em
> chinês. Ver `docs/etapa8-recuperacao-auditoria.md`.

## Modelos investigados

- **DeepSeek V4.1 Flash Free:** candidato provisório aprovado pelo usuário para
  tradução e revisão independentes. Isso não autoriza texto real: a política de
  retenção/treinamento do provedor precisa ser confirmada para o endpoint
  específico.
- **MiMo V2.6 Flash Free:** permanece restrito a sintéticos, conforme decisão
  da Etapa 6.
- **Qwen3-8B local:** candidato principal para teste local futuro; o cartão
  oficial indica 8,2B parâmetros e suporte a runtimes locais. Em quantização
  de 4 bits é a faixa plausível para a RTX 4060 Ti de 8 GB, com contexto
  conservador.
- **Gemma 3 4B local:** alternativa leve para triagem/revisão; cabe com folga
  maior em quantização, mas deve ser avaliada quanto a chinês, PT-BR e licença
  do modelo.
- **Mistral Small 3.1 24B:** não é adequado para 8 GB; a quantização Q4 exige
  mais memória que a placa disponível.

Nenhum runtime foi instalado e nenhum modelo foi baixado. A cláusula pública
dos Termos do OpenCode que proíbe extração automática de dados/Output continua
impedindo uma fila automatizada em escala sem esclarecimento.
