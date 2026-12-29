# Hands-on | Building and testing a generative AI API with Amazon Q Developer, Kiro and Amazon Bedrock

**English** · [Português (Brasil)](README.pt-BR.md)

When you add a language model to a feature, the first working response is often the easy part. The interesting conversations happen in code review. How many times did we call the model? What did we log? Who can decide that a reply is ready to send?

We'll take a six-line Python function through that review. Try a focused change with Amazon Q Developer in VS Code, then describe the same change as a specification in Kiro. Run the tests before you deploy the reference solution and see which assumptions survive a real call to Amazon Bedrock.

**Intermediate · 40–60 min · us-east-1 · Standalone lab**

## The use case

At SupportDesk AI, an agent reads each incoming ticket, chooses a queue and decides how quickly someone should respond. A customer writes, “My order was due yesterday. I travel tomorrow and need it before I leave.” The delivery team needs to see that deadline. The customer needs an accurate update.

The prototype asks for the category and priority separately. Both calls receive the same message. Worse, the prototype prints the message. We'll get the two decisions and a draft reply in one request. A person reviews the draft because the model has no connection to order tracking.

## Architecture and request flow

![Development tools above the line. The deployed API and its data paths below.](architecture/supportdesk-en.png)

*Development tools above the line. The deployed API and its data paths below.* · [Editable SVG](architecture/supportdesk-en.svg)

1. **Review.** Give each IDE its own copy of the starter. Neither assistant needs access to the AWS account that will run the API.

2. **Build.** Review the diff and run pytest. In CloudShell, AWS CDK produces a template. CloudFormation deploys it with a dedicated Lambda role. GitHub holds the code and review history.

3. **Authenticate.** The Python client signs `POST /triage` with temporary credentials. API Gateway checks `execute-api:Invoke`. An unsigned call stops here.

4. **Validate.** Lambda parses the body and checks the trimmed ticket length before inference.

5. **Infer.** Lambda invokes Nova Micro through Converse. The tool schema describes three fields. The application validates them and adds the review flag. No external tool sends a message.

6. **Persist.** DynamoDB stores the Lambda request ID, category, priority and two token counts. Every new request gets a new ID.

7. **Trace.** After the write, Lambda logs the same fields to CloudWatch. Match the ID to the response. A failed write returns 502 and the client must check the outcome before retrying.

## Prerequisites

- [ ] A sandbox AWS account. Sign in to the [console](https://console.aws.amazon.com/), select **N. Virginia** and check access to [Nova Micro](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-nova-micro.html). Use synthetic tickets only.

- [ ] A lab role that can run CloudShell, manage the nine resources in [stack.js](code/stack.js) through CloudFormation, create and pass the execution role, invoke the route and read the table and logs. First use of API Gateway may require `iam:CreateServiceLinkedRole`.

- [ ] [Git](https://git-scm.com/downloads), [VS Code](https://code.visualstudio.com/), [Amazon Q Developer](https://marketplace.visualstudio.com/items?itemName=AmazonWebServices.amazon-q-vscode) and [Kiro](https://kiro.dev/downloads/) for the desktop exercises. Use your own Builder ID. The reference deployment works independently in [CloudShell](https://us-east-1.console.aws.amazon.com/cloudshell/home?region=us-east-1).

**Cost planning · December 2026, us-east-1.** Allow US$0–1 for a short run with three small requests and immediate cleanup. This is an estimate, not a billing measurement. [Bedrock tokens](https://aws.amazon.com/bedrock/pricing/), API requests, Lambda duration, writes, logs and retained data can incur charges. [Kiro Free](https://kiro.dev/pricing/) has a separate allowance. Skip paid upgrades.

## Hands-on

### 1. Reproduce the problem

#### Explore the project

📂 **amazon-q-genai-development-lab/**<br>
├─ 📄 [`starter/triage.py`](starter/triage.py) — triage rule to review<br>
├─ 📄 [`starter/check_review.py`](starter/check_review.py) — regression checks<br>
└─ 📄 [`code/stack.js`](code/stack.js) — CDK infrastructure

☁️ **What gets created** · `lab.py deploy` — API Gateway receives tickets, Lambda classifies them with Bedrock and DynamoDB stores the decisions.

On your computer, open a shell and make two disposable copies. Start both tools from the same file so neither can read the reference answer. On Windows use Git Bash.

```bash
git clone https://github.com/higorbarbosa/amazon-q-genai-development-lab.git
cd amazon-q-genai-development-lab
ls -1
```

Check that the listing includes `starter`. If it’s missing, check your directory with `pwd` before continuing.

```bash
mkdir ../q-lab ../kiro-lab
cp starter/triage.py ../q-lab/
cp starter/triage.py ../kiro-lab/
```

![Two lines call invoke with the same ticket. print exposes it before either call.](images/starter.png)

*Two lines call invoke with the same ticket. print exposes it before either call.*

### 2. Review the Python function with Amazon Q Developer

In VS Code open **Extensions**, search for **Amazon Q** from Amazon Web Services and choose **Install**. In the Amazon Q view, select **Builder ID → Sign in with existing account**. Complete the browser sign-in. If the icon is missing in Restricted Mode, try an empty window and paste the six lines into chat. Keep any unrelated files out of scope.

![Amazon Q Developer in VS Code. The Q icon opens the chat used here.](images/q-start.png)

*Amazon Q Developer in VS Code. The Q icon opens the chat used here.*

Try this [prompt sequence](prompts.md) with the [starter](starter/triage.py). Ask for a review before requesting edits. Check whether the proposed test fails against the original function. A test that checks only the returned values would miss both defects.

> Review triage.py without editing it. Identify repeated inference and sensitive output. Propose a minimal diff and a pytest test that proves one call, no raw ticket in stdout and no call for blank input.

Amazon Q spotted both problems. Its first edit still needed a guard for blank input. It also claimed duplicate calls doubled cost and latency. We asked what a synchronous mock could actually prove.

![Amazon Q revises its claim. A mock counts invocations but cannot measure a live endpoint.](images/q-measure.png)

*Amazon Q revises its claim. A mock counts invocations but cannot measure a live endpoint.*

Ask for one last revision. Reject non-string and blank inputs before invoking the classifier. Compare [the resulting function](starter/reviewed.py) with the original. This small change leaves output validation for the full API.

![The suggestion on the left validates the input before one call. The original on the right still makes two.](images/q-patch.png)

*The suggestion on the left validates the input before one call. The original on the right still makes two.*

**Lifecycle note.** AWS [announced end of support for the Amazon Q Developer IDE plugins](https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/q-developer-ide-end-of-support.html) on April 30, 2027. If your installation has already moved to Kiro, repeat the review in Vibe and proceed to Spec.

### 3. Turn the same change into a Kiro spec

Open **File → Open Folder** in Kiro and select `kiro-lab`. Open `triage.py`. In a new session select **Spec** and leave Autopilot off. Review edits individually. If the IDE asks to run a command just to create a directory, create the directory yourself in the isolated copy. We kept Restricted Mode on.

![Kiro Free with the same small Python function open.](images/kiro-start.png)

*Kiro Free with the same small Python function open.*

Paste the first Kiro prompt from [the notebook](prompts.md). Ask for requirements only. This keeps the next decision visible before code generation starts.

![The request names the behavior and the evidence expected from pytest.](images/kiro-prompt.png)

*The request names the behavior and the evidence expected from pytest.*

![Build a Feature adds validation and review to an existing classifier.](images/kiro-feature.png)

*Build a Feature adds validation and review to an existing classifier.*

![Requirements lets you inspect the contract before moving to technical design.](images/kiro-requirements.png)

*Requirements lets you inspect the contract before moving to technical design.*

The first draft promised half the latency and cost. That sounds plausible until you remember the fixed overhead of an HTTP call and the variable length of a generated answer. We asked Kiro to keep the measurable claim and remove the promise. Compare the two implementations with `python3 compare.py` in step 4.

![The first revision separates model calls from cost and makes review manual.](images/kiro-review.png)

*The first revision separates model calls from cost and makes review manual.*

Then we found a more consequential issue. The proposed test would have allowed the model to set `requiresHumanReview` to false. Ask who owns this decision. In our implementation a fourth tool field is a contract violation. Only application code can add the flag.

![The revised requirement assigns the review flag to the application.](images/kiro-final.png)

*The revised requirement assigns the review flag to the application.*

Read [the generated requirements](specs/requirements.md) alongside [the implementation](code/handler.py). The spec describes a Python function. The HTTP adapter also limits length to 1,000 characters and maps invalid output to 502. The spec is a review artifact. No approval workflow is deployed.

#### Amazon Q Developer vs. Kiro

**Amazon Q Developer in VS Code.** Start with the selected function and request a small diff. A reviewer can evaluate the change by counting calls and checking the log. Use [code review](https://docs.aws.amazon.com/amazonq/latest/qdeveloper-ug/code-reviews.html) on the relevant files and verify each finding against the actual policy.

**Kiro.** Use [Specs](https://kiro.dev/docs/specs/) when the team still needs to decide what “human review” means. Requirements, design and implementation tasks can be reviewed separately. We stopped at requirements. Both tools support conversational coding. This comparison looks at two workflows, with no speed ranking.

### 4. Test without calling AWS

In the AWS console select **CloudShell**. Wait for the prompt and run the following in a new directory. CloudShell supplies Git, Node.js, Python and temporary credentials. Use the standard environment with internet access for npm and pip. Keep the session and `run.json` until cleanup.

```bash
node -v
python3 -V
git clone https://github.com/higorbarbosa/amazon-q-genai-development-lab.git supportdesk
cd supportdesk
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Run the four focused [Amazon Q patch checks](starter/check_review.py) separately. These exercise the suggested function, while the main suite targets the baseline and the API.

```bash
python3 -m pytest -q starter/check_review.py
```

Run [the baseline test](tests/test_starter.py) first. Green here means we reproduced the defect. The stub counted both calls and pytest captured the printed ticket.

```bash
python3 -m pytest -v tests/test_starter.py
python3 compare.py
```

![The baseline test characterizes the unwanted behavior.](images/baseline.png)

*The baseline test characterizes the unwanted behavior.*

![Identical delivery classification, two calls versus one, and the raw log disappears.](images/compare.png)

*Identical delivery classification, two calls versus one, and the raw log disappears.*

The [offline comparison](compare.py) holds the sample and response constant. To check your own changes, run your proposed test in the disposable copy before and after editing. A useful regression test fails on the starter and passes on the fix.

```bash
python3 -m pytest -v -k reject
python3 -m pytest -v -k shape
python3 -m pytest -v -k error
python3 -m pytest -v -k offline
```

![Seven invalid inputs must stop before inference and storage.](images/reject.png)

*Seven invalid inputs must stop before inference and storage.*

![Reject missing fields, unknown values and unexpected keys.](images/shape.png)

*Reject missing fields, unknown values and unexpected keys.*

![A failed invocation or write produces a controlled error.](images/errors.png)

*A failed invocation or write produces a controlled error.*

![The end-to-end unit test mocks Boto3 and checks exactly what reaches stdout and DynamoDB.](images/offline.png)

*The end-to-end unit test mocks Boto3 and checks exactly what reaches stdout and DynamoDB.*

```bash
python3 -m pytest -q --cov=handler tests/test_handler.py
python3 -m pytest -v --cov=handler --cov-report=term-missing
```

![The first handler suite exercised all 45 executable statements.](images/coverage.png)

*The first handler suite exercised all 45 executable statements.*

![The original CloudShell run passed 17 tests before the extra review-policy case.](images/suite.png)

*The original CloudShell run passed 17 tests before the extra review-policy case.*

**Why are there 18 tests now?** The [additional regression test](tests/test_handler.py) tries to bypass review with an extra field. The final suite passes 18 tests. Statement coverage stayed at 100% for `handler.py`. Coverage alone could not tell us the test was missing.

![The new policy test passes in CloudShell alongside the original 17.](images/final-tests.png)

*The new policy test passes in CloudShell alongside the original 17.*

### 5. Review permissions and deploy with AWS CDK

Open [stack.js](code/stack.js). The caller may invoke the route. Lambda can invoke one model, write items to one table and emit logs to its group. The source ARN permits API Gateway to invoke the function only for this API's POST route. Ask the IDE what would break if you removed `dynamodb:PutItem`.

```bash
npm ci --no-audit
node code/stack.js > template.json
python3 lab.py deploy
```

The CDK app synthesizes a template with inline Python. No CDK bootstrap bucket is needed. [lab.py](lab.py) validates the template, requests `CAPABILITY_IAM` for the generated execution role and waits for `CREATE_COMPLETE`. The generated name changes on every deployment.

![Match the stack name, API ID, endpoint, table and function to your own run.](images/status.png)

*Match the stack name, API ID, endpoint, table and function to your own run.*

Open **CloudFormation → Stacks** in the same region. Select the stack beginning with `supportdesk-`. If deployment fails, start with the first failed event in chronological order.

![Events shows when each resource started and completed.](images/events.png)

*Events shows when each resource started and completed.*

![Resources lists all nine components managed by the stack.](images/resources.png)

*Resources lists all nine components managed by the stack.*

![Outputs supplies the identifiers the signed client reads automatically.](images/outputs.png)

*Outputs supplies the identifiers the signed client reads automatically.*

```bash
python3 lab.py config
```

![Confirm AWS_IAM, a 24-second timeout, 256 MB of memory and an active table.](images/config.png)

*Confirm AWS_IAM, a 24-second timeout, 256 MB of memory and an active table.*

The route has a small throttle of two requests per second with a burst of three. Throttling limits request rate, not total spend. For this experiment, the SDK gets one inference attempt so retries cannot mask a duplicate call.

### 6. Prove where bad requests stop

```bash
python3 lab.py unsigned
python3 lab.py invalid
```

![HTTP 403. API Gateway rejects a valid body without a SigV4 signature.](images/unsigned.png)

*HTTP 403. API Gateway rejects a valid body without a SigV4 signature.*

![HTTP 400. A signed request gets through the gateway but fails the blank-ticket check.](images/invalid.png)

*HTTP 400. A signed request gets through the gateway but fails the blank-ticket check.*

If you see 403 for the second test too, check your region and caller permissions. Changing the prompt cannot fix an authorization failure.

### 7. Run three tickets through Bedrock

```bash
python3 lab.py delivery
python3 lab.py billing
python3 lab.py other
```

Read the [Converse adapter](code/handler.py). It supplies one tool definition and asks the model to choose a tool. The tool is a way to structure the answer. We validate the returned input locally. There is no refund or shipment operation behind it.

![The deadline led to DELIVERY and HIGH. Save the request ID for the next check.](images/delivery.png)

*The deadline led to DELIVERY and HIGH. Save the request ID for the next check.*

![The duplicate charge went to BILLING with high priority.](images/billing.png)

*The duplicate charge went to BILLING with high priority.*

![The question about language preferences went to OTHER with normal priority.](images/other.png)

*The question about language preferences went to OTHER with normal priority.*

**Observed in us-east-1.** The signed client measured 2,386 ms, 669 ms and 640 ms respectively. Across three successful requests the model reported 1,542 input tokens and 120 output tokens. Each time includes the network round trip, Lambda, inference and storage. One observation per ticket is too small to rank models or infer a latency improvement.

### 8. Trace one request without storing the ticket

```bash
python3 lab.py records
python3 lab.py logs
```

![The three successful requests created three records. The earlier 400 and 403 added none.](images/records.png)

*The three successful requests created three records. The earlier 400 and 403 added none.*

Open **DynamoDB → Explore items**, choose the table listed in Outputs and run **Scan**. This lab uses a tiny table. In a real investigation, look up the known key instead of reading every record.

![Five attributes per item. Neither the customer message nor the draft appears.](images/table.png)

*Five attributes per item. Neither the customer message nor the draft appears.*

![Match the Lambda request ID across the client, table and application log.](images/logs.png)

*Match the Lambda request ID across the client, table and application log.*

The prompt still reaches Bedrock. Check any separate account-wide model invocation logging settings before using sensitive inputs. Our client also keeps local results in `run.json` for the next step.

### 9. Review the replies in SupportDesk AI

```bash
python3 lab.py report
pwd
```

In CloudShell choose **Actions → Download file** and enter the path from `pwd` followed by `/supportdesk.html`. Open the downloaded file in a browser. This [local viewer](web/report.html) reads the results embedded in the report. Switching tickets makes no new model calls.

![The draft says the team is expediting delivery. What evidence supports that statement?](images/review-1.png)

*The draft says the team is expediting delivery. What evidence supports that statement?*

A better response would acknowledge the deadline and offer to check the order. The model cannot confirm that a shipment has been expedited.

![The billing reply still needs a person to check whether an investigation has started.](images/review-2.png)

*The billing reply still needs a person to check whether an investigation has started.*

![The model claimed the store had no language setting. No product documentation was supplied.](images/review-3.png)

*The model claimed the store had no language setting. No product documentation was supplied.*

![Open View response data. A well-formed result can still contain an unsupported claim.](images/review-data.png)

*Open View response data. A well-formed result can still contain an unsupported claim.*

For a production extension, retrieve the relevant policy or order status with appropriate authorization. Record an explicit approval before sending any reply. This static report only displays drafts.

### 10. Review the pull request

Open [PR #1](https://github.com/higorbarbosa/amazon-q-genai-development-lab/pull/1/files) and select **Files changed**. Follow a ticket from `process` to `classify` and check what is passed to `save`. Find `test_model_cannot_waive_review`. Would your IDE's first suggestion pass it? Use the same acceptance criteria to review either tool's patch.

If you measure developer productivity, record elapsed time to the first passing test, review iterations and remaining defects for the same task. Report those separately from API latency. The one-call result measures runtime behavior.

### 11. Clean up

From the same CloudShell directory, save the local report if you want it. Run the cleanup command once. It checks the recorded stack ID, name and tag before deleting the stack and removing `run.json`.

```bash
python3 lab.py cleanup
```

![The stack reached DELETE_COMPLETE. We also checked the service inventories after deletion.](images/cleanup.png)

*The stack reached DELETE_COMPLETE. We also checked the service inventories after deletion.*

Confirm that your function, API, table and log group are gone. API Gateway may create a shared service-linked role on first use. We verified ours was new and removed it separately in the isolated account. Leave shared roles alone. Delete the downloaded HTML and disposable directories when finished.

## Troubleshooting

**502.** Check access to Nova Micro in us-east-1, the model ARN and the execution role. Inspect CloudWatch for a timeout. An unexpected tool payload also fails closed. Repeating a request creates a new request ID and may incur another inference charge.

**Missing logs or report.** Wait briefly for CloudWatch ingestion. Run `report` after at least one successful request and before cleanup. If you lose the state file, identify your own stack by its unique name and Lab tag in CloudFormation and delete only that stack.

## Exam tips · AIP-C01 · Skill 2.5.4

- If a developer needs quick feedback on a Boto3 change before deployment, combine IDE assistance with mocks. Reserve live calls for integration behavior that a mock cannot prove.

- For a security review, follow data and permissions. Signing the request controls who can call the API. It does not prevent the handler from logging a ticket.

## Takeaways

We kept the delivery deadline visible, cut a duplicate call and traced the result without copying the customer message into DynamoDB. The most useful test came from challenging the written requirement. Even a model that produces perfect JSON cannot decide to skip review.

## References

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
