"""Run separately from the deployed adapter suite."""
from unittest.mock import Mock
import pytest
from starter.reviewed import triage


def test_once(capsys):
    answer = {"category":"DELIVERY", "priority":"HIGH"}
    model = Mock(return_value=answer)
    assert triage("synthetic", model) == answer
    model.assert_called_once_with("synthetic")
    assert not capsys.readouterr().out


@pytest.mark.parametrize("text", [None, "", "   "])
def test_empty(text):
    model = Mock()
    with pytest.raises(ValueError):
        triage(text, model)
    model.assert_not_called()
