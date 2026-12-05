# Tale of Immortal: Tradução PT-BR

Tradução para o português do Brasil de **Tale of Immortal** (鬼谷八荒), feita como mod pelo sistema oficial de mods do jogo.

Interface, itens, habilidades, destinos, missões, diálogos de história e o registro de vida dos NPCs.

> **Versão atual: v1.1 RC1 (candidata à 1.1).** A branch `main` contém os arquivos de tradução da v1.1 RC1.
> - **Pré-lançamento:** [**v1.1.0-rc.1**](https://github.com/ViktorHSO/TraduTale-PTBR/releases/tag/v1.1.0-rc.1) na aba Releases. Traz melhorias significativas em relação à 1.0; o que mudou está em [`CHANGELOG.md`](CHANGELOG.md).
> - **Versão estável:** [**v1.0.0**](https://github.com/ViktorHSO/TraduTale-PTBR/releases/tag/v1.0.0), que continua disponível para quem preferir ou quiser voltar.
> - Os testes finais dentro do jogo estão em andamento, então alguns textos da RC1 ainda podem mudar até a 1.1 estável.
> - Encontrou um problema? Relate na aba [Issues](https://github.com/ViktorHSO/TraduTale-PTBR/issues).

## Instalação

1. Baixe o `.zip` na aba [**Releases**](https://github.com/ViktorHSO/TraduTale-PTBR/releases): o da v1.1.0-rc.1 (pré-lançamento) ou o da v1.0.0 (estável).
2. Extraia a pasta `Mod_a21Qjs` dentro de `ModExportData`, na pasta de instalação do jogo:
   ```
   <pasta do jogo>\ModExportData\Mod_a21Qjs\
   ```
3. Abra o jogo e ative o mod em **Mods Locais**.
4. Deixe o idioma do jogo em **English**. O mod substitui os textos em inglês pelo português.
5. Reinicie o jogo.

## Observações

- Alguns textos ficam fora das tabelas do jogo, dentro do próprio código ou de certos eventos. Esses podem continuar em inglês.
- Se você usa outro mod que altera textos, ele pode sobrescrever parte da tradução, conforme a ordem de carregamento.
- Achou um erro de tradução? Abra uma [Issue](https://github.com/ViktorHSO/TraduTale-PTBR/issues) dizendo onde o texto aparece (ou mande um print).

## Arquivos deste repositório

| Arquivo | Conteúdo |
|---|---|
| `ModExcel/LocalText.json` | Interface, itens, habilidades, diálogos de história, missões e destinos |
| `ModExcel/RoleLogLocal.json` | Registro de vida, falas de NPC, eventos e histórias de região/DLC |
| `ModExcel/BattleSkillPrefixName.json` | Partes dos nomes de técnicas gerados aleatoriamente |
| `ModExcel/ItemProps.json`, `ModExcel/TaskBase.json` | Arquivos do projeto com os valores originais do jogo (não alteram nada) |

Esses são os arquivos-fonte do projeto no editor de mods. Para jogar, use o mod exportado da aba Releases.

Para quem desenvolve: `tools/` traz o QA estrutural (`translation_qa.py`), a construção reprodutível (`hibrida.py`) e a codificação do formato exportado (`exportacao.py`). Os testes ficam em `tests/` e as decisões de cada etapa em `docs/`. Para rodar os testes:

```
python -B -m unittest tests.test_translation_qa tests.test_lotes tests.test_memoria tests.test_etapa8 tests.test_etapa9 tests.test_exportacao tests.test_hibrida
```

## Créditos

Tradução: **ViktorHSO** · https://github.com/ViktorHSO/TraduTale-PTBR

Tale of Immortal é propriedade da Lightning Games. Este é um projeto de fãs, sem ligação oficial com o estúdio.
