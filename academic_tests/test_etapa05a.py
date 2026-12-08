import random
import subprocess

import pytest

from po_rufas_v2.etapa05a import BASE, compare_reports, dispatch, protocol
from po_rufas_v2.etapa03 import load


def test_one_day_control_observer_equivalence():
    folder = BASE / "evidencias/1d"
    assert compare_reports(folder)["values_equal"]
    assert not (folder / "controle/estado.json").exists()
    capture = load(folder / "captura/estado.json")
    assert not capture["transactions"]
    for index, group in enumerate(capture["groups"]):
        result = load(folder / f"grupo-{index:03d}-tentativa-00-resultado.json")
        assert result["applied_native"]["ration"] == group["applied_ration"]
        counters = result["highs"]["slp"]["counters"]
        assert counters["slsqp_calls"] == counters["trust_constr_calls"] == 0


@pytest.mark.parametrize("failure, expected", [
    (subprocess.TimeoutExpired("worker", 30), "timeout"),
    (subprocess.CalledProcessError(1, "worker", stderr="falha"), "worker_failure"),
])
def test_worker_failures_are_recorded_without_touching_native_snapshot(tmp_path, monkeypatch, failure, expected):
    job = tmp_path / "native.json"
    job.write_text('{"native": [1, 2]}', encoding="utf-8")
    before = random.getstate()

    def fail(*args, **kwargs):
        raise failure

    monkeypatch.setattr(subprocess, "run", fail)
    target = tmp_path / "worker.json"
    dispatch(job, target)
    assert load(target)["error"] == expected
    assert load(job) == {"native": [1, 2]}
    assert random.getstate() == before


def test_protocol_cannot_skip_equivalence_gate(tmp_path):
    with pytest.raises(ValueError, match="Equivalência"):
        protocol(tmp_path, 3)
    assert list(tmp_path.iterdir()) == []
