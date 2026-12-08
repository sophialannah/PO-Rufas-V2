import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from po_rufas_v2.applied import native_round
from po_rufas_v2.experiment import Instance, solve
from po_rufas_v2.validation_02b import audit_native, certify_calcium, problem_key, verify_replay


BASE = Path("docs/reconstrucao_v2/etapa02b")


def load(name):
    return json.loads((BASE / name).read_text(encoding="utf-8"))


def test_rounding_preserves_raw_and_native_zero_entries():
    reference = load("referencia-aplicada.json")
    vector = np.asarray(reference["raw_vector"])
    before = vector.copy()
    instance = Instance.load("nrc-automatico")
    ration = native_round(instance.prepare(), vector)
    np.testing.assert_array_equal(vector, before)
    assert ration == {int(k): v for k, v in reference["constructed"].items()}
    assert ration[44] == ration[104] == 0
    assert reference["raw"]["feasible"]
    assert not reference["rounded"]["feasible"]
    assert reference["dmi_applied_kg_ms"] - reference["dmi_limit_kg_ms"] == pytest.approx(1.0203944e-6)
    assert reference["rounded"]["ingredients"][0]["kg_mn"] > ration[23]


def test_exact_animal_context_reproduces_selected_diet():
    reference = load("referencia-aplicada.json")
    native = audit_native(Instance.load("nrc-automatico"), reference["group"])
    assert native["exact_context_replay"]
    assert native["applied_this_call"]
    assert native["selection"] == "solver"
    assert native["native_approval"] is False
    inferred = native["assessment"]["nutrition_in_native_context"]
    assert inferred["supply"]["metabolizable_protein"] == pytest.approx(2845.1656907243323)
    assert inferred["evaluation"]["fat_percent"] > 0


def test_calcium_bound_from_nonnegative_contributions():
    certificate = certify_calcium(Instance.load("nrc"))
    assert certificate["certifies_infeasibility"]
    assert all(item["max_contribution_g"] >= 0 for item in certificate["contributions"])
    assert certificate["requirement_g"] - certificate["upper_bound_g"] == pytest.approx(18.7119638669282)


def test_tdn_threshold_and_crossed_start():
    evidence = load("sensibilidade-tdn.json")
    point, step = evidence["segment"][:2]
    assert point["tdn_percent"] > 60 > step["tdn_percent"]
    assert point["nrc_intake_discount"] < step["nrc_intake_discount"] == 1
    assert point["feasible"] and step["feasible"]
    assert step["objective"] < point["objective"]
    assert evidence["trust_from_slsqp"]["raw"]["independent_cost"] < point["objective"]


@pytest.mark.parametrize("name", ["nrc-automatico", "nrc", "nasem"])
def test_scientific_outputs_unchanged_by_capture(name):
    scenario = BASE / "cenarios" / name
    assert (scenario / "controle/saida.csv").read_bytes() == (scenario / "captura/saida.csv").read_bytes()


def test_corpus_and_all_archived_replays():
    catalog = load("catalogo.json")
    records = load("resultados.json")["records"]
    assert len(records) >= 30
    assert len({item["fingerprint"] for item in catalog if item["new"]}) == len(records)
    sources = {}
    for item in catalog:
        if item["source"] not in sources:
            sources[item["source"]] = json.loads(Path(item["source"]).read_text(encoding="utf-8"))
    for record in records:
        name = record["id"]
        entry = next(item for item in catalog if item["id"] == name)
        instance = (BASE / "instancias" / f"{name}.json").read_bytes()
        assert hashlib.sha256(instance).hexdigest() == record["instance_sha256"]
        assert problem_key(json.loads(instance)) == entry["fingerprint"]
        group = next(g for g in sources[entry["source"]] if g["date"] == record["date"] and g["pen"] == record["pen"])
        verify_replay(record["methods"]["SLSQP"]["samples"][0], group["attempts"][-1])
        assert record["native"]["exact_context_replay"] in (True, None)
        if record["native"]["selection"] == "solver":
            solved = group["attempts"][-1]["result"]["x"]
            expected = {int(key): value for key, value in record["native"]["ration"].items()}
            assert native_round(Instance(name, instance).prepare(), solved) == expected
    summary = (BASE / "resumo.csv").read_text(encoding="utf-8-sig").splitlines()
    assert len(summary) == 1 + 2 * len(records)


@pytest.mark.parametrize("scenario", ["nrc-automatico", "nrc", "nasem"])
def test_reproduce_a_new_instance_live(scenario):
    groups = load(f"cenarios/{scenario}/captura/telemetria.json")
    group = next(group for group in groups if group["date"] == "2013-05-01" and group["pen"] == 1)
    captured = group["attempts"][-1]
    name = f"{scenario}-2013-05-01-curral1"
    instance = Instance(name, (BASE / "instancias" / f"{name}.json").read_bytes())
    verify_replay(solve(instance, "SLSQP"), captured)
