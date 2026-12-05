# Etapa 17: aprovação e instalação experimental da v4 (05/12)

## Decisões do usuário
- Terminologia aprovada: 护心 = Resistência a Crítico; 抗暴倍数 = Redução de Dano Crítico; 会心 = Crítico (conforme o contexto);
  移动速度 = Velocidade de Movimento; 雷灵根 = Raiz de Raio; 移形 = Translocação; 魅影 = Espectro; 万象 = Miríade.
- 速度 sozinho = Agilidade, provisória.
- Aceitas a ordem fixa dos nomes compostos e a manutenção do pinyin. Executáveis não serão modificados.
- Os 149 avisos ficam documentados; o validador não foi alterado.
- Os estados ficam separados: terminologia aprovada (DEF); validação estrutural [V]; confirmação no jogo pendente;
  aprovação linguística geral pendente.

## Instalação
1. Jogo fechado; nenhum processo.
2. Backup completo do mod v3 (7 arquivos), fora da pasta de mods, conferido por SHA-256.
3. Hashes antes da instalação = v3 (LocalText `6dea6dba…`, RoleLogLocal `cdf3fae2…`).
4. Substituídos só os arquivos que diferiam: LocalText e RoleLogLocal. BattleSkillPrefixName é idêntico.
5. Depois da instalação:
   - SHA-256 = v4 (LocalText `ec4de6fd…`, RoleLogLocal `1b705b49…`);
   - os 3 arquivos de tradução decodificam igual à leve v4;
   - ItemProps, TaskBase, `.cache`, ModAssets e o ID `a21Qjs` estão intactos (hash idêntico).

## Próximos passos
- Testes no jogo pelo usuário: painel de atributos, Habilidades de Movimento, talentos de Espírito de Artefato, espaço na interface.
- Auditoria independente: plano em `docs/etapa17-plano-auditoria-v4.md`. O pacote é gerado por `tools/pacote_auditoria.py`.
  Ainda não foi executada.
- A v4 é candidata à versão pública 1.1, condicionada aos dois passos acima. Não há novos lotes narrativos até a confirmação.
