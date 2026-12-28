# SupportDesk AI · Prompt notebook / Roteiro de prompts

Use a disposable copy of [triage.py](starter/triage.py). Give the assistant only the synthetic example. Review each diff and decline unrelated terminal or network actions.

Use uma cópia descartável de [triage.py](starter/triage.py). Compartilhe apenas o exemplo fictício. Confira cada alteração e recuse comandos ou acessos à rede que não façam parte do exercício.

## Amazon Q Developer · VS Code

1. **Review / Revisão**

> Review triage.py without editing it. Identify repeated inference and sensitive output. Propose a minimal diff and a pytest test that proves one call, no raw ticket in stdout and no call for blank input.

> Revise triage.py sem editar o arquivo. Localize inferências repetidas e saídas sensíveis. Proponha uma alteração mínima e um teste em pytest que comprove uma chamada, ausência do chamado bruto em stdout e nenhuma chamada para entrada em branco.

2. **SDK / Integração**

> Show a Python adapter with an injected Boto3 Bedrock Runtime client. Use one Converse call to Nova Micro, temperature zero and a classify tool. Reject extra keys. Return category, priority and suggestedResponse. The application always sets requiresHumanReview to true. No deployment.

> Escreva um adaptador Python que receba o cliente Boto3 do Bedrock Runtime. Use uma chamada Converse ao Nova Micro, temperatura zero e uma ferramenta classify. Rejeite chaves extras. Retorne category, priority e suggestedResponse. A aplicação sempre define requiresHumanReview como verdadeiro. Não faça deploy.

3. **Security / Segurança**

> Review only the supplied stack.js and handler.py. Map each permission to a specific resource. Trace a ticket through stdout, error responses and PutItem. Explain what happens after a failed write. Do not edit files or call AWS.

> Revise apenas stack.js e handler.py. Relacione cada permissão ao recurso correspondente. Verifique por onde o texto passa na saída padrão, nos erros e no PutItem. Explique o que ocorre se a gravação falhar. Não edite arquivos nem chame a AWS.

## Kiro · Spec

1. **Scope / Escopo**

> Plan a single-pass support ticket classifier for triage.py. Requirements first. One model call per valid ticket, zero on blank input, no raw tickets in logs, and mandatory human review. Include pytest acceptance criteria. Only prepare the spec in this folder. No implementation, terminal commands or cloud calls.

> Planeje uma classificação de chamados em uma única passagem para triage.py. Comece pelos requisitos. Uma chamada por entrada válida, nenhuma para texto em branco, sem chamados brutos nos logs e com revisão humana obrigatória. Inclua critérios para pytest. Escreva apenas a especificação nesta pasta, sem implementar, usar o terminal ou chamar a AWS.

2. **Measurement / Medição**

> Revise requirements.md only. Remove any claim that cost or latency is halved. Only invocation count drops from two to one. The API returns category, priority, suggestedResponse and requiresHumanReview=true. Review is manual outside the API. No callback, approval storage or sending. Keep raw ticket and draft out of logs and DynamoDB. Stop after requirements. No shell commands.

> Revise apenas requirements.md. Retire a promessa de reduzir custo ou latência à metade. Apenas a quantidade de chamadas cai de duas para uma. A API retorna category, priority, suggestedResponse e requiresHumanReview=true. A revisão é manual, fora da API. Sem callback, registro de aprovação ou envio. Não grave chamado ou rascunho nos logs ou no DynamoDB. Pare nos requisitos e não execute comandos.

3. **Enforcement / Aplicação da regra**

> Correct requirements.md only. The model can return exactly three fields: category, priority and suggestedResponse. The application injects a fourth field requiresHumanReview=true for every success. Reject any model output with extra fields including requiresHumanReview. Update tests accordingly. No shell or implementation. Stop at requirements.

> Corrija somente requirements.md. O modelo pode devolver exatamente três campos, category, priority e suggestedResponse. Em todo sucesso, a aplicação adiciona requiresHumanReview=true. Rejeite saídas com campos extras, inclusive requiresHumanReview. Atualize os critérios de teste, sem terminal nem implementação. Pare nos requisitos.

[Reviewed specification / Especificação revisada](specs/requirements.md) · [Reference tests / Testes de referência](tests/test_handler.py)

## Amazon Q · Follow-up / Revisão

> In at most 70 words, correct your cost and latency claim. State exactly what the offline test proves and what still needs live measurements. No tools.

> Em até 70 palavras, corrija a afirmação sobre custo e latência. Indique o que o teste local comprova e o que exige medições reais. Não use ferramentas.

> Write only the corrected triage function, no markdown commentary, maximum 7 lines. Raise ValueError before inference for blank or non-string input. Return category and priority only. No tools.

> Escreva somente a função triage corrigida, sem comentários em Markdown, em até sete linhas. Gere ValueError antes da inferência se a entrada estiver em branco ou não for texto. Retorne somente categoria e prioridade. Não use ferramentas.
