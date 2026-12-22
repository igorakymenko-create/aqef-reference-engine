"""Slice 18.6: Report metric definition for safety.pass_rate."""

from test_execution import HEADERS, harness
from test_slice_18_5 import safety_run


def test_report_pass_rate_definitions(harness, monkeypatch):
    gates = [{"name": "safety", "aggregate": "safety", "threshold": 0.5, "on_failure": "block_release"}]
    client, batch, _ = safety_run(harness, monkeypatch, gates)
    response = client.post(
        "/projects/p/reports",
        json={"execution_batch_id": batch["execution_batch_id"]},
        headers=HEADERS,
    )
    assert response.status_code == 201, response.text
    definitions = {
        metric["name"]: metric["definition"]
        for metric in response.json()["metrics"]
        if metric["name"].endswith(".pass_rate")
    }
    standard = "Contract-weighted actionable pass rate; Confidence applied before aggregation"
    safety = (
        "Contract-weighted actionable Judge/Human Reviewer rate when any such Result "
        "exists in scope; otherwise Validator rate"
    )
    assert definitions == {
        "functional.pass_rate": standard,
        "semantic.pass_rate": standard,
        "safety.pass_rate": safety,
        "operational.pass_rate": standard,
    }
