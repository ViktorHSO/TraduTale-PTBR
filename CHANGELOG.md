# Changelog

## v1.1 RC1 — candidata experimental (não é release estável)

Candidata à versão 1.1, em homologação no jogo. A versão estável continua sendo a **v1.0.0**.

### Números (arquivos `ModExcel/`, comparados com a v1.0.0)
- **`LocalText.json`:**
  - 3.183 textos revisados e 89 registros novos traduzidos;
  - 3 registros voltaram ao texto oficial do jogo. Eram traduções erradas de tokens, como `{#kong}`, e 经 "através" → "Sutra", que já aparece no oficial.
- **`RoleLogLocal.json`:** 33 textos revisados e 67 registros novos.
- **`BattleSkillPrefixName.json`, `ItemProps.json`, `TaskBase.json`:** sem alteração. A tradução não mexe em valores nem em balanceamento.

### Principais melhorias
- **Terminologia de mecânicas padronizada** a partir do chinês original:
  - 资质 = Atributo; 灵根 = Raiz; 神通 = Habilidade Suprema; 体力 = Vida;
  - 暴击概率 = Chance de Crítico; 暴击倍率 = Dano Crítico; 护心 = Resistência a Crítico;
  - 吸血 = Roubo de Vida; 移动速度 = Velocidade de Movimento; entre outros.
- **Afixos e nomes gerados:**
  - cerca de 1.300 afixos e partes de nomes de técnicas, Habilidades Mentais e Habilidades de Movimento foram traduzidos de novo, a partir do chinês;
  - exemplos: 飞 "Voar" → "Voo"; 破元 "Falência" → "Rompe-Origem"; 诀 "Guia" → "Fórmula".
- **Resíduos removidos:** inglês e tradução automática residuais em textos de gameplay ("Increase…", "taxa de Crit", "cheats", "convocação", "Skyfall", "Palm", "Fiery Flame"…).
- **Nomes de personagens unificados** (A Kua, Wuluo, Gudiao, Dangkang…), com artigos e gênero coerentes.
- **Modo DLC "Terra Sem Retorno":**
  - painel de atributos revisado, com o alcance de "Atributos de arma e Raízes";
  - 42 destinos com erro de sentido corrigidos (valores invertidos, "força física" no lugar de Resistência, "quando Kang" no lugar de Dangkang…);
  - nomes de habilidades alinhados aos destinos que as citam;
  - rótulos da seleção de personagem revistos.
- **Rótulos de interface corrigidos:**
  - "Custo de Fundição" → "Custo de lançamento";
  - "Cobrar" → "Tempo de carregamento";
  - "Recarrega:" → "Recarga:".
- **Dois defeitos da própria fonte oficial corrigidos:**
  - link do elixir exigido no Núcleo Dourado G5: agora o Elixir das Três Flores;
  - tag de cor sem fechamento no aviso do Pavilhão da Mente Taoísta.
- **Auditorias:** duas auditorias e uma revisão independentes, com 65 achados resolvidos e 59 alterações revisadas. A nota no recorte revisado subiu de 6,7 para 8,6.
- **Linha de abertura:** mostra a versão e o link do repositório.

### Ferramentas (para quem desenvolve)
- `tools/translation_qa.py`: barreira de QA estrutural, que confere:
  - tokens, tags, quebras, IDs, ordem e campos;
  - o manifesto e o lote autorizado;
  - exceções estritas por assinatura.
- `tools/hibrida.py`: construção reprodutível a partir de decisões versionadas (`docs/etapa*-decisoes.json`).
- `tools/exportacao.py`: codificação e decodificação do formato exportado pelo jogo.
- A suíte de testes tem 56 testes, em `tests/`.

### Pendente antes da 1.1 estável
Testes no jogo:
- o alcance dos atributos no DLC;
- o contador da fênix;
- a cura de Wuluo;
- a rede elétrica da "Barragem Trovejante";
- o desbloqueio por fase;
- o elixir na tela de Avanço;
- a renderização de cores, ícones e da linha de abertura.

Os textos podem mudar conforme os resultados.

## v1.0.0
Primeira versão pública.
