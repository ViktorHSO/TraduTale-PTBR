# Etapa 11 — tradução em escala

## Marco atual

A Etapa 11 já trabalhou **118 originais distintos**. Os lotes novos permanecem
separados para aprovação conjunta:

| Lote | Originais | Estado |
|---|---:|---|
| Resíduos e prosa | 26 | aprovação pendente |
| Prosa/interface 1 | 25 | aprovação pendente |
| Prosa/interface 2 | 40 | aprovação pendente |

Os 63 registros aprovados da Etapa 10 continuam fora dos JSON públicos.

## Decisões consolidadas

- `武罗` → **Wuluo**;
- `刑天舞干戚` → **Dança de Xingtian com Escudo e Machado** em habilidade;
- `阿夸` → **A Kua**, com padronização contextual autorizada, sem substituição
  global indiscriminada.

## Qualidade e segurança

As propostas foram traduzidas diretamente do chinês, com inglês auxiliar.
Validadores registraram 0 falhas de tags, números, placeholders, quebras de linha
ou conflitos de glossário. Há 1 CJK intencional em caminho de pasta técnica.

O texto jurídico, questionários e notas de patch continuam fora do escopo.
Nenhum JSON público foi alterado, nenhuma tradução foi instalada e nenhum teste
no jogo foi executado.

## Integração futura

Será preparado staging privado somente com traduções aprovadas, usando cópias das
tabelas, backups verificáveis e `translation_qa.py` em modo lote. A integração
não foi executada.
