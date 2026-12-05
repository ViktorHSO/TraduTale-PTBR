# Matriz de resolução dos 65 achados — Etapa 18

| Achado | Tabela/ID | Sev. | Estado | Justificativa |
|---|---|---|---|---|
| A01 | LocalText 53322 | critica | corrigido | 次 conta ocorrências, não quantidade de dano/unidades. Recorrências confirmadas: 15321, 15461, 37566, 37577, 37585, 52009, 18252, 41821. |
| A02 | LocalText 53468 | critica | corrigido | 三种 conta tipos distintos (a 1.0 dizia “três tipos”); recorrências 53420/53440/53448/53449/53468 corrigidas juntas. |
| A03 | LocalText 29168 | alta | corrigido | O valor é um bônus extra da Chance de Crítico pós-Encantar; o texto agora o identifica como bônus. |
| A04 | LocalText 26869 | alta | rejeitado com justificativa | {0} é um reino (como em 26867 e 42749 “及以下”), não uma origem. “obtida em {0}” (no reino {0}) é a leitura correta; “obtida de {0}” sugeriria uma fonte. |
| A05 | LocalText 53465 | alta | corrigido | 结算时…达到N = atingir N (limiar mínimo). “pelo menos” evita ler como valor exato. Recorrências confirmadas: 53421, 53425, 53435, 53457, 53461, 53464. 53427 (100%) e 53472/53477 (contagem de campanhas) ficaram como estão: não há ganho. |
| A06 | LocalText 53459 | alta | corrigido | 结算时…达到N = atingir N (limiar mínimo). “pelo menos” evita ler como valor exato. Recorrências confirmadas: 53421, 53425, 53435, 53457, 53461, 53464. 53427 (100%) e 53472/53477 (contagem de campanhas) ficaram como estão: não há ganho. |
| A07 | LocalText 26867 | alta | corrigido | 以下 inclui o próprio reino {0}; “abaixo de” o excluiria. Adotado “de {0} ou inferior”. |
| A08 | LocalText 38311 | critica | corrigido | Contagem “mais de” corrigida. “Aptidão de Combate” rejeitada: 资质 = Atributo (DEF); 最高战斗资质 segue a convenção já usada em 38236/38240/38241 (“seu atributo de habilidade mais alto”). |
| A09 | LocalText 52031 | critica | corrigido | 拳法资质 = Atributo de Punho; 暴击概率 = Chance de Crítico (DEF). |
| A10 | LocalText 3661 | critica | corrigido | Cinco aberturas <g> fechadas com </r> passaram a <r>: os nomes do chefe e do local aparecem em vermelho, como no chinês. O inventário de tags agora é igual ao do chinês. |
| A11 | LocalText 20377 | alta | rejeitado com justificativa | A linha de abertura com os créditos da tradução é uma decisão do projeto, protegida pelo validador (digest abertura_protegida). Não é erro de tradução. |
| A12 | LocalText 29136 | critica | corrigido | 友方召唤物 = invocações aliadas (as invocações do próprio lado), não “unidades convocadas por aliados”. Mesmo modelo nos 8 talentos; recorrências 19366, 26781, 26782, 15465, 42998 e 53122 também corrigidas. |
| A13 | LocalText 29151 | critica | corrigido | 友方召唤物 = invocações aliadas (as invocações do próprio lado), não “unidades convocadas por aliados”. Mesmo modelo nos 8 talentos; recorrências 19366, 26781, 26782, 15465, 42998 e 53122 também corrigidas. |
| A14 | LocalText 29187 | critica | corrigido | 友方召唤物 = invocações aliadas (as invocações do próprio lado), não “unidades convocadas por aliados”. Mesmo modelo nos 8 talentos; recorrências 19366, 26781, 26782, 15465, 42998 e 53122 também corrigidas. |
| A15 | LocalText 27892 | media | corrigido | 暴击概率 = Chance de Crítico. Recorrência em 20 registros (27893, 29143, 30141…, 37644…) corrigida: 暴击率 = Chance de Crítico, 暴击倍率 = Dano Crítico. |
| A16 | LocalText 23608 | media | corrigido | 护心 = Resistência a Crítico (aprovado na Etapa 17). Editor de mods: baixa prioridade, mas sem risco. |
| A17 | LocalText 25881 | media | corrigido | Idem A16. |
| A18 | LocalText 38310 | alta | corrigido | “em leque” (扇形) e contagem de acertos críticos. “Aptidão de Combate” rejeitada como em A08. |
| A19 | LocalText 6204 | alta | corrigido | 闪现 = teleporte (como 6205). Ordem: duração ao fim. |
| A20 | LocalText 13376 | media | corrigido | 重新 = novamente. |
| A21 | LocalText 53466 | alta | pendente de validação | 关卡超过10: “ter passado de mais de 10 fases” e “estar além da fase 10” dependem de como o jogo conta a fase no fim da campanha. Validar no jogo. |
| A22 | LocalText 15688 | alta | corrigido | Melhoria opcional aceita: a v4 resumia e perdia a imagem do original. |
| A23 | LocalText 34473 | alta | corrigido | Melhoria opcional aceita: 道心 e 人中龙凤 restaurados. |
| A24 | LocalText 36865 | alta | corrigido | Melhoria opcional aceita: 运功 e 悟为道心 restaurados. |
| A25 | LocalText 16359 | media | corrigido | Nome de um caractere. Decisão por família para manter a coerência: 痕 = Marca (já usado em skill_name_second e ultimate_base_name; a 1.0 usava Marca), 仞 = Ren (valor da 1.0), 夺 = Arrebatamento, 川 = Rio, 岳 isolado = Montanha. |
| A26 | LocalText 6149 | media | corrigido | Proposta “Rastro” não adotada; usado “Marca” por coerência com a família. Nome de um caractere. Decisão por família para manter a coerência: 痕 = Marca (já usado em skill_name_second e ultimate_base_name; a 1.0 usava Marca), 仞 = Ren (valor da 1.0), 夺 = Arrebatamento, 川 = Rio, 岳 isolado = Montanha. |
| A27 | LocalText 32728 | media | pendente de validação | O oficial usa {#kong}; a chave existe e está vazia. Só o jogo mostra se o nome da seita sai completo. |
| A28 | RoleLogLocal 10440102 | baixa | corrigido | 无耻 = sem-vergonha (insulto), não lamento. |
| A29 | RoleLogLocal 9000677 | critica | corrigido | 甲一/巳六 são os rótulos do menu do quebra-cabeça (LocalText 42447 = A1, 42455 = f6). O lembrete tem de usar os mesmos rótulos. |
| A30 | LocalText 13735 | alta | corrigido | 鲮鱼 = Lingyu, como nas tabelas de nomes. |
| A31 | LocalText 13771 | critica | pendente de validação | O chinês repete {itemLink1011531} nas linhas 4 e 5; corrigir para {itemLink1011541} seria inventar um token. Mantido igual à fonte; validar no jogo qual item aparece. |
| A32 | LocalText 13773 | alta | pendente de validação | O chinês diz 四种 mas lista três métodos; a v4 diz “Três formas”. Validar no menu de Avanço antes de decidir. |
| A33 | LocalText 15321 | alta | corrigido | 次 conta ocorrências, não quantidade de dano/unidades. Recorrências confirmadas: 15321, 15461, 37566, 37577, 37585, 52009, 18252, 41821. |
| A34 | LocalText 22667 | alta | corrigido | 无法SL = salvar/recarregar não adianta (o resultado não muda), não “impossível salvar”. |
| A35 | LocalText 29036 | critica | corrigido | 友方召唤物 = invocações aliadas (as invocações do próprio lado), não “unidades convocadas por aliados”. Mesmo modelo nos 8 talentos; recorrências 19366, 26781, 26782, 15465, 42998 e 53122 também corrigidas. |
| A36 | LocalText 29048 | critica | corrigido | 友方召唤物 = invocações aliadas (as invocações do próprio lado), não “unidades convocadas por aliados”. Mesmo modelo nos 8 talentos; recorrências 19366, 26781, 26782, 15465, 42998 e 53122 também corrigidas. |
| A37 | LocalText 29072 | critica | corrigido | 友方召唤物 = invocações aliadas (as invocações do próprio lado), não “unidades convocadas por aliados”. Mesmo modelo nos 8 talentos; recorrências 19366, 26781, 26782, 15465, 42998 e 53122 também corrigidas. |
| A38 | LocalText 29827 | critica | corrigido | 友方召唤物 = invocações aliadas (as invocações do próprio lado), não “unidades convocadas por aliados”. Mesmo modelo nos 8 talentos; recorrências 19366, 26781, 26782, 15465, 42998 e 53122 também corrigidas. |
| A39 | LocalText 29839 | critica | corrigido | 友方召唤物 = invocações aliadas (as invocações do próprio lado), não “unidades convocadas por aliados”. Mesmo modelo nos 8 talentos; recorrências 19366, 26781, 26782, 15465, 42998 e 53122 também corrigidas. |
| A40 | LocalText 29311 | alta | corrigido | 突进或闪烁 = investida ou teleporte (闪现/闪烁 = teleporte, como em 6205 e 15433). |
| A41 | LocalText 29335 | alta | corrigido | 突进或闪烁 = investida ou teleporte (闪现/闪烁 = teleporte, como em 6205 e 15433). |
| A42 | LocalText 29347 | alta | corrigido | 突进或闪烁 = investida ou teleporte (闪现/闪烁 = teleporte, como em 6205 e 15433). |
| A43 | LocalText 20099 | media | corrigido | Nome de um caractere. Decisão por família para manter a coerência: 痕 = Marca (já usado em skill_name_second e ultimate_base_name; a 1.0 usava Marca), 仞 = Ren (valor da 1.0), 夺 = Arrebatamento, 川 = Rio, 岳 isolado = Montanha. |
| A44 | LocalText 20109 | baixa | corrigido | Nome de um caractere. Decisão por família para manter a coerência: 痕 = Marca (já usado em skill_name_second e ultimate_base_name; a 1.0 usava Marca), 仞 = Ren (valor da 1.0), 夺 = Arrebatamento, 川 = Rio, 岳 isolado = Montanha. |
| A45 | LocalText 52211 | alta | corrigido | Correção parcial: “aptidões” rejeitada (conflita com o DEF 资质 = Atributo). No modo DLC 资质 cobre os Atributos de arma e as Raízes (chaves D_playerInfo_*zizhi, p. ex. huozizhi = 火灵根); adotado “Atributos e Raízes”. |
| A46 | LocalText 52222 | critica | corrigido | Idem A45; “funcionam com apenas X% de eficácia” aceito. |
| A47 | LocalText 43900 | alta | corrigido | 会心倍率 = Dano Crítico; 护心倍率 = Redução de Dano Crítico (aprovação terminológica da Etapa 17). Recorrências 23609, 23610, 25882, 43899 corrigidas. |
| A48 | LocalText 31108 | alta | corrigido | 会心倍率 = Dano Crítico; 护心倍率 = Redução de Dano Crítico (aprovação terminológica da Etapa 17). Recorrências 23609, 23610, 25882, 43899 corrigidas. |
| A49 | LocalText 31109 | alta | corrigido | 会心倍率 = Dano Crítico; 护心倍率 = Redução de Dano Crítico (aprovação terminológica da Etapa 17). Recorrências 23609, 23610, 25882, 43899 corrigidas. |
| A50 | LocalText 52013 | critica | corrigido | 次 conta ocorrências, não quantidade de dano/unidades. Recorrências confirmadas: 15321, 15461, 37566, 37577, 37585, 52009, 18252, 41821. |
| A51 | RoleLogLocal 10440002 | baixa | corrigido | Idem A28. |
| A52 | LocalText 53130 | alta | corrigido | Reescrita completa preservando todos os tokens; “rede elétrica se espalha e atinge”. |
| A53 | LocalText 51408 | critica | corrigido | 次 conta ocorrências, não quantidade de dano/unidades. Recorrências confirmadas: 15321, 15461, 37566, 37577, 37585, 52009, 18252, 41821. |
| A54 | LocalText 51301 | media | corrigido | A explosão ocorre na posição dos golems; o original não diz que eles explodem. |
| A55 | LocalText 51741 | alta | corrigido | 次 conta ocorrências, não quantidade de dano/unidades. Recorrências confirmadas: 15321, 15461, 37566, 37577, 37585, 52009, 18252, 41821. |
| A56 | LocalText 16285 | media | corrigido | Nome de um caractere. Decisão por família para manter a coerência: 痕 = Marca (já usado em skill_name_second e ultimate_base_name; a 1.0 usava Marca), 仞 = Ren (valor da 1.0), 夺 = Arrebatamento, 川 = Rio, 岳 isolado = Montanha. |
| A57 | LocalText 16377 | media | corrigido | “Arrebatamento” (substantivo de “Arrebatar”, da 1.0) para combinar com os demais prefixos nominais. Nome de um caractere. Decisão por família para manter a coerência: 痕 = Marca (já usado em skill_name_second e ultimate_base_name; a 1.0 usava Marca), 仞 = Ren (valor da 1.0), 夺 = Arrebatamento, 川 = Rio, 岳 isolado = Montanha. |
| A58 | LocalText 20097 | media | corrigido | Nome de um caractere. Decisão por família para manter a coerência: 痕 = Marca (já usado em skill_name_second e ultimate_base_name; a 1.0 usava Marca), 仞 = Ren (valor da 1.0), 夺 = Arrebatamento, 川 = Rio, 岳 isolado = Montanha. |
| A59 | LocalText 37299 | alta | pendente de validação | O chinês e o inglês oficial têm <r>…</g>; trocar para </r> tornaria o inventário diferente das duas fontes. Não se alterou o validador para aceitar. Depende do renderizador: confirmar no jogo se o texto aparece vermelho e sem tag visível. |
| A60 | LocalText 35374 | media | corrigido | <g>diminuída</g> passou a <r>…</r> e o último <r> foi fechado: a sequência de tags agora é idêntica à do chinês. Corrigidos os 21 registros taoistHeartTips (35374–35394). |
| A61 | LocalText 53420 | alta | corrigido | 三种 conta tipos distintos (a 1.0 dizia “três tipos”); recorrências 53420/53440/53448/53449/53468 corrigidas juntas. |
| A62 | LocalText 53440 | alta | corrigido | 三种 conta tipos distintos (a 1.0 dizia “três tipos”); recorrências 53420/53440/53448/53449/53468 corrigidas juntas. |
| A63 | LocalText 53448 | alta | corrigido | 三种 conta tipos distintos (a 1.0 dizia “três tipos”); recorrências 53420/53440/53448/53449/53468 corrigidas juntas. |
| A64 | LocalText 53449 | alta | corrigido | 三种 conta tipos distintos (a 1.0 dizia “três tipos”); recorrências 53420/53440/53448/53449/53468 corrigidas juntas. |
| A65 | LocalText 53426 | alta | corrigido | 结算时…达到N = atingir N (limiar mínimo). “pelo menos” evita ler como valor exato. Recorrências confirmadas: 53421, 53425, 53435, 53457, 53461, 53464. 53427 (100%) e 53472/53477 (contagem de campanhas) ficaram como estão: não há ganho. |

Totais: corrigido: 58; pendente de validação: 5; rejeitado com justificativa: 2

Texto completo (chinês, v4, proposta, v5, evidência): `matriz-resolucao-65.tsv`.
