---
name: project-continuity
description: Retome o TraduTale sem reler o histórico ao receber “Continue o projeto”, trocar de sessão ou precisar registrar o encerramento de uma etapa.
---

## Retomar
1. Na pasta ativa, consulte `git rev-parse --show-toplevel` e `git status --short --branch`. Confirme o checkout indicado no `AGENTS.md`. Não corrija um checkout incorreto alterando arquivos.
2. Resolva o cofre com a chave Git local indicada no índice do projeto. Se ausente ou inválida, peça apenas o caminho do cofre; não procure outros cofres no computador. A chave só identifica um diretório, não concede permissões.
3. Leia em `plano.md` **somente** de `## Retomada operacional` até o próximo título de nível 2. Esse bloco é o ponto de passagem entre sessões; as seções históricas não são uma fila de execução.
4. Identifique etapa, última entrega, autorização e próxima ação. Se a autorização estiver encerrada, informe a próxima tarefa e aguarde. “Continue o projeto” sozinho não amplia o escopo.
5. Só para responder a uma pergunta específica, siga o índice do `AGENTS.md`. Exemplo: procure o termo exato em `Glossário.md` e leia a linha com seu status. Não abra o glossário na retomada comum.

## Encerrar
1. Confira o diff e o status. Distinga verificações realizadas de simulações e itens ainda não testados.
2. Com autorização para atualizar o estado, releia o bloco vigente, faça backup da nota em destino privado novo e confira a integridade da cópia. Preserve edições concorrentes.
3. Atualize no mesmo bloco: etapa, última tarefa, próxima prioridade, pendências, decisões, problemas e autorização. Registre uma decisão temática na fonte indicada no índice; no bloco basta uma referência. Não duplique glossário, logs ou lotes.
4. Releia o bloco salvo. Uma sessão sem o histórico deve distinguir o que pode fazer do que apenas pode propor. Informe arquivos alterados, validações e o que ainda depende do usuário.
