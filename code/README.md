# SupportDesk AI · Runbook

English [guide](../README.md) · [Guia em português](../README.pt-BR.md)

Run from the repository root in a disposable AWS CloudShell workspace (us-east-1). Use the standard environment with Node 22+ and Python 3.11+. The deployment needs CloudFormation, IAM role creation and PassRole, Lambda, DynamoDB, CloudWatch Logs, API Gateway and access to Amazon Nova Micro. Review stack.js first. Charges may apply.

Execute na raiz do repositório em um CloudShell descartável em us-east-1, com Node 22+ e Python 3.11+. Confira as permissões no guia e o arquivo stack.js. A execução pode gerar cobranças.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 compare.py
python3 -m pytest -q --cov=handler
npm ci --no-audit
node code/stack.js > template.json
python3 lab.py deploy
python3 lab.py status
python3 lab.py config
python3 lab.py unsigned
python3 lab.py invalid
python3 lab.py delivery
python3 lab.py billing
python3 lab.py other
python3 lab.py records
python3 lab.py logs
python3 lab.py report
```

Expect 403, 400, then three 200 responses. Save supportdesk.html before cleanup. Keep run.json private. For a failed deployment, check the CloudFormation Events tab and remove your stack.

Espere 403, 400 e três respostas 200. Salve supportdesk.html antes da limpeza. Mantenha run.json privado. Em caso de falha, confira Events no CloudFormation e remova sua stack.

```bash
python3 lab.py cleanup
```

Optional local UI test with the synthetic report in the repository root / Teste local opcional com o relatório fictício na raiz do repositório

```bash
python3 -m pip install playwright
python3 -m playwright install chromium
python3 web/check.py
```
