---
name: translation-qa
description: Validar a estrutura de um lote em staging ou comparar uma reprodução do v10 com a versão pública antes de propor integração.
---

Use `tools/translation_qa.py` com Python 3.12 e cópias das três tabelas linguísticas. O script apenas lê arquivos. Consulte `--help` para os argumentos.

1. O coordenador fornece as referências confiáveis (`--jogo` e `--publica`) e o manifesto autorizado (`--lote`). Não derive as permissões do lote produzido pelo tradutor. O manifesto contém tabelas e listas de IDs como strings.
2. Passe a candidata completa e a pasta leve **exata destinada à integração**, sem arquivos extras. O modo `--reproducao` serve exclusivamente à comparação histórica. Seus resultados nunca são integráveis.
3. Execute em staging imutável. Exija **no modo lote** código `0`, relatório JSON válido e `integravel: true`. Entrada inválida, execução interrompida, relatório ausente ou erro crítico bloqueiam a operação. Se qualquer entrada mudar, valide novamente. Não tente corrigir textos automaticamente.
4. Resuma contagens por gravidade, tabela, ID e motivo. Encaminhe avisos para triagem e conserve as exceções pendentes de teste em jogo. O aceite estrutural não aprova a tradução nem dispensa autorização para integrar.

Regressões: `python -B -m unittest discover -s tests`. Critérios e assinaturas das exceções estão no script; não mantenha listas paralelas.
