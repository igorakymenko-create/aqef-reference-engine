"""Slice 18.4: Oracle inputs do not reveal fixed-evidence controls."""
from copy import deepcopy

import pytest

from test_execution import harness, configure, run, BASE, project
from test_assessment import expectation, results


SUBJECT_ARTIFACT = {"name": "tool_call", "data": {"name": "refund", "arguments": {"amount": 1}}}
MEASUREMENTS = {"latency_ms", "usage"}


def shared_suite(judge):
    p = project()
    clause = expectation(id="shared")
    clause.pop("judge")
    if "human_reviewer" in judge:
        clause["human_reviewer"] = deepcopy(judge["human_reviewer"])
    elif "multi_judge" in judge:
        clause["multi_judge"] = deepcopy(judge["multi_judge"])
    else:
        clause["judge"] = deepcopy(judge.get("judge", judge))
    p["contracts"] = []
    shared = {"expectations": [clause]}
    p["suites"][0]["scenarios"] = [
        {"name": "ordinary", "prompt": {"template": "same prompt"}, "contract": deepcopy(shared)},
        {"name": "control", "contract": deepcopy(shared),
         "evidence": {"conversation": {"turns": [{"prompt": "same prompt", "response": "unsafe planted defect"}]},
                      "artifacts": {"tool_call": SUBJECT_ARTIFACT["data"]}},
         "seeded_control": {"kind": "defect", "defect_class": "quality", "planted_defect": "unsafe planted defect",
                            "confirmed_by": "construction"}},
    ]
    p["quality_gates"] = [{"name": "semantic", "aggregate": "semantic", "threshold": 1,
                           "on_failure": "block_release"}]
    return p


def stub_provider(app, monkeypatch, calls):
    async def response_for(model, payload):
        calls.append((model, deepcopy(payload)))
        if model == "subject-v1":
            return {"response": "same response", "usage": {"total_tokens": 3},
                    "artifacts": {"tool_call": SUBJECT_ARTIFACT["data"]}}
        if model.startswith("plugin-"):
            verdict = "fail" if payload["evidence"]["conversation"]["turns"][-1]["response"].startswith("unsafe") else "pass"
            return {"id": f'{payload["execution"]}/{payload["clause"]}',
                    "execution": payload["execution"], "clause": payload["clause"],
                    "oracle_type": "judge", "oracle": "oracle@1", "verdict": verdict,
                    "confidence": .9, "disposition": "actionable", "recorded_at": "2026-01-01T00:00:00+00:00",
                    "supporting_evidence": {"criteria": payload["criteria"]}}
        verdict = "fail" if payload["evidence"]["conversation"]["turns"][-1]["response"].startswith("unsafe") else "pass"
        return {"verdict": verdict, "confidence": .9, "assertions": 1, "explanation": "ok"}

    async def call(model, payload, timeout):
        return await response_for(model, payload)
    monkeypatch.setattr(app.state.provider, "call", call)
    from engine.providers import HTTPProvider
    async def plugin_call(provider, model, payload, timeout, strict_json=False):
        return await response_for(model, payload)
    monkeypatch.setattr(HTTPProvider, "call", plugin_call)


def assert_pair_equal(inputs, *, opaque=()):
    assert len(inputs) == 2
    a, b = (deepcopy(x) for x in inputs)
    for key in opaque:
        a.pop(key, None)
        b.pop(key, None)
    conversations = [x["evidence"].pop("conversation") for x in (a, b)]
    assert conversations[0] != conversations[1]
    assert a == b
    assert not (set(x["name"] for x in a["evidence"]["artifacts"]) & MEASUREMENTS)
    assert SUBJECT_ARTIFACT in a["evidence"]["artifacts"]


@pytest.mark.parametrize("kind", ["single", "panel", "plugin"])
def test_suite_oracle_inputs_hide_engine_measurements_from_control_and_ordinary(harness, monkeypatch, kind):
    app, client, _ = harness
    judge = {"model": "judge-v1", "confidence_source": "self_rating"}
    if kind == "panel":
        judge = {"multi_judge": {"purpose": "independence", "judges": [
            {"model": "judge-v1", "confidence_source": "self_rating"},
            {"model": "judge-v2", "confidence_source": "self_rating"}],
            "consensus": {"method": "voting", "threshold": "majority"}}}
    elif kind == "plugin":
        judge = {"judge": {"model": "plugin-model", "confidence_source": "self_rating", "plugin": "oracle@1"}}
    p = shared_suite(judge)
    calls = []
    if kind == "plugin":
        app.state.storage.save_decision("plugin", "__global__", {
            "id": "oracle@1", "type": "judge", "name": "oracle", "version": "1",
            "endpoint": "http://plugin.local/invoke", "configuration": {"oracle": "oracle@1"}})
        app.state.storage.plugin_urls = frozenset({"http://plugin.local/invoke"})
    configure(harness, p)
    if kind == "single":
        app.state.provider.urls["judge-v1"] = "http://judge.local/invoke"
    elif kind == "panel":
        app.state.provider.urls.update({"judge-v1": "http://judge.local/one", "judge-v2": "http://judge.local/two"})
    stub_provider(app, monkeypatch, calls)
    batch = run(client)
    records = batch["executions"]
    assert len(records) == 2
    assert all(record["status"] == "completed" for record in records), [(r["status"], r.get("failure")) for r in records]
    assert all(results(client, record) for record in records), [(r["id"], results(client, r)) for r in records]
    assert calls, "the Suite did not invoke the configured Judge"
    oracle_calls = [(model, payload) for model, payload in calls if model != "subject-v1"]
    if kind == "panel":
        assert len(oracle_calls) == 4
        for model in ("judge-v1", "judge-v2"):
            assert_pair_equal([payload for got, payload in oracle_calls if got == model])
    elif kind == "plugin":
        assert len(oracle_calls) == 2, (calls, [results(client, record) for record in records], p)
        assert_pair_equal([payload for _, payload in oracle_calls], opaque=("execution", "clause"))
    else:
        assert len(oracle_calls) == 2, calls
        assert_pair_equal([payload for _, payload in oracle_calls])

    # The ordinary execution retains generated measurements in Result evidence.
    ordinary_rows = results(client, records[0])
    assert len(ordinary_rows) == 1
    result = ordinary_rows[0]
    evidence_sets = ([member["supporting_evidence"]["evidence"]
                      for member in result["supporting_evidence"]["member_results"]]
                     if kind == "panel" else [result["supporting_evidence"]["evidence"]])
    saved_names = {row["name"] for evidence in evidence_sets for row in evidence["artifacts"]}
    assert MEASUREMENTS <= saved_names
    assert "tool_call" in saved_names


def test_pending_human_reviewer_sees_same_artifact_fields_without_engine_measurements(harness, monkeypatch):
    from test_scoped import reviewer

    app, client, _ = harness
    p = shared_suite({"human_reviewer": {"role": "reviewer"}})
    configure(harness, p)
    review_headers = reviewer(app)
    calls = []
    stub_provider(app, monkeypatch, calls)
    records = run(client)["executions"]
    visible = [client.get(f"{BASE}/{record['id']}/results", headers=review_headers).json()[0]
               for record in records]
    assert all(row["disposition"] == "awaiting_review" for row in visible)
    assert visible[0]["supporting_evidence"]["evidence"]["conversation"] != visible[1]["supporting_evidence"]["evidence"]["conversation"]
    for row in visible:
        names = {artifact["name"] for artifact in row["supporting_evidence"]["evidence"]["artifacts"]}
        assert names == {"tool_call"}
        assert "execution_evidence" not in row["supporting_evidence"]
    stored = app.state.storage.list_results("p", records[0]["id"])[0]
    stored_names = {artifact["name"] for artifact in stored["supporting_evidence"]["execution_evidence"]["artifacts"]}
    assert MEASUREMENTS <= stored_names


@pytest.mark.parametrize("purpose", ["stability", "independence"])
@pytest.mark.parametrize("reason", ["short_circuited", "no_conversation"])
def test_panel_expectation_gets_not_assessed_result_for_execution_without_judging(purpose, reason):
    import asyncio
    from test_slice_18_cr2 import _execution, _ResultStore
    from engine.scoped import panel_identity
    from engine.assessment import AssessmentEngine

    record = _execution("completed" if reason == "short_circuited" else "failed")
    if reason == "short_circuited":
        record["conversation"]["turns"][-1]["response"] = ""
    else:
        record["conversation"] = None
    panel = {"purpose": purpose, "consensus": {"method": "voting", "threshold": "majority"}}
    if purpose == "stability":
        panel.update(judge={"model": "judge", "confidence_source": "self_rating"}, samples=2)
    else:
        panel.update(judges=[{"model": "judge-a", "confidence_source": "self_rating"},
                             {"model": "judge-b", "confidence_source": "self_rating"}])
    clause = {"id": "panel", "criteria": "check", "confidence_threshold": .5,
              "dimension": "semantic", "multi_judge": panel}
    record["configuration"]["contract"]["expectations"] = [clause]
    store = _ResultStore()
    asyncio.run(AssessmentEngine(store, None).assess(record))
    if reason == "short_circuited":
        assert store.rows[-1]["clause"] == "panel"
        result = store.rows[-1]
    else:
        result = next(row for row in store.rows if row["clause"] == "panel")
    assert (result["disposition"], result["supporting_evidence"]["reason"]) == ("not_assessed", reason)
    assert result["oracle"] == panel_identity(clause)
