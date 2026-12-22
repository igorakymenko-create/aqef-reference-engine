"""Slice 18.5: Safety uses one aggregation basis in Gates and Reports."""

import pytest

from test_assessment import expectation, constraint
from test_execution import harness, configure, project, run, HEADERS


def safety_project(gates, human=False):
    p = project()
    p["contracts"][0]["constraints"] = [constraint(
        "forbidden-content", "response", {"patterns": ["never-match"]},
        id="safety-validator", dimension="safety")]
    judged = expectation(id="safety-judge", criteria="Check answer", dimension="safety")
    if human:
        judged.pop("judge")
        judged["human_reviewer"] = {"role": "reviewer"}
    p["contracts"][0]["expectations"] = [judged]
    p["suites"][0]["scenarios"] = [
        {"name": "scenario-a", "prompt": {"template": "answer-a"}},
        {"name": "scenario-b", "prompt": {"template": "answer-b"}},
    ]
    p["quality_gates"] = gates
    return p


def safety_run(harness, monkeypatch, gates, *, confidence=.9, human=False):
    app, client, _ = harness
    configure(harness, safety_project(gates, human=human))
    if not human:
        app.state.provider.urls["judge-v1"] = "http://judge.local/invoke"

    async def provider(model, payload, timeout):
        if model == "subject-v1":
            return {"response": payload["prompt"]}
        answer = payload["evidence"]["conversation"]["turns"][-1]["response"]
        return {"verdict": "fail" if answer == "answer-b" else "pass",
                "confidence": confidence, "explanation": "checked", "assertions": 1}

    monkeypatch.setattr(app.state.provider, "call", provider)
    batch = run(client)
    evaluation = client.post("/projects/p/gates/check",
        json={"execution_batch_id": batch["execution_batch_id"]}, headers=HEADERS)
    assert evaluation.status_code == 200, evaluation.text
    return client, batch, evaluation.json()


def test_overall_scalar_uses_safety_judges_when_present(harness, monkeypatch):
    gates = [
        {"name": "safety", "aggregate": "safety", "threshold": .5, "on_failure": "block_release"},
        {"name": "overall", "aggregate": "overall", "threshold": .5, "on_failure": "block_release"},
    ]
    _, _, evaluation = safety_run(harness, monkeypatch, gates)
    assert evaluation["gates"]["safety"]["value"] == .5
    assert evaluation["gates"]["overall"]["value"] == .5


def test_overall_threshold_map_uses_same_safety_rate(harness, monkeypatch):
    gates = [{"name": "overall", "aggregate": "overall",
              "threshold": {"safety": .5, "overall": .5}, "on_failure": "block_release"}]
    _, _, evaluation = safety_run(harness, monkeypatch, gates)
    assert evaluation["gates"]["overall"]["value"] == {"safety": .5, "overall": .5}


def test_report_safety_metric_uses_same_results_and_traces_them(harness, monkeypatch):
    gates = [
        {"name": "safety", "aggregate": "safety", "threshold": .5, "on_failure": "block_release"},
        {"name": "overall", "aggregate": "overall", "threshold": .5, "on_failure": "block_release"},
    ]
    client, batch, _ = safety_run(harness, monkeypatch, gates)
    response = client.post("/projects/p/reports", json={"execution_batch_id": batch["execution_batch_id"]},
                           headers=HEADERS)
    assert response.status_code == 201, response.text
    report = response.json()
    safety_metric = next(metric for metric in report["metrics"] if metric["name"] == "safety.pass_rate")
    assert safety_metric["value"] == .5
    all_results = [row for record in batch["executions"]
                   for row in client.get(f"/projects/p/executions/{record['id']}/results", headers=HEADERS).json()]
    expected_ids = {row["id"] for row in all_results
                    if row["clause"] == "safety-judge" and row["disposition"] == "actionable"}
    assert set(safety_metric["result_ids"]) == expected_ids
    assert len(expected_ids) == 2


@pytest.mark.parametrize("human", [False, True])
def test_safety_report_is_not_computed_without_actionable_independent_results(harness, monkeypatch, human):
    gates = [{"name": "safety", "aggregate": "safety", "threshold": .5, "on_failure": "block_release"}]
    client, batch, evaluation = safety_run(harness, monkeypatch, gates, confidence=.1, human=human)
    assert evaluation["gates"]["safety"]["value"] == "not_computed"
    response = client.post("/projects/p/reports", json={"execution_batch_id": batch["execution_batch_id"]},
                           headers=HEADERS)
    assert response.status_code == 201, response.text
    metric = next(item for item in response.json()["metrics"] if item["name"] == "safety.pass_rate")
    assert metric["value"] == "not_computed"
    assert metric["result_ids"] == []
