"""Slice 18 regressions derived from AQEF 1.0-CR2 draft text."""
import asyncio
import pytest
from pydantic import ValidationError

from engine.assessment import AssessmentEngine
from engine.models.contract import MultiJudgeConfig
from engine.validators import NothingToCheck, select_target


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


class _ResultStore:
    def __init__(self):
        self.rows = []

    def append_result(self, project, row):
        self.rows.append(row)
        return row


def _execution(status):
    return {"id":"execution-1","project":"p","status":status,"artifacts":[],
        "conversation":None if status != "completed" else {"turns":[{"prompt":"p","response":"r"}]},
        "configuration":{"validators":{},"contract":{
            "constraints":[{"id":"required","validator":"schema","target":"response",
                "expected":{"type":"string"},"veto":False,"dimension":"functional"}],
            "expectations":[{"id":"review","criteria":"check result","judge":
                {"model":"judge","confidence_source":"self_rating"},"confidence_threshold":0.5,
                "dimension":"semantic"}]},"execution":{"timeout":"1s"},"environment":{}}}


def test_execution_without_conversation_records_each_clause_reason():
    store = _ResultStore()
    asyncio.run(AssessmentEngine(store, None).assess(_execution("failed")))
    assert len(store.rows) == 2
    assert {r["supporting_evidence"]["reason"] for r in store.rows} == {"no_conversation"}
    assert all(r["disposition"] == "not_assessed" for r in store.rows)


def test_unavailable_validator_records_skipped_expectation():
    store = _ResultStore()
    record = _execution("completed")
    record["configuration"]["contract"]["constraints"][0]["target"] = "artifacts.missing"
    asyncio.run(AssessmentEngine(store, None).assess(record))
    assert [r["supporting_evidence"].get("reason") for r in store.rows] == [None, "short_circuited"]
    assert store.rows[1]["disposition"] == "not_assessed"
