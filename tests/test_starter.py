from starter.triage import triage

def test_baseline(capsys):
    calls = []
    def classify(text):
        calls.append(text)
        return dict(category="DELIVERY", priority="HIGH")
    triage("synthetic ticket", classify)
    assert len(calls) == 2
    assert "synthetic ticket" in capsys.readouterr().out
