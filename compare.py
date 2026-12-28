"""A repeatable call-count experiment with one fixed synthetic ticket."""
import contextlib
import io
import json
import sys
from pathlib import Path
from unittest.mock import Mock

from starter.triage import triage

sys.path.insert(0, str(Path("code").resolve()))
from handler import process

ticket = "My order is late. I leave tomorrow."
answer = {"category": "DELIVERY", "priority": "HIGH", "suggestedResponse": "Let me check."}
print("SupportDesk AI   /   Offline comparison   /   Same ticket, same fixture")
print(f"{'Version':14}{'Model calls':16}{'Raw ticket logged':22}{'Category':15}Priority")
for mode in ("starter", "single-pass"):
    log = io.StringIO()
    invoke = Mock(return_value=answer if mode == "starter" else
                  (answer, {"inputTokens": 0, "outputTokens": 0}))
    with contextlib.redirect_stdout(log):
        if mode == "starter":
            data = triage(ticket, invoke)
        else:
            result = process(json.dumps({"ticket": ticket}), "offline", invoke, Mock())
            data = json.loads(result["body"])
    print(f"{mode:14}{invoke.call_count:<16}{str(ticket in log.getvalue()):22}"
          f"{data['category']:15}{data['priority']}")
