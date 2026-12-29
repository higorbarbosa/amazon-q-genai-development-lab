# Hands-on | Desenvolvimento e testes de uma API de IA generativa com Amazon Q Developer, Kiro e Amazon Bedrock

[English](README.md) · **Português (Brasil)**

Quando a gente incorpora um modelo de linguagem a uma aplicação, conseguir a primeira resposta costuma ser a parte mais simples. As melhores perguntas aparecem na revisão do código. Quantas vezes chamamos o modelo? O que foi parar nos logs? Quem decide se a resposta já pode ir para o cliente?

Vamos revisar uma função Python de seis linhas. Primeiro, experimente uma alteração pontual com o Amazon Q Developer no VS Code. Depois, descreva a mesma mudança como uma especificação no Kiro. Antes de publicar a solução de referência, rode os testes. Na última etapa, vamos conferir o que acontece quando o Amazon Bedrock responde de verdade.

**Intermediário · 40 a 60 min · us-east-1 · Laboratório independente**

## Caso de uso

No SupportDesk AI, um atendente lê cada chamado, escolhe a fila e define a urgência. Um cliente escreve que o pedido deveria ter chegado ontem e que viaja amanhã. A equipe de entregas precisa enxergar esse prazo. O cliente precisa de uma informação confiável sobre o pedido.

O protótipo consulta o modelo uma vez para descobrir a categoria e outra para definir a prioridade. As duas chamadas recebem a mesma mensagem, que ainda aparece inteira no log. Vamos obter as duas decisões e uma sugestão de resposta em uma única chamada. Como o modelo não consulta o rastreamento da entrega, a revisão continua com o atendente.

## Arquitetura e fluxo da requisição

![Na parte superior, as ferramentas de desenvolvimento. Abaixo, a API e o caminho dos dados na AWS.](architecture/supportdesk-pt.png)

*Na parte superior, as ferramentas de desenvolvimento. Abaixo, a API e o caminho dos dados na AWS.* · [SVG editável](architecture/supportdesk-pt.svg)

1. **Revisão.** Abra uma cópia do protótipo em cada IDE. Os assistentes podem revisar o código sem acesso à conta que vai hospedar a API.

2. **Construção.** Revise as alterações e rode o pytest. No CloudShell, o AWS CDK gera o template que o CloudFormation usa para criar a infraestrutura e a função IAM da Lambda. O GitHub guarda o código e a revisão.

3. **Autenticação.** O cliente Python assina `POST /triage` com credenciais temporárias. O API Gateway verifica a permissão `execute-api:Invoke`. Uma chamada sem assinatura para aqui.

4. **Validação.** A Lambda lê o corpo da requisição e confere o tamanho da mensagem sem os espaços das pontas antes da inferência.

5. **Inferência.** A Lambda chama o Nova Micro pela API Converse. O esquema da ferramenta descreve três campos. A aplicação valida os três e adiciona a indicação de revisão. Nenhuma ferramenta envia mensagens.

6. **Persistência.** O DynamoDB guarda o ID da execução da Lambda, categoria, prioridade e as duas contagens de tokens. Cada nova requisição recebe outro ID.

7. **Rastreabilidade.** Depois da gravação, a Lambda registra os mesmos campos no CloudWatch. Compare o ID com o da resposta. Se a gravação falhar, a API retorna 502. Confira o resultado antes de repetir a chamada.

## Pré-requisitos

- [ ] Uma conta AWS de laboratório. Entre no [console](https://console.aws.amazon.com/), selecione **N. Virginia** e confira o acesso ao [Nova Micro](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-micro.html). Use somente chamados fictícios.

- [ ] Uma função de laboratório com permissão para abrir o CloudShell, gerenciar pelo CloudFormation os nove recursos de [stack.js](code/stack.js), criar e repassar a função de execução, invocar a rota e consultar tabela e logs. O primeiro uso do API Gateway pode exigir `iam:CreateServiceLinkedRole`.

- [ ] [Git](https://git-scm.com/downloads), [VS Code](https://code.visualstudio.com/), [Amazon Q Developer](https://marketplace.visualstudio.com/items?itemName=AmazonWebServices.amazon-q-vscode) e [Kiro](https://kiro.dev/downloads/) para os exercícios locais. Use seu próprio Builder ID. A implantação de referência funciona de forma independente no [CloudShell](https://us-east-1.console.aws.amazon.com/cloudshell/home?region=us-east-1).

**Custo estimado · dezembro de 2026, us-east-1.** Reserve de US$ 0 a US$ 1 para uma execução curta com três chamadas pequenas e limpeza imediata. A estimativa não representa o valor da fatura. [Tokens do Bedrock](https://aws.amazon.com/bedrock/pricing/), requisições, tempo da Lambda, gravações, logs e dados armazenados podem gerar cobrança. O [Kiro Free](https://kiro.dev/pricing/) tem uma franquia separada. Não é preciso contratar um plano pago.

## Hands-on

### 1. Reproduza o problema

#### Conhecendo a estrutura do projeto

📂 **amazon-q-genai-development-lab/**<br>
├─ 📄 [`starter/triage.py`](starter/triage.py) — regra de triagem a revisar<br>
├─ 📄 [`starter/check_review.py`](starter/check_review.py) — testes de regressão<br>
└─ 📄 [`code/stack.js`](code/stack.js) — infraestrutura em CDK

☁️ **O que será criado** · `lab.py deploy` — O API Gateway recebe chamados, a Lambda usa o Bedrock para classificá-los e o DynamoDB guarda as decisões.

No computador, abra um terminal e crie duas cópias descartáveis. Cada ferramenta vai receber o mesmo arquivo, sem acesso à resposta de referência. No Windows, use o Git Bash.

```bash
git clone https://github.com/higorbarbosa/amazon-q-genai-development-lab.git
cd amazon-q-genai-development-lab
ls -1
```

Confira se a listagem inclui `starter`. Se faltar, confira a pasta com `pwd` antes de continuar.

```bash
mkdir ../q-lab ../kiro-lab
cp starter/triage.py ../q-lab/
cp starter/triage.py ../kiro-lab/
```

![Duas linhas chamam invoke com o mesmo texto. O print expõe a mensagem antes da primeira chamada.](images/starter.png)

*Duas linhas chamam invoke com o mesmo texto. O print expõe a mensagem antes da primeira chamada.*

### 2. Revise a função Python com o Amazon Q Developer

No VS Code, abra **Extensions**, procure **Amazon Q** da Amazon Web Services e clique em **Install**. No painel do Amazon Q, selecione **Builder ID → Sign in with existing account** e conclua o login no navegador. Se o ícone não aparecer no modo restrito, abra uma janela vazia e cole as seis linhas no chat. Deixe arquivos de outros projetos fora da conversa.

![Amazon Q Developer no VS Code. O ícone do Q abre o chat utilizado aqui.](images/q-start.png)

*Amazon Q Developer no VS Code. O ícone do Q abre o chat utilizado aqui.*

Experimente esta [sequência de prompts](prompts.md) com o [protótipo](starter/triage.py). Peça uma revisão antes de solicitar mudanças. Veja se o teste proposto falha com a versão inicial. Conferir apenas os valores da resposta deixaria os dois defeitos passarem.

> Review triage.py without editing it. Identify repeated inference and sensitive output. Propose a minimal diff and a pytest test that proves one call, no raw ticket in stdout and no call for blank input.

O Amazon Q identificou os dois problemas. Ainda faltava tratar entradas em branco na primeira alteração. Ele também afirmou que a duplicação dobrava o custo e a latência. Perguntamos o que um mock síncrono realmente conseguia provar.

![O Amazon Q revê a conclusão. Um mock conta chamadas, mas não mede o desempenho do endpoint real.](images/q-measure.png)

*O Amazon Q revê a conclusão. Um mock conta chamadas, mas não mede o desempenho do endpoint real.*

Peça uma última revisão. Rejeite valores que não sejam texto e mensagens em branco antes de chamar o classificador. Compare a [função resultante](starter/reviewed.py) com a original. A validação da saída fica para a API completa.

![A sugestão à esquerda valida a entrada antes de uma chamada. O original à direita ainda faz duas.](images/q-patch.png)

*A sugestão à esquerda valida a entrada antes de uma chamada. O original à direita ainda faz duas.*

**Ciclo de vida.** A AWS [anunciou o fim do suporte aos plugins do Amazon Q Developer para IDEs](https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/q-developer-ide-end-of-support.html) em 30 de abril de 2027. Se você já migrou para o Kiro, faça a revisão no modo Vibe e siga para Spec.

### 3. Descreva a mesma alteração em uma especificação no Kiro

No Kiro, abra **File → Open Folder**, selecione `kiro-lab` e abra `triage.py`. Inicie uma sessão em **Spec** e deixe o Autopilot desligado para conferir as alterações uma a uma. Se a IDE pedir para executar um comando só para criar um diretório, crie a pasta na cópia isolada. Mantivemos o modo restrito ligado.

![Kiro Free com a mesma função Python aberta.](images/kiro-start.png)

*Kiro Free com a mesma função Python aberta.*

Cole o primeiro prompt do Kiro disponível no [roteiro](prompts.md). Peça apenas os requisitos. Assim você consegue discutir a regra antes de gerar código.

![O pedido descreve o comportamento e o que o pytest deve comprovar.](images/kiro-prompt.png)

*O pedido descreve o comportamento e o que o pytest deve comprovar.*

![Build a Feature acrescenta validação e revisão ao classificador existente.](images/kiro-feature.png)

*Build a Feature acrescenta validação e revisão ao classificador existente.*

![Requirements permite conferir o contrato antes do desenho técnico.](images/kiro-requirements.png)

*Requirements permite conferir o contrato antes do desenho técnico.*

O primeiro rascunho prometia cortar a latência e o custo pela metade. Parece razoável até você considerar o tempo da requisição HTTP e a variação no tamanho da resposta. Pedimos ao Kiro que mantivesse só o que dava para comprovar. Na etapa 4, vamos comparar as duas versões com `python3 compare.py`.

![A primeira revisão separa o número de chamadas do custo e define a revisão como manual.](images/kiro-review.png)

*A primeira revisão separa o número de chamadas do custo e define a revisão como manual.*

Na segunda leitura, apareceu um problema mais importante. O teste proposto permitia que o modelo definisse `requiresHumanReview` como falso. Quem deve tomar essa decisão? No nosso código, um quarto campo na saída da ferramenta viola o contrato. Só a aplicação pode acrescentar a indicação de revisão.

![O requisito revisado atribui à aplicação o controle da revisão.](images/kiro-final.png)

*O requisito revisado atribui à aplicação o controle da revisão.*

Compare os [requisitos gerados](specs/requirements.md) com a [implementação](code/handler.py). A especificação descreve uma função Python. O adaptador HTTP também limita a mensagem a 1.000 caracteres e converte uma saída inválida em 502. A especificação serve para revisão. O laboratório não implanta um fluxo de aprovação.

#### Amazon Q Developer vs. Kiro

**Amazon Q Developer no VS Code.** Comece pela função selecionada e peça uma alteração pequena. Quem revisa consegue avaliar a mudança contando chamadas e conferindo o log. Use a [revisão de código](https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/code-reviews.html) nos arquivos relevantes e verifique cada apontamento na política real.

**Kiro.** Use [Specs](https://kiro.dev/docs/specs/) quando a equipe ainda precisa decidir o que significa “revisão humana”. Dá para revisar requisitos, desenho técnico e tarefas de implementação separadamente. Paramos nos requisitos. As duas ferramentas permitem programar por conversa. A comparação aqui é entre fluxos de trabalho, sem ranking de velocidade.

### 4. Teste sem invocar serviços da AWS

No console AWS, abra o **CloudShell**. Quando aparecer o prompt, execute os comandos a seguir. O CloudShell já traz Git, Node.js, Python e credenciais temporárias. Use o ambiente padrão com acesso à internet para baixar dependências. Preserve a sessão e o arquivo `run.json` até a limpeza.

```bash
node -v
python3 -V
git clone https://github.com/higorbarbosa/amazon-q-genai-development-lab.git supportdesk
cd supportdesk
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Rode os quatro [testes do patch do Amazon Q](starter/check_review.py) separadamente. Eles avaliam a função sugerida. A bateria principal cobre o protótipo e a API.

```bash
python3 -m pytest -q starter/check_review.py
```

Comece pelo [teste da versão inicial](tests/test_starter.py). Aqui, o verde significa que reproduzimos o defeito. A função simulada contou as duas chamadas e o pytest capturou o texto impresso.

```bash
python3 -m pytest -v tests/test_starter.py
python3 compare.py
```

![O teste da versão inicial documenta o comportamento indesejado.](images/baseline.png)

*O teste da versão inicial documenta o comportamento indesejado.*

![A classificação continua igual, as chamadas caem de duas para uma e a mensagem sai do log.](images/compare.png)

*A classificação continua igual, as chamadas caem de duas para uma e a mensagem sai do log.*

A [comparação local](compare.py) mantém a mesma mensagem e a mesma resposta simulada. Para avaliar sua alteração, rode o teste sugerido na cópia descartável antes e depois da edição. Um bom teste de regressão falha no protótipo e passa com a correção.

```bash
python3 -m pytest -v -k reject
python3 -m pytest -v -k shape
python3 -m pytest -v -k error
python3 -m pytest -v -k offline
```

![Sete entradas inválidas devem parar antes da inferência e da gravação.](images/reject.png)

*Sete entradas inválidas devem parar antes da inferência e da gravação.*

![O adaptador rejeita campos ausentes, valores inválidos e chaves extras.](images/shape.png)

*O adaptador rejeita campos ausentes, valores inválidos e chaves extras.*

![Falhas de inferência ou gravação geram um erro controlado.](images/errors.png)

*Falhas de inferência ou gravação geram um erro controlado.*

![O teste com Boto3 simulado confere exatamente o que chega à saída padrão e ao DynamoDB.](images/offline.png)

*O teste com Boto3 simulado confere exatamente o que chega à saída padrão e ao DynamoDB.*

```bash
python3 -m pytest -q --cov=handler tests/test_handler.py
python3 -m pytest -v --cov=handler --cov-report=term-missing
```

![A primeira bateria percorreu as 45 instruções executáveis do handler.](images/coverage.png)

*A primeira bateria percorreu as 45 instruções executáveis do handler.*

![O CloudShell executou 17 testes antes da inclusão do caso sobre a política de revisão.](images/suite.png)

*O CloudShell executou 17 testes antes da inclusão do caso sobre a política de revisão.*

**Por que agora aparecem 18 testes?** O [teste adicional](tests/test_handler.py) tenta dispensar a revisão por meio de um campo extra. A versão final passou nos 18 testes. A cobertura de instruções de `handler.py` continuou em 100%. Olhar só para a cobertura não teria revelado a ausência desse teste.

![O teste da política de revisão passa no CloudShell junto com os 17 anteriores.](images/final-tests.png)

*O teste da política de revisão passa no CloudShell junto com os 17 anteriores.*

### 5. Revise as permissões e implante com AWS CDK

Abra [stack.js](code/stack.js). O cliente pode invocar a rota. A Lambda pode chamar um modelo, gravar itens em uma tabela e emitir logs no grupo dela. O ARN de origem restringe a permissão de invocação pelo API Gateway à rota POST desta API. Pergunte à IDE o que aconteceria sem `dynamodb:PutItem`.

```bash
npm ci --no-audit
node code/stack.js > template.json
python3 lab.py deploy
```

O CDK sintetiza um template com o código Python embutido. A solução dispensa o bucket de bootstrap do CDK. O [lab.py](lab.py) valida o template, informa `CAPABILITY_IAM` para permitir a criação da função de execução e aguarda `CREATE_COMPLETE`. Cada implantação recebe um nome diferente.

![Compare o nome da stack, o ID da API, o endpoint, a tabela e a função com os da sua execução.](images/status.png)

*Compare o nome da stack, o ID da API, o endpoint, a tabela e a função com os da sua execução.*

Na mesma região, abra **CloudFormation → Stacks** e selecione a stack que começa com `supportdesk-`. Em caso de erro, procure o primeiro evento com falha em ordem cronológica.

![Events mostra o início e a conclusão da criação de cada recurso.](images/events.png)

*Events mostra o início e a conclusão da criação de cada recurso.*

![Resources lista os nove componentes gerenciados pela stack.](images/resources.png)

*Resources lista os nove componentes gerenciados pela stack.*

![Outputs reúne os identificadores que o cliente lê automaticamente.](images/outputs.png)

*Outputs reúne os identificadores que o cliente lê automaticamente.*

```bash
python3 lab.py config
```

![Confira AWS_IAM, tempo limite de 24 segundos, 256 MB de memória e tabela ativa.](images/config.png)

*Confira AWS_IAM, tempo limite de 24 segundos, 256 MB de memória e tabela ativa.*

A rota tem limite de duas requisições por segundo e permite uma rajada de três. Esse ajuste controla a vazão e não estabelece um teto de gastos. Neste experimento, o SDK faz uma única tentativa de inferência para facilitar a contagem das chamadas.

### 6. Descubra onde cada requisição é rejeitada

```bash
python3 lab.py unsigned
python3 lab.py invalid
```

![HTTP 403. O API Gateway recusa um corpo válido que chegou sem assinatura SigV4.](images/unsigned.png)

*HTTP 403. O API Gateway recusa um corpo válido que chegou sem assinatura SigV4.*

![HTTP 400. A requisição assinada passa pelo gateway, mas a Lambda rejeita o texto em branco.](images/invalid.png)

*HTTP 400. A requisição assinada passa pelo gateway, mas a Lambda rejeita o texto em branco.*

Se o segundo teste também retornar 403, confira a região e as permissões de quem fez a chamada. Alterar o prompt não resolve uma falha de autorização.

### 7. Envie três chamados ao Bedrock

```bash
python3 lab.py delivery
python3 lab.py billing
python3 lab.py other
```

Leia o [adaptador da API Converse](code/handler.py). Ele oferece uma ferramenta ao modelo e exige a escolha de uma ferramenta. Usamos esse recurso para estruturar a resposta e validar localmente os campos recebidos. Não há uma operação de reembolso ou envio por trás dela.

![O prazo levou à classificação DELIVERY e HIGH. Anote o ID para a próxima conferência.](images/delivery.png)

*O prazo levou à classificação DELIVERY e HIGH. Anote o ID para a próxima conferência.*

![A cobrança em duplicidade foi para BILLING com prioridade alta.](images/billing.png)

*A cobrança em duplicidade foi para BILLING com prioridade alta.*

![A dúvida sobre o idioma foi classificada como OTHER, com prioridade normal.](images/other.png)

*A dúvida sobre o idioma foi classificada como OTHER, com prioridade normal.*

**Resultados em us-east-1.** O cliente mediu 2.386 ms, 669 ms e 640 ms, respectivamente. Nas três requisições bem-sucedidas, o modelo informou 1.542 tokens de entrada e 120 de saída. O tempo inclui a comunicação pela rede, a Lambda, a inferência e a gravação. Uma medição por chamado é insuficiente para comparar modelos ou concluir que a latência melhorou.

### 8. Rastreie uma requisição sem armazenar o chamado

```bash
python3 lab.py records
python3 lab.py logs
```

![As três chamadas válidas geraram três registros. Os testes com 400 e 403 não acrescentaram itens.](images/records.png)

*As três chamadas válidas geraram três registros. Os testes com 400 e 403 não acrescentaram itens.*

Abra **DynamoDB → Explore items**, escolha a tabela de Outputs e execute **Scan**. Aqui a tabela é pequena. Em produção, consulte a chave conhecida para evitar ler a tabela inteira.

![Cada item tem cinco atributos. A mensagem e a sugestão de resposta ficam de fora.](images/table.png)

*Cada item tem cinco atributos. A mensagem e a sugestão de resposta ficam de fora.*

![Localize o mesmo ID de execução da Lambda no cliente, na tabela e no log da aplicação.](images/logs.png)

*Localize o mesmo ID de execução da Lambda no cliente, na tabela e no log da aplicação.*

O prompt ainda chega ao Bedrock. Confira as configurações de registro de invocações da conta antes de trabalhar com dados sensíveis. O cliente também mantém os resultados em `run.json` para a próxima etapa.

### 9. Revise as respostas no SupportDesk AI

```bash
python3 lab.py report
pwd
```

No CloudShell, escolha **Actions → Download file**. Informe o caminho exibido por `pwd` seguido de `/supportdesk.html`. Abra o arquivo baixado no navegador. O [painel local](web/report.html) lê os resultados incluídos no relatório. Trocar de chamado não gera novas inferências.

![O rascunho afirma que a equipe está agilizando a entrega. Qual evidência sustenta essa afirmação?](images/review-1.png)

*O rascunho afirma que a equipe está agilizando a entrega. Qual evidência sustenta essa afirmação?*

Uma resposta mais cuidadosa reconheceria o prazo e ofereceria uma consulta ao pedido. O modelo não tem como confirmar que a transportadora acelerou a entrega.

![Na cobrança, alguém ainda precisa conferir se a investigação começou.](images/review-2.png)

*Na cobrança, alguém ainda precisa conferir se a investigação começou.*

![O modelo afirmou que a loja não permitia trocar o idioma. Não fornecemos documentação do produto.](images/review-3.png)

*O modelo afirmou que a loja não permitia trocar o idioma. Não fornecemos documentação do produto.*

![Abra View response data. Mesmo com os campos corretos, a resposta pode conter uma afirmação sem fundamento.](images/review-data.png)

*Abra View response data. Mesmo com os campos corretos, a resposta pode conter uma afirmação sem fundamento.*

Em uma evolução para produção, consulte a política aplicável ou o status do pedido com a autorização adequada. Registre uma aprovação explícita antes de enviar qualquer resposta. O relatório local só exibe rascunhos.

### 10. Revise o pull request

Abra o [PR nº 1](https://github.com/higorbarbosa/amazon-q-genai-development-lab/pull/1/files) em **Files changed**. Acompanhe o chamado de `process` até `classify` e veja o que é enviado para `save`. Localize `test_model_cannot_waive_review`. A primeira sugestão da sua IDE passaria nesse teste? Use os mesmos critérios para avaliar as duas ferramentas.

Para medir produtividade, registre o tempo até o primeiro teste aprovado, as rodadas de revisão e os defeitos restantes na mesma tarefa. Separe esses números da latência da API. O resultado de uma chamada mede o comportamento do código em execução.

### 11. Remova os recursos

Na mesma pasta do CloudShell, salve o relatório se quiser mantê-lo. Execute o comando de limpeza uma vez. Ele confere ID, nome e tag da stack antes de excluí-la e remover `run.json`.

```bash
python3 lab.py cleanup
```

![A stack chegou a DELETE_COMPLETE. Também conferimos os inventários após a exclusão.](images/cleanup.png)

*A stack chegou a DELETE_COMPLETE. Também conferimos os inventários após a exclusão.*

Confira se a função, a API, a tabela e o grupo de logs desapareceram. No primeiro uso, o API Gateway pode criar uma função vinculada ao serviço compartilhada na conta. Confirmamos que a nossa era nova e a removemos separadamente na conta isolada. Preserve funções compartilhadas. Apague o HTML baixado e as pastas descartáveis quando terminar.

## Solução de problemas

**502.** Confira o acesso ao Nova Micro em us-east-1, o ARN do modelo e a função de execução. Verifique no CloudWatch se houve timeout. A aplicação também rejeita campos inesperados. Reenviar o chamado gera outro ID e pode consumir uma nova inferência.

**Logs ou relatório ausentes.** Aguarde a ingestão no CloudWatch. Execute `report` após uma resposta bem-sucedida e antes da limpeza. Se perder o arquivo de estado, identifique sua stack pelo nome exclusivo e pela tag Lab no CloudFormation e exclua somente essa stack.

## Dicas para o exame · AIP-C01 · Skill 2.5.4

- Se a questão pedir feedback rápido sobre Boto3 antes do deploy, combine a assistência da IDE com mocks. Reserve chamadas reais para validar a integração que o mock não consegue comprovar.

- Em uma revisão de segurança, acompanhe os dados e as permissões. Assinar a chamada controla quem acessa a API. A assinatura não impede que o código registre o chamado inteiro.

## Resumo

Preservamos a urgência da entrega, eliminamos uma chamada duplicada e rastreamos o resultado sem copiar o chamado para o DynamoDB. O teste mais útil surgiu quando questionamos o requisito escrito. Mesmo que produza um JSON perfeito, o modelo não pode dispensar a revisão.

## Referências

[Amazon Q Developer](https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/code-reviews.html) · [Kiro Specs](https://kiro.dev/docs/specs/) · [Converse](https://docs.aws.amazon.com/nova/latest/userguide/using-converse-api.html) · [IAM for HTTP APIs](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-access-control-iam.html) · [Runbook](code/README.md)

<details><summary>Mermaid</summary>

```mermaid

flowchart LR

  IDE[Q Developer / Kiro] --> Tests[pytest / GitHub] --> CDK[CDK / CloudFormation]

  subgraph AWS [AWS us-east-1]

  Shell[CloudShell] --> API[HTTP API + IAM] --> L[Lambda]

  L --> B[Bedrock Converse]

  L --> D[DynamoDB]

  L --> C[CloudWatch Logs]

  end

  CDK -.-> L

```

</details>
