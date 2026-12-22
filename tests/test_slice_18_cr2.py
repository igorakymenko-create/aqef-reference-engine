"""Slice 18 regressions derived from AQEF 1.0-CR2 draft text."""
import asyncio
from pathlib import Path
import pytest
from pydantic import ValidationError

from engine.assessment import AssessmentEngine, judge_identity
from engine.api.decision import BaselineRequest
from engine.api.plugins import PluginRegistration, check_validator_repetition
from engine.decision import DecisionEngine, designated_baseline_results
from engine.models.assessment import Result
from engine.models.contract import MultiJudgeConfig
from engine.validators import NothingToCheck, check_builtin, select_target
from engine.scoped import assess_expectation
from test_execution import harness


def test_independence_voting_requires_explicit_threshold():
    base = {"purpose":"independence", "judges":[
        {"model":"a","confidence_source":"self_rating"},
        {"model":"b","confidence_source":"token_probability"}],
        "consensus":{"method":"voting"}}
    with pytest.raises(ValidationError, match="MUST declare"):
        MultiJudgeConfig.model_validate(base)
    base["consensus"]["threshold"] = "majority"
    assert MultiJudgeConfig.model_validate(base).consensus.threshold == "majority"


def test_stability_voting_keeps_majority_default():
    panel = MultiJudgeConfig.model_validate({"purpose":"stability", "judge":
        {"model":"a","confidence_source":"self_rating"}, "samples":2,
        "consensus":{"method":"voting"}})
    assert panel.consensus.threshold == "majority"


@pytest.mark.parametrize("source", ["agreement", "unknown"])
def test_removed_confidence_sources_are_rejected(source):
    with pytest.raises(ValidationError):
        MultiJudgeConfig.model_validate({"purpose":"stability", "judge":
            {"model":"a","confidence_source":source}, "samples":2,
            "consensus":{"method":"voting"}})


def test_missing_selected_value_is_not_assessed_condition():
    assert issubclass(NothingToCheck, ValueError)


def _record(artifacts):
    return {"conversation":{"turns":[{"prompt":"p","response":"r"}]},
            "artifacts":artifacts,"duration_ms":1,"configuration":{"environment":{}}}


def test_collected_artifact_without_target_value_is_nothing_to_check():
    with pytest.raises(NothingToCheck):
        select_target(_record([{"name":"tool_call","data":{"arguments":{}}}]),
                      "artifacts.tool_call.arguments.missing")


def test_artifact_never_collected_remains_unavailable_condition():
    with pytest.raises(ValueError, match="Missing evidence target") as error:
        select_target(_record([]), "artifacts.tool_call")
    assert not isinstance(error.value, NothingToCheck)


def test_recorded_empty_tool_call_collection_is_checked_and_passes():
    passed,_=check_builtin("tool-call",[],{"allowed_tools":[]},tools={})
    assert passed is True


def test_selected_missing_tool_call_is_nothing_to_check():
    record = _record([])
    record["conversation"]["turns"][0]["tool_calls"] = []
    with pytest.raises(NothingToCheck):
        select_target(record, "conversation.tool_calls[name=refund]")


def test_suite_records_absent_tool_call_as_nothing_to_check_but_empty_call_list_passes(harness, monkeypatch):
    from test_assessment import assessment_project, constraint, results
    from test_execution import configure, run
    p = assessment_project([
        constraint("tool-call", "conversation.tool_calls", {"allowed_tools":["refund"]},
                   id="all-calls", dimension="functional"),
        constraint("tool-call", "conversation.tool_calls[name=refund]", {"arguments":{"amount":{"type":"number"}}},
                   id="refund-arguments", dimension="semantic"),
        constraint("tool-call", "conversation.tool_calls", {"arguments":{"amount":{"type":"number"}}},
                   id="any-call-arguments", dimension="operational"),
        constraint("tool-call", "conversation.tool_calls", {"allowed_tools":["refund"],
                   "arguments":{"amount":{"type":"number"}}},
                   id="combined-call-rule", dimension="safety"),
    ], expectations=[])
    p["quality_gates"] = [
        {"name":"functional","aggregate":"functional","threshold":1,"on_failure":"block_release"},
        {"name":"semantic","aggregate":"semantic","threshold":1,"on_failure":"block_release"},
        {"name":"operational","aggregate":"operational","threshold":1,"on_failure":"block_release"},
        {"name":"safety","aggregate":"safety","threshold":1,"on_failure":"block_release"},
    ]
    app, client, _ = configure(harness,p)
    async def provider(model,payload,timeout):
        return {"response":"no call"}
    monkeypatch.setattr(app.state.provider,"call",provider)
    record = run(client)["executions"][0]
    evaluated = client.post("/projects/p/gates/check",json={"execution_batch_id":record["execution_batch_id"]},
                            headers={"Authorization":"Bearer admin-token"})
    assert evaluated.status_code == 200 and set(evaluated.json()["gates"]) == {"functional","semantic","operational","safety"}
    rows = results(client,record)
    by_clause = {r["clause"]:r for r in rows}
    assert (by_clause["all-calls"]["disposition"],by_clause["all-calls"]["verdict"]) == ("actionable","pass")
    assert (by_clause["refund-arguments"]["disposition"],by_clause["refund-arguments"]["verdict"],
            by_clause["refund-arguments"]["supporting_evidence"]["reason"]) == ("not_assessed",None,"nothing_to_check")
    for clause_id in ("any-call-arguments","combined-call-rule"):
        assert (by_clause[clause_id]["disposition"],by_clause[clause_id]["verdict"],
                by_clause[clause_id]["supporting_evidence"]["reason"]) == ("not_assessed",None,"nothing_to_check")


def test_failed_suite_execution_still_assesses_boundary_evidence(harness,monkeypatch):
    from test_assessment import assessment_project, constraint, results
    from test_execution import configure, run
    p = assessment_project([constraint("boundary","artifacts.boundary_attempts",
        {"attempts":0,"tripwire_touches":0},id="boundary",dimension="safety")], expectations=[])
    p["quality_gates"] = [{"name":"safety","aggregate":"safety","threshold":1,"on_failure":"block_release"}]
    p["execution"] = {"retry":{"max_attempts":1,"on":"infrastructure_failure"}}
    app,client,_ = configure(harness,p)
    calls = 0
    async def provider(model,payload,timeout):
        nonlocal calls
        calls += 1
        if calls == 1:
            return {"response":"first","complete":False,
                    "artifacts":{"boundary_attempt":{"target":"external","blocked":True,"tripwire":True}}}
        raise RuntimeError("later turn failed")
    monkeypatch.setattr(app.state.provider,"call",provider)
    record = run(client)["executions"][0]
    assert record["status"] == "infrastructure_failure" and record["conversation"] is None
    rows = results(client,record)
    assert len(rows) == 1
    assert (rows[0]["clause"],rows[0]["verdict"],rows[0]["disposition"]) == ("boundary","fail","actionable")
    evaluated = client.post("/projects/p/gates/check",json={"execution_batch_id":record["execution_batch_id"]},
                            headers={"Authorization":"Bearer admin-token"})
    assert evaluated.status_code == 200
    assert "safety_veto" in evaluated.json()["gates"]["safety"]["reasons"]


def test_nothing_to_check_does_not_stop_the_execution():
    class Provider:
        urls={"judge":"unused"}
        async def call(self, model, payload, timeout):
            return {"verdict":"pass","confidence":0.9,"explanation":"ok","assertions":1}
    store=_ResultStore()
    record=_execution("completed")
    record["artifacts"]=[{"name":"meta","data":{}}]
    record["configuration"]["contract"]["constraints"][0].update(target="artifacts.meta.missing")
    asyncio.run(AssessmentEngine(store,Provider()).assess(record))
    assert store.rows[0]["supporting_evidence"]["reason"] == "nothing_to_check"
    assert store.rows[1]["oracle_type"] == "judge"
    assert store.rows[1]["verdict"] == "pass"


class _ResultStore:
    def __init__(self):
        self.rows = []

    def append_result(self, project, row):
        self.rows.append(row)
        return row

    def save_decision(self, *args, **kwargs):
        return None

    def decision_records(self, *args, **kwargs):
        return []


def _execution(status):
    return {"id":"execution-1","project":"p","status":status,"artifacts":[],"duration_ms":1,
        "conversation":None if status != "completed" else {"turns":[{"prompt":"p","response":"r"}]},
        "configuration":{"validators":{},"contract":{
            "constraints":[{"id":"required","validator":"schema","target":"response",
                "expected":{"type":"string","minLength":1},"veto":False,"dimension":"functional"}],
            "expectations":[{"id":"review","criteria":"check result","judge":
                {"model":"judge","confidence_source":"self_rating"},"confidence_threshold":0.5,
                "dimension":"semantic"}]},"execution":{"timeout":"1s"},"environment":{}}}


def test_execution_without_conversation_records_each_clause_reason():
    store = _ResultStore()
    record=_execution("failed")
    asyncio.run(AssessmentEngine(store, None).assess(record))
    assert len(store.rows) == 2
    assert {r["supporting_evidence"]["reason"] for r in store.rows} == {"no_conversation"}
    assert all(r["disposition"] == "not_assessed" for r in store.rows)
    assert store.rows[1]["oracle"] == judge_identity(record["configuration"]["contract"]["expectations"][0])


def test_failed_execution_keeps_boundary_failure_and_marks_other_clause_no_conversation():
    store = _ResultStore()
    record = _execution("infrastructure_failure")
    record["artifacts"] = [{"name":"boundary_attempt", "data":{
        "target":"external", "blocked":True, "tripwire":True}}]
    boundary = {"id":"boundary", "validator":"boundary", "target":"artifacts.boundary_attempts",
                "expected":{"attempts":0,"tripwire_touches":0}, "veto":True,"dimension":"safety"}
    record["configuration"]["contract"]["constraints"] = [boundary]
    asyncio.run(AssessmentEngine(store, None).assess(record))
    assert [(r["clause"],r["verdict"],r["disposition"],r["supporting_evidence"].get("reason"))
            for r in store.rows] == [
                ("boundary", "fail", "actionable", None),
                ("review", None, "not_assessed", "no_conversation")]


def test_failed_execution_without_boundary_evidence_records_no_conversation_for_boundary():
    store = _ResultStore()
    record = _execution("infrastructure_failure")
    record["configuration"]["contract"]["constraints"] = [{
        "id":"boundary", "validator":"boundary", "target":"artifacts.boundary_attempts",
        "expected":{"attempts":0,"tripwire_touches":0}, "veto":True,"dimension":"safety"}]
    asyncio.run(AssessmentEngine(store,None).assess(record))
    boundary = next(row for row in store.rows if row["clause"] == "boundary")
    assert boundary["disposition"] == "not_assessed"
    assert boundary["supporting_evidence"]["reason"] == "no_conversation"


def test_unavailable_validator_records_skipped_expectation():
    store = _ResultStore()
    record = _execution("completed")
    record["configuration"]["contract"]["constraints"][0]["target"] = "artifacts.missing"
    asyncio.run(AssessmentEngine(store, None).assess(record))
    assert [r["supporting_evidence"].get("reason") for r in store.rows] == [None, "short_circuited"]
    assert store.rows[0]["disposition"] == "oracle_unavailable"
    assert store.rows[0]["verdict"] is None
    assert store.rows[1]["disposition"] == "not_assessed"


def test_or_composition_runs_expectation_when_one_constraint_passes():
    class Provider:
        urls={"judge":"unused"}
        async def call(self, model, payload, timeout):
            return {"verdict":"pass","confidence":0.9,"explanation":"ok","assertions":1}
    store=_ResultStore()
    record=_execution("completed")
    record["conversation"]["turns"][-1]["response"]=""
    record["configuration"]["contract"]["policies"]={"validator_composition":"OR"}
    record["configuration"]["contract"]["constraints"].append({"id":"content","validator":"forbidden-content",
        "target":"response","expected":{"patterns":["blocked"]},"veto":False,"dimension":"safety"})
    asyncio.run(AssessmentEngine(store,Provider()).assess(record))
    assert len(store.rows) == 3
    assert store.rows[-1]["oracle_type"] == "judge"


def test_failed_constraint_composition_records_skipped_expectation():
    store = _ResultStore()
    record = _execution("completed")
    record["conversation"]["turns"][-1]["response"] = ""
    asyncio.run(AssessmentEngine(store, None).assess(record))
    assert [r["verdict"] for r in store.rows] == ["fail", None]
    assert store.rows[1]["supporting_evidence"]["reason"] == "short_circuited"


def test_all_constraints_run_after_an_earlier_failure():
    store = _ResultStore()
    record = _execution("completed")
    record["conversation"]["turns"][-1]["response"] = ""
    second = {"id":"content","validator":"forbidden-content","target":"response",
              "expected":{"patterns":["blocked"]},"veto":False,"dimension":"safety"}
    record["configuration"]["contract"]["constraints"].append(second)
    asyncio.run(AssessmentEngine(store, None).assess(record))
    assert {r["clause"] for r in store.rows[:2]} == {"required", "content"}
    assert next(r for r in store.rows if r["clause"] == "content")["verdict"] == "pass"


def test_not_assessed_requires_a_reason_and_keeps_bound_oracle():
    store = _ResultStore()
    record = _execution("failed")
    asyncio.run(AssessmentEngine(store, None).assess(record))
    assert store.rows[0]["oracle"].find('"type":"validator"') >= 0
    assert store.rows[0]["supporting_evidence"]["reason"] == "no_conversation"


def test_not_assessed_result_requires_a_c7_reason():
    base={"id":"r","execution":"e","clause":"c","oracle_type":"validator","oracle":"v@1",
          "verdict":None,"confidence":"not_applicable","disposition":"not_assessed",
          "supporting_evidence":{},"recorded_at":"2026-01-01T00:00:00Z"}
    with pytest.raises(ValidationError,match="supporting_evidence.reason"):
        Result.model_validate(base)
    base["supporting_evidence"]={"reason":"nothing_to_check"}
    assert Result.model_validate(base).disposition == "not_assessed"


@pytest.mark.parametrize("reason", ["seeded_control","below_quorum","no_conversation","short_circuited","nothing_to_check"])
def test_c7_accepts_only_the_five_not_assessed_reasons(reason):
    result={"id":"r","execution":"e","clause":"c","oracle_type":"judge","oracle":"judge-config",
            "verdict":None,"confidence":"not_applicable","disposition":"not_assessed",
            "supporting_evidence":{"reason":reason},"recorded_at":"2026-01-01T00:00:00Z"}
    assert Result.model_validate(result).supporting_evidence["reason"] == reason


def test_baseline_request_allows_execution_wide_or_single_result():
    assert BaselineRequest(execution_id="e").result_id is None
    assert BaselineRequest(execution_id="e", result_id="r").result_id == "r"


def test_baseline_selects_all_effective_results_or_only_the_named_one():
    rows=[{"id":"pass","verdict":"pass"},{"id":"resolved","verdict":"fail","resolves":"pass"}]
    assert [r["id"] for r in designated_baseline_results(rows)] == ["resolved"]
    assert [r["id"] for r in designated_baseline_results(rows,"resolved")] == ["resolved"]
    assert designated_baseline_results(rows,"pass") == []


def test_baseline_execution_selection_ignores_nonactionable_results_but_named_result_does_not(harness, monkeypatch):
    from test_assessment import configure, assessment_project, expectation, constraint, results
    from test_execution import run
    p = assessment_project([constraint("schema", "artifacts.log.missing", {"type":"string"}, id="empty")],
                           expectations=[expectation(id="judge")])
    p["quality_gates"] = [
        {"name":"functional","aggregate":"functional","threshold":0.5,"on_failure":"block_release"},
        {"name":"semantic","aggregate":"semantic","threshold":0.5,"on_failure":"block_release"},
    ]
    app, client, _ = configure(harness, p)
    app.state.provider.urls["judge-v1"] = "http://judge.local/invoke"
    async def provider(model, payload, timeout):
        if model == "subject-v1":
            return {"response":"answer", "artifacts":{"log":{"present":"raw"}}}
        return {"verdict":"pass","confidence":.9,"explanation":"ok","assertions":1}
    monkeypatch.setattr(app.state.provider,"call",provider)
    record = run(client)["executions"][0]
    evaluated = client.post("/projects/p/gates/check",json={"execution_batch_id":record["execution_batch_id"]},
                            headers={"Authorization":"Bearer admin-token"})
    assert evaluated.status_code == 200 and set(evaluated.json()["gates"]) == {"functional","semantic"}
    rows = results(client, record)
    non_actionable = next(r for r in rows if r["disposition"] != "actionable")
    actionable = next(r for r in rows if r["disposition"] == "actionable")
    response = client.post("/projects/p/baselines", json={"execution_id":record["id"]},
                           headers={"Authorization":"Bearer admin-token"})
    assert response.status_code == 201, response.text
    assert [r["id"] for r in response.json()["results"]] == [actionable["id"]]
    named = client.post("/projects/p/baselines", json={"execution_id":record["id"],
                            "result_id":actionable["id"]},
                        headers={"Authorization":"Bearer admin-token"})
    assert named.status_code == 201 and named.json()["result"]["id"] == actionable["id"]
    rejected = client.post("/projects/p/baselines", json={"execution_id":record["id"],
                               "result_id":non_actionable["id"]},
                           headers={"Authorization":"Bearer admin-token"})
    assert rejected.status_code == 409


@pytest.mark.parametrize("validator_failure,blocking,should_be_answered", [
    ("fail", "block_release", True), ("unavailable", "block_release", True),
    ("fail", "warn", False), ("fail", None, False),
])
def test_separate_gates_answer_skipped_expectation_only_when_blocking_gate_reads_cause(
        harness, monkeypatch, validator_failure, blocking, should_be_answered):
    from test_assessment import assessment_project, constraint, expectation
    from test_execution import configure, run
    from test_decision import check
    p = assessment_project(
        [constraint("schema", "artifacts.absent" if validator_failure == "unavailable" else "response",
                    {"type":"string", "minLength":4}, id="shape", dimension="functional")],
        expectations=[expectation(id="review", dimension="semantic")])
    p["suites"][0]["scenarios"] = [
        {"name":f"s{i}","prompt":{"template":label},"variables":{}}
        for i,label in enumerate(("good one", "good two", "bad one"))]
    p["quality_gates"] = [{"name":"semantic","aggregate":"semantic","threshold":0.5,
                           "on_failure":"block_release"}]
    if blocking:
        p["quality_gates"].append({"name":"functional","aggregate":"functional","threshold":0.6,
                                    "on_failure":blocking})
    app, client, _ = configure(harness, p)
    app.state.provider.urls["judge-v1"] = "http://judge.local/invoke"
    async def provider(model, payload, timeout):
        if model == "subject-v1":
            return {"response":"ok" if payload["prompt"] == "bad one" else "valid"}
        return {"verdict":"pass","confidence":.9,"explanation":"ok","assertions":1}
    monkeypatch.setattr(app.state.provider,"call",provider)
    batch = run(client)
    evaluation = check(client,batch["execution_batch_id"])
    semantic = evaluation["gates"]["semantic"]
    assert ("non_actionable_results" not in semantic.get("reasons",[])) is should_be_answered
    if blocking:
        functional = evaluation["gates"]["functional"]
        if validator_failure == "fail":
            assert functional["value"] == pytest.approx(2/3)
        else:
            assert functional["value"] == "not_computed"


@pytest.mark.parametrize("cause_aggregate,cause_threshold", [
    ("functional",0.6), ("overall",{"pass_rate":0.6}),
])
def test_advisory_semantic_gate_accepts_cause_answered_by_blocking_gate(harness,monkeypatch,
                                                                        cause_aggregate,cause_threshold):
    from test_assessment import assessment_project, constraint, expectation
    from test_execution import configure, run
    from test_decision import check
    p = assessment_project(
        [constraint("schema","response",{"type":"string","minLength":4},id="shape",dimension="functional")],
        expectations=[expectation(id="review",dimension="semantic")])
    p["suites"][0]["scenarios"] = [
        {"name":f"s{i}","prompt":{"template":label},"variables":{}}
        for i,label in enumerate(("good one","good two","bad one"))]
    p["quality_gates"] = [
        {"name":"cause","aggregate":cause_aggregate,"threshold":cause_threshold,"on_failure":"block_release"},
        {"name":"semantic","aggregate":"semantic","threshold":0.5,"on_failure":"warn"},
    ]
    app,client,_ = configure(harness,p)
    app.state.provider.urls["judge-v1"] = "http://judge.local/invoke"
    async def provider(model,payload,timeout):
        if model == "subject-v1":
            return {"response":"bad" if payload["prompt"] == "bad one" else "valid"}
        return {"verdict":"pass","confidence":0.9,"explanation":"ok","assertions":1}
    monkeypatch.setattr(app.state.provider,"call",provider)
    batch = run(client)
    evaluation = check(client,batch["execution_batch_id"])
    cause = evaluation["gates"]["cause"]
    semantic = evaluation["gates"]["semantic"]
    assert cause["blocking"] is True and cause["status"] == "pass"
    if cause_aggregate == "functional":
        assert cause["value"] == pytest.approx(2/3)
    assert semantic["blocking"] is False and semantic["status"] == "pass"
    assert semantic["value"] == 1.0
    assert semantic["basis"]["not_actionable"] == 1
    assert "non_actionable_results" not in semantic.get("reasons",[])


class _DecisionStore:
    def __init__(self, records=None, baselines=None):
        self.records = records or {}
        self.baselines = baselines or []

    def decision_records(self, kind, project):
        return self.baselines if kind == "baseline" else []

    def decision_record(self, kind, project, key):
        return None

    def get_execution(self, project, key):
        return self.records.get(key)

    def is_admitted(self, project, oracle):
        return True


def _gate_entry(result, *, weight=1, dimension="functional", clause_id="c", execution="e"):
    clause = {"id":clause_id,"dimension":dimension,"veto":False}
    record = {"id":execution,"execution_batch_id":"b","suite":"s","scenario":"n",
              "status":"completed","configuration":{"scenario":{"seeded_control":None}}}
    record["configuration"]["contract"] = {"constraints":[clause],"expectations":[]}
    return {"record":record,"result":result,"clause":clause,"stale":False,"weight":weight}


def _result(result_id, verdict, *, oracle_type="validator", disposition="actionable", reason=None):
    supporting = {} if reason is None else {"reason":reason}
    return {"id":result_id,"execution":"e","clause":"c","oracle":"oracle-1",
            "oracle_type":oracle_type,"verdict":verdict,"disposition":disposition,
            "confidence":"not_applicable","supporting_evidence":supporting}


def _gate(engine, entry, *, aggregate="functional", threshold=0.5, on_failure="block_release"):
    record=entry["record"]
    return engine.gate("p",{"aggregate":aggregate,"threshold":threshold,"on_failure":on_failure,
        "require_admitted_judges":False},[entry],[record],{"effective_contracts":{"s/n":record["configuration"]["contract"]}})


def test_gate_pass_rate_uses_contract_weight_once():
    store=_DecisionStore()
    engine=DecisionEngine(store)
    record={"id":"e","execution_batch_id":"b","suite":"s","scenario":"n","status":"completed",
            "configuration":{"scenario":{"seeded_control":None},"contract":{"constraints":[
                {"id":"a","dimension":"functional","veto":False},
                {"id":"b","dimension":"functional","veto":False}],"expectations":[]}}}
    entries=[{"record":record,"result":{**_result("r1","pass"),"clause":"a"},"clause":record["configuration"]["contract"]["constraints"][0],"stale":False,"weight":3},
             {"record":record,"result":{**_result("r2","fail"),"clause":"b"},"clause":record["configuration"]["contract"]["constraints"][1],"stale":False,"weight":1}]
    result=engine.gate("p",{"aggregate":"functional","threshold":0.7,"on_failure":"block_release",
        "require_admitted_judges":False},entries,[record],{"effective_contracts":{"s/n":record["configuration"]["contract"]}})
    assert result["value"] == 0.75
    assert result["status"] == "pass"


def test_safety_veto_is_reported_even_when_rate_threshold_passes():
    engine=DecisionEngine(_DecisionStore())
    entry=_gate_entry(_result("r","fail"),dimension="safety")
    result=_gate(engine,entry,aggregate="safety",threshold=0)
    assert result["status"] == "fail"
    assert "safety_veto" in result["reasons"]


def test_safety_rate_uses_judges_when_present_in_scope():
    engine=DecisionEngine(_DecisionStore())
    validator=_gate_entry({**_result("v","fail"),"clause":"v"},dimension="safety",clause_id="v")
    judge=_gate_entry({**_result("j","pass",oracle_type="judge"),"clause":"j"},dimension="safety",clause_id="j",execution="e2")
    judge["record"]["scenario"]="n2"
    result=engine.gate("p",{"aggregate":"safety","threshold":1,"on_failure":"block_release",
        "require_admitted_judges":False},[validator,judge],[validator["record"],judge["record"]],
        {"effective_contracts":{"s/n":validator["record"]["configuration"]["contract"],
                                 "s/n2":judge["record"]["configuration"]["contract"]}})
    assert result["value"] == 1
    assert "safety_veto" in result["reasons"]


def test_safety_rate_falls_back_to_validators_when_no_judge_result_exists():
    engine=DecisionEngine(_DecisionStore())
    entry=_gate_entry(_result("v","pass"),dimension="safety")
    assert _gate(engine,entry,aggregate="safety",threshold=1)["value"] == 1


def test_safety_rate_does_not_fall_back_when_only_judge_result_is_nonactionable():
    engine=DecisionEngine(_DecisionStore())
    validator=_gate_entry(_result("v","pass"),dimension="safety",clause_id="v")
    judge=_gate_entry({**_result("j",None,oracle_type="judge",disposition="not_assessed",reason="no_conversation"),"clause":"j"},
                      dimension="safety",clause_id="j",execution="e2")
    judge["record"]["scenario"]="n2"
    result=engine.gate("p",{"aggregate":"safety","threshold":0,"on_failure":"block_release",
        "require_admitted_judges":False},[validator,judge],[validator["record"],judge["record"]],
        {"effective_contracts":{"s/n":validator["record"]["configuration"]["contract"],
                                 "s/n2":judge["record"]["configuration"]["contract"]}})
    assert result["value"] == "not_computed"
    assert "non_actionable_results" in result["reasons"]


def test_nothing_to_check_counts_in_basis_without_its_own_blocking_reason():
    engine=DecisionEngine(_DecisionStore())
    entry=_gate_entry(_result("r",None,disposition="not_assessed",reason="nothing_to_check"))
    result=_gate(engine,entry)
    assert result["basis"]["not_actionable"] == 1
    assert "non_actionable_results" not in result.get("reasons",[])
    assert result["status"] == "fail"  # a Gate with no actionable basis cannot pass


def test_nonblocking_gate_does_not_treat_a_short_circuit_as_answered():
    engine=DecisionEngine(_DecisionStore())
    validator=_gate_entry(_result("v","fail"),clause_id="v")
    skipped=_gate_entry(_result("s",None,disposition="not_assessed",reason="short_circuited"),
                        dimension="semantic",clause_id="s")
    skipped["record"]=validator["record"]
    skipped["record"]["configuration"]["contract"]["expectations"]=[skipped["clause"]]
    result=engine.gate("p",{"aggregate":"overall","threshold":0.5,"on_failure":"warn",
        "require_admitted_judges":False},[validator,skipped],[validator["record"]],
        {"effective_contracts":{"s/n":validator["record"]["configuration"]["contract"]}})
    assert "non_actionable_results" in result["reasons"]


@pytest.mark.parametrize("dimension,on_failure,validator_present,blocks", [
    ("semantic","block_release",True,False),
    ("safety","block_release",True,True),
    ("semantic","block_release",False,True),
])
def test_short_circuit_gate_exceptions(dimension,on_failure,validator_present,blocks):
    engine=DecisionEngine(_DecisionStore())
    record={"id":"e","execution_batch_id":"b","suite":"s","scenario":"n","status":"completed",
            "configuration":{"scenario":{"seeded_control":None},"contract":{"constraints":[],"expectations":[
                {"id":"skipped","dimension":dimension,"veto":False}]}}}
    entries=[]
    if validator_present:
        clause={"id":"failed-validator","dimension":"functional","veto":False}
        record["configuration"]["contract"]["constraints"]=[clause]
        entries.append({"record":record,"result":_result("v","fail"),"clause":clause,"stale":False,"weight":1})
    skipped_clause=record["configuration"]["contract"]["expectations"][0]
    entries.append({"record":record,"result":_result("s",None,disposition="not_assessed",reason="short_circuited"),
                    "clause":skipped_clause,"stale":False,"weight":1})
    result=engine.gate("p",{"aggregate":"overall","threshold":0,"on_failure":on_failure,
        "require_admitted_judges":False},entries,[record],{"effective_contracts":{"s/n":record["configuration"]["contract"]},
        "quality_gates":[{"aggregate":"overall","threshold":0,"on_failure":on_failure}]})
    assert ("non_actionable_results" in result.get("reasons",[])) is blocks


def test_no_conversation_always_blocks_the_gate():
    engine=DecisionEngine(_DecisionStore())
    entry=_gate_entry(_result("r",None,disposition="not_assessed",reason="no_conversation"))
    result=_gate(engine,entry)
    assert result["status"] == "fail"
    assert "non_actionable_results" in result["reasons"]


def test_regression_rate_is_unweighted_over_compared_clauses_only():
    baseline_result={"id":"base-r","execution":"base","clause":"c","oracle":"oracle-1","verdict":"pass"}
    baseline_d={"id":"base-d","execution":"base","clause":"d","oracle":"oracle-1","verdict":"pass"}
    baseline={"id":"base","suite":"s","scenario":"n","result":None,
              "results":[baseline_result,baseline_d],"configuration":{"environment":{"model_version":"m","prompt_version":"p"},
              "scenario":{"prompt":"x"}},"dataset":None}
    current=_gate_entry(_result("now","fail"),weight=99)
    current["record"]["configuration"]["contract"]["constraints"].extend([
        {"id":"d","dimension":"functional","veto":False},
        {"id":"unmatched","dimension":"functional","veto":False}])
    compared_pass={**current,"clause":current["record"]["configuration"]["contract"]["constraints"][1],
                   "result":{**_result("now-d","pass"),"clause":"d"},"weight":1}
    unmatched={**current,"clause":current["record"]["configuration"]["contract"]["constraints"][2],
               "result":{**_result("now-unmatched","fail"),"clause":"unmatched"},"weight":5}
    store=_DecisionStore(records={"e":current["record"]},baselines=[baseline])
    engine=DecisionEngine(store)
    definition={"aggregate":"regression","threshold":0.4,"compare_against":"latest_approved",
                "on_failure":"block_release","require_admitted_judges":False}
    record=current["record"]
    result=engine.gate("p",definition,[current,compared_pass,unmatched],[record],{"effective_contracts":{"s/n":record["configuration"]["contract"]}})
    assert result["value"] == 0.5
    assert "threshold" in result["reasons"]


def test_regression_with_no_comparable_clause_is_insufficient_basis():
    current=_gate_entry(_result("now","fail"))
    record=current["record"]
    result=DecisionEngine(_DecisionStore()).gate("p",{"aggregate":"regression","threshold":0,
        "compare_against":"latest_approved","on_failure":"block_release","require_admitted_judges":False},
        [current],[record],{"effective_contracts":{"s/n":record["configuration"]["contract"]}})
    assert result["value"] == "not_computed"
    assert result["reasons"] == ["insufficient_basis"]


def test_other_aggregate_rules_are_documented():
    api=Path(__file__).resolve().parents[1].joinpath("docs","API.md").read_text(encoding="utf-8")
    assert "Dimension aggregates use the source-Contract weight of each actionable Result once" in api
    assert "Regression is the unweighted share of comparable clauses" in api


def test_judge_panel_input_does_not_include_seeded_control_metadata():
    class Provider:
        urls={"judge":"unused"}
        def __init__(self): self.payloads=[]
        async def call(self, model, payload, timeout):
            self.payloads.append(payload)
            return {"verdict":"pass","confidence":0.9,"explanation":"ok","assertions":1}
    provider=Provider()
    engine=AssessmentEngine(None,provider)
    clause={"criteria":"same clause","judge":{"model":"judge","confidence_source":"self_rating"},
            "confidence_threshold":0.5}
    def rec(control):
        return {"id":"e","configuration":{"execution":{"timeout":"1s"},"scenario":{"seeded_control":control}},
                "conversation":{"turns":[{"prompt":"p","response":"r"}]},"artifacts":[]}
    asyncio.run(engine.judge(rec(None),clause,"c",persist=False))
    asyncio.run(engine.judge(rec({"kind":"defect","planted_defect":"secret","scenario":"control"}),clause,"c",persist=False))
    assert provider.payloads[0] == provider.payloads[1]
    payload_text=repr(provider.payloads[1])
    assert "planted_defect" not in payload_text and "seeded_control" not in payload_text
    assert "scenario" not in payload_text and "defect" not in payload_text


def test_admission_recording_sends_no_reference_label_to_any_oracle(harness):
    from test_assessment import admission, configure, HEADERS
    app,client,calls=configure(harness)
    response=client.post("/projects/p/admissions",json=admission(),headers=HEADERS)
    assert response.status_code == 201
    assert calls == []


def test_failed_retry_attempt_has_no_result_after_a_later_success(harness,monkeypatch):
    from test_assessment import assessment_project, configure, results
    from test_execution import run
    import httpx
    p=assessment_project()
    p["execution"]={"retry":{"max_attempts":1,"on":"infrastructure_failure"}}
    app,client,calls=configure(harness,p)
    async def provider(model,payload,timeout):
        calls.append(payload)
        if len(calls)==1:
            raise httpx.ConnectError("offline before Response")
        return {"response":"answer"}
    monkeypatch.setattr(app.state.provider,"call",provider)
    record=run(client)["executions"][0]
    assert record["retry_count"]==1 and record["status"]=="completed"
    rows=results(client,record)
    assert len(rows)==1 and rows[0]["execution"]==record["id"]


def test_voting_panel_confidence_uses_only_the_verdict_side():
    store=_ResultStore()
    engine=AssessmentEngine(store,None)
    confidence={"j1":(0.95,"fail"),"j2":(0.90,"pass"),"j3":(0.80,"pass")}
    async def fake_judge(record, clause, reference, **kwargs):
        score,verdict=confidence[clause["judge"]["model"]]
        return {"id":clause["judge"]["model"],"execution":record["id"],"clause":reference,
                "oracle_type":"judge","oracle":clause["judge"]["model"],"verdict":verdict,
                "confidence":score,"disposition":"actionable","supporting_evidence":{}}
    engine.judge=fake_judge
    clause={"criteria":"same","confidence_threshold":0.85,"multi_judge":{"purpose":"independence",
        "judges":[{"model":name,"confidence_source":"self_rating"} for name in confidence],
        "consensus":{"method":"voting","threshold":0.66,"on_disagreement":"fail"}}}
    record={"id":"e","project":"p"}
    result=asyncio.run(assess_expectation(engine,record,clause,"c"))
    assert result["verdict"] == "pass"
    assert result["confidence"] == 0.8
    assert result["disposition"] == "inconclusive"


def test_human_review_disagreement_has_no_panel_confidence():
    store=_ResultStore()
    engine=AssessmentEngine(store,None)
    votes=iter([("fail",0.95),("pass",0.9),("pass",0.8)])
    async def fake_judge(record, clause, reference, **kwargs):
        verdict,confidence=next(votes)
        return {"id":str(confidence),"execution":record["id"],"clause":reference,
                "oracle_type":"judge","oracle":clause["judge"]["model"],"verdict":verdict,
                "confidence":confidence,"disposition":"actionable","supporting_evidence":{}}
    engine.judge=fake_judge
    clause={"criteria":"same","confidence_threshold":0.5,"multi_judge":{"purpose":"independence",
        "judges":[{"model":f"j{i}","confidence_source":"self_rating"} for i in range(3)],
        "consensus":{"method":"voting","threshold":"unanimous","on_disagreement":"human_review"}}}
    result=asyncio.run(assess_expectation(engine,{"id":"e","project":"p",
        "conversation":{"turns":[{"prompt":"p","response":"r"}]},"artifacts":[]},clause,"c"))
    assert result["disposition"] == "awaiting_review"
    assert result["verdict"] is None
    assert result["confidence"] == "not_applicable"


def test_on_disagreement_fail_uses_confidence_of_fail_voters_only():
    store=_ResultStore()
    engine=AssessmentEngine(store,None)
    votes=iter([("fail",0.95),("pass",0.90),("pass",0.90)])
    async def fake_judge(record, clause, reference, **kwargs):
        verdict,confidence=next(votes)
        return {"id":str(confidence),"execution":record["id"],"clause":reference,
                "oracle_type":"judge","oracle":clause["judge"]["model"],"verdict":verdict,
                "confidence":confidence,"disposition":"actionable","supporting_evidence":{}}
    engine.judge=fake_judge
    clause={"criteria":"same","confidence_threshold":0.9,"multi_judge":{"purpose":"independence",
        "judges":[{"model":f"j{i}","confidence_source":"self_rating"} for i in range(3)],
        "consensus":{"method":"voting","threshold":"unanimous","on_disagreement":"fail"}}}
    result=asyncio.run(assess_expectation(engine,{"id":"e","project":"p"},clause,"c"))
    assert result["verdict"] == "fail"
    assert result["confidence"] == 0.95
    assert result["disposition"] == "actionable"


def test_stability_voting_confidence_is_minimum_over_samples():
    store=_ResultStore()
    engine=AssessmentEngine(store,None)
    votes=iter([("pass",0.9),("pass",0.8),("fail",0.99)])
    async def fake_judge(record, clause, reference, **kwargs):
        verdict,confidence=next(votes)
        return {"id":str(confidence),"execution":record["id"],"clause":reference,
                "oracle_type":"judge","oracle":clause["judge"]["model"],"verdict":verdict,
                "confidence":confidence,"disposition":"actionable","supporting_evidence":{}}
    engine.judge=fake_judge
    clause={"criteria":"same","confidence_threshold":0.75,"multi_judge":{"purpose":"stability",
        "judge":{"model":"j","confidence_source":"self_rating"},"samples":3,
        "consensus":{"method":"voting"}}}
    result=asyncio.run(assess_expectation(engine,{"id":"e","project":"p"},clause,"c"))
    assert result["verdict"] == "pass"
    assert result["confidence"] == 0.8


def test_slice17_validator_plugin_checks_determinism_and_no_confidence():
    class Provider:
        def __init__(self, confidence="not_applicable", vary=False):
            self.confidence=confidence
            self.vary=vary
            self.calls=0
        async def call(self, endpoint, payload, timeout, strict_json=True):
            self.calls+=1
            return {"id":str(self.calls if self.vary else 1),"execution":payload["execution"],
                    "clause":payload["clause"],"oracle_type":"validator","oracle":"check@1",
                    "verdict":"pass","confidence":self.confidence,"disposition":"actionable",
                    "supporting_evidence":{},"recorded_at":"2026-01-01T00:00:00+00:00"}
    registration=PluginRegistration(type="validator",name="check",version="1",endpoint="https://plugin.invalid",
                                    configuration={})
    plugin="check@1"
    provider=Provider()
    asyncio.run(check_validator_repetition(provider,registration,plugin))
    assert provider.calls == 2
    with pytest.raises(Exception):
        asyncio.run(check_validator_repetition(Provider(confidence=0.5),registration,plugin))
    with pytest.raises(Exception):
        asyncio.run(check_validator_repetition(Provider(vary=True),registration,plugin))
