import json
import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))
import handler as h

fields = dict(category="DELIVERY", priority="HIGH", suggestedResponse="Checking.")
usage = dict(inputTokens=30, outputTokens=12)


def fake(data, name="classify"):
    block = {"toolUse": {"name": name, "input": data}}
    runtime = Mock()
    runtime.converse.return_value = {"usage": usage, "output": {"message": {"content": [block]}}}
    return runtime


def test_end_to_end_offline(capsys, monkeypatch):
    runtime, table = fake(fields), Mock()
    monkeypatch.setenv("TABLE", "dummy")
    monkeypatch.setattr(h.boto3, "client", Mock(return_value=runtime))
    resource = Mock()
    resource.Table.return_value = table
    monkeypatch.setattr(h.boto3, "resource", Mock(return_value=resource))
    response = h.handler({"body": '{"ticket":"private sample"}'}, Mock(aws_request_id="id"))
    assert response["statusCode"] == 200
    assert json.loads(response["body"])["requiresHumanReview"] is True
    runtime.converse.assert_called_once()
    expected = dict(requestId="id", priority="HIGH", category="DELIVERY", **usage)
    table.put_item.assert_called_once_with(Item=expected)
    assert json.loads(capsys.readouterr().out) == expected


@pytest.mark.parametrize("body", ["{", "[]", "{}", None, '{"ticket":42}', '{"ticket":" "}',
                                   json.dumps({"ticket":"x"*1001})])
def test_reject(body):
    invoke, save = Mock(), Mock()
    assert h.process(body,"id",invoke,save)["statusCode"] == 400
    invoke.assert_not_called()
    save.assert_not_called()


@pytest.mark.parametrize("data", [{}, dict(fields,priority="NOW"), dict(fields,secret="text"),
                                   dict(fields,suggestedResponse=" "), dict(fields,category=3)])
def test_shape(data):
    with pytest.raises(ValueError):
        h.classify("ticket", fake(data))


def test_wrong_tool():
    with pytest.raises(ValueError):
        h.classify("ticket", fake(fields, "refund"))


def test_upstream_error():
    save = Mock()
    result = h.process('{"ticket":"test"}',"id",Mock(side_effect=ValueError("private")),save)
    assert result["statusCode"] == 502 and "private" not in result["body"]
    save.assert_not_called()


def test_write_error():
    result = h.process('{"ticket":"test"}',"id",Mock(return_value=(fields,usage)),
                       Mock(side_effect=h.BotoCoreError()))
    assert result["statusCode"] == 502


def test_model_cannot_waive_review():
    runtime = fake(dict(fields, requiresHumanReview=False))
    save = Mock()
    result = h.process('{"ticket":"check my order"}', "id",
                       lambda text: h.classify(text, runtime), save)
    assert result["statusCode"] == 502
    save.assert_not_called()
