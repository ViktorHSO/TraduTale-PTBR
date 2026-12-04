# Contrato do lote ativo (v1)

Um coordenador, um lote ativo por checkout. Antes de delegar, reserve `.lotes/ativo/` exclusivamente para o lote, sem links nem resultados prévios. Não reutilize o mesmo identificador para entradas diferentes. Arquive os intermediários localmente antes de trocar de lote. As sessões filhas recebem só o identificador, a função e os caminhos autorizados; não recebem o histórico nem o cofre.

Os perfis em `opencode.json` estão desativados. Para uma futura execução autorizada, confirme preço zero, limites, políticas efetivas, permissões do material e condições de uso. Delegue ao perfil pelo ID, sem sobrescrever seu modelo, em sessão filha nova. Primeiro `tradutor-ptbr`; somente após validar a proposta, `revisor-ptbr`. Não encaminhe resultado incompleto. Pare ao primeiro bloqueio de custo, permissão ou provedor; não use `general`, GPT ou outro modelo como substituto.

JSON UTF-8, com `versao: 1`, `lote` (string) e `itens` (lista). A identidade é `(tabela, id)`; ID é string. Preserve identidades e ordem nas duas saídas. O contexto fica na entrada imutável, não se copia nas respostas. Campos e exemplos sintéticos:

```json
{"versao":1,"lote":"exemplo-001","termos":[],"estilo":[],"itens":[{"tabela":"LocalText","id":"0007","contexto":"Botão da maquete","zh":"按钮 {0}","en":"Button {0}"}]}
```

- `entrada.json`: `termos` e `estilo` são listas de strings: apenas recortes pertinentes e autorizados de `Glossário.md` ou do TSV indicado em `AGENTS.md`, sem replicar o glossário. Ao menos uma fonte não vazia por item.
- `proposta.json`: mesmo envelope, sem `termos` ou `estilo`. Cada item contém `tabela`, `id`, `estado` (`proposta` ou `duvida`), `pt` e `motivo`. `proposta` exige texto; `duvida` exige motivo curto e `pt: null`.
- `parecer.json`: mesmo envelope da proposta. `estado` é `aceitar`, `corrigir` ou `duvida`. `aceitar` aponta para a proposta existente, com `pt: null`; `corrigir` contém o texto completo; `duvida` usa `pt: null`. Correções e dúvidas exigem motivo. Não aceitar proposta sem texto.
- As versões PT conservam os tokens e tags da fonte aplicável. Nunca editar IDs, contexto ou fontes para satisfazer o QA. Um parecer não é aprovação para integrar.
- **Única resposta ao coordenador:** `{"lote":"exemplo-001","processados":1,"erros":[],"ambiguidades":[],"resultado":".lotes/ativo/proposta.json"}` (ou `parecer.json`). Listas de exceção contêm apenas identidade e motivo curto, sem texto integral. Se o arquivo não foi concluído, `resultado: null`; não sugerir troca automática de modelo.

Antes da revisão ou do staging, o coordenador verifica os intermediários com `python -B -m tools.lotes entrada.json proposta.json [parecer.json]` (substitua pelos caminhos locais). Saída não zero bloqueia a passagem. Somente itens resolvidos seguem para staging pelo integrador único. A integração continua sujeita a `translation-qa` no modo lote, manifesto independente e autorização humana.
