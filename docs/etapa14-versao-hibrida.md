# Etapa 14 — versão híbrida (A instalada × B Experimental 01)

Estado: híbrida gerada e validada por script. **Instalada em 05/12** com autorização do usuário: só
`LocalText.json` e `RoleLogLocal.json` foram substituídos no mod, e os SHA-256 foram conferidos antes e depois.
Uma nova decodificação dos arquivos instalados é idêntica à leve híbrida. **Não testada no jogo.**
Saída privada: `TraduTale-Etapa14-Hibrida` (fora deste Git). Decisões: `docs/etapa14-decisoes.json`.

## Formato da exportação [V]
`excelEncrypt: true` (exportVer 13): cabeçalho fixo de 21 bytes + JSON UTF-8 somado (mod 256)
a uma chave fixa de 23 bytes. `tools/exportacao.py` decodifica/codifica; a ida e volta reproduz
byte a byte os 5 arquivos instalados. O editor não é necessário para atualizar só a tradução.

## As 30 "adições ausentes" [V]
O manifesto da Etapa 12 marcava 164 adições, mas o pacote tinha 134. Nas 30 restantes,
o texto aprovado é **idêntico ao inglês oficial** (Tushan Ru, Muke, Dangkang ×11, Lan You ×8,
Gudiao, Bajiao, Li, Zigu, Jianyi…). A geração leve (`scripts_root/light.py`) as omite
corretamente, e o jogo já mostra o texto oficial. O `anterior_publico` do manifesto veio de
`out/base_corrigido` (base antiga com tradução automática: "Raiz Ru", "Raso"…), não da
versão instalada. O cache do AutoTranslator não tem entradas para esses nomes, e o
`Endpoint=` está vazio. Nada a recuperar: recuperados 0, por desnecessário. As 60 "inalteradas"
seguem a mesma regra.

## Correções sobre B
- Revertidos ao oficial (= comportamento instalado): 12711 (`{#kong}`), 53688–53693 (G1–G6),
  13578–13583 (G6–G1, uso não verificado), RoleLog 10310976 (`承认。`, provável 承让).
- 26388 e 47075: `\n` literal → quebra real; barras do caminho duplicadas como no chinês.
- 8040: `Wuluo: ......` (glossário DEF).
- RoleLog 10303073: `Hehe, não estou com raiva.` (contexto de 10303072).
- 20377: fica o texto da base pública Git (igual a B; o instalado tinha o texto histórico).

## Validador
O `translation_qa.py` aprovava B porque: (1) só detectava `\ n`, não o `\n` literal; (2) aceitava
tokens iguais aos do chinês, e o 境 não tem `{#kong}`; (3) não conhecia rótulos de grau; (4) não
cruzava o manifesto com as saídas. Novos motivos: `quebra_literal`, `marcador_especial`,
`rotulo_grau` (crítico se novo, aviso se herdado) e `--manifesto` opcional (`manifesto_nao_aplicado`,
`manifesto_perdido_na_leve`, `manifesto_id_desconhecido`, aviso `manifesto_estado_incoerente`).
Sobre o B, o validador atual acusa 15 críticos. A híbrida passa com 0 críticos e `integravel: true`.
Dos 22 avisos novos, 20 vêm do oficial e não estão na leve. Os outros 2 já existiam na versão instalada: 32728 `Long` no lugar de
`{#kong}` e 54717 com o resíduo "Fire Valley".
Testes: 47/47 (34 anteriores + 6 de regressão do QA + 4 de `test_exportacao.py` + 3 de `test_hibrida.py`).

## Próximas prioridades (registradas; aguardam o teste da híbrida no jogo)
1. Padronização contextual de 武罗 "Jagu" → **Wuluo**.
2. Padronização contextual de 阿夸 "Agar" → **A Kua**.
3. Padronização contextual de 蛊雕 "Águia Demoníaca" → **Gudiao**.
4. Investigar o LocalText 32728 (`schoolNameSecond159`, `{#kong}` × "Long").
5. Corrigir pelo contexto o LocalText 54717 ("Fire Valley").
6. Resolver as ambiguidades restantes: 13578–13583 e RoleLog 10310976.

## Pendências [VERIFICAR]
- 13578–13583 (`itemLevelDesc` 凡品…仙品): o oficial usa G6…G1 invertido; confirmar onde aparece.
- 10310976: confirmar 承认/承让 no jogo; sugestão "Foi uma honra." / "Obrigada pela consideração."
- Glossário ainda não aplicado ao conteúdo existente (fora do escopo): 武罗 "Jagu" 44×,
  阿夸 "Agar" 71×, 蛊雕 "Águia Demoníaca" (44152, 46935).
- Herdados de A: 32728 (`schoolNameSecond159` 龙 → "Long"; o oficial usa `{#kong}`) e
  54717 ("{#areaName4}Fire Valley", inglês residual).
- Balanceamento: o mod instalado tem `TaskBase` rewardReputation 52 e `ItemProps` neutro;
  os valores 1200/20000 só existem no projeto do editor. A híbrida não altera esses arquivos.
