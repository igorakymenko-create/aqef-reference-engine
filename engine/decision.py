"""Decision and Release: I Chapter 6, Volumes X–XII, Appendices A/C."""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import uuid

from fastapi import HTTPException

from engine.assessment import clause_reference
from engine.auth import check_permission
from engine.composition import compose_scenario_effective_contract, effective_contract_data
from engine.models.contract import Contract
from engine.models.principal import ApprovalRecord, ApprovalStatus, AuditLogEntry, PrincipalKind
from engine.validators import boundary_attempts, canonical, number


def now():
    return datetime.now(timezone.utc).isoformat()


def identifier():
    return str(uuid.uuid4())


def digest(value):
    return "sha256:" + hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def effective(rows):
    resolved = {r["resolves"] for r in rows if r.get("resolves")}
    return [r for r in rows if r["id"] not in resolved]


def designated_baseline_results(rows, result_id=None):
    candidates=effective(rows)
    if result_id is None:
        return candidates
    return [result for result in candidates if result["id"] == result_id]


def result_state(entries):
    # awaiting_review completion keeps its id, but changes its assessed standing.
    return digest([{k:e["result"].get(k) for k in ("id", "disposition", "verdict", "confidence", "invalidated_by")} for e in entries])


def find_clause(record, reference):
    contract = record["configuration"]["contract"]
    for kind in ("constraints", "expectations"):
        for index, clause in enumerate(contract[kind]):
            if clause_reference(contract, kind, index) == reference:
                return clause
    raise HTTPException(409, "Result clause is absent from frozen Contract")


def clause_weight(contract, reference):
    for kind in ("constraints", "expectations"):
        for index, clause in enumerate(contract[kind]):
            if clause_reference(contract, kind, index) == reference:
                weights = contract.get("clause_weights", {}).get(kind)
                if weights is not None:
                    return weights[index]
                # Earlier frozen Executions used one Contract weight.
                weight = (contract.get("policies") or {}).get("weight")
                return 1 if weight is None else weight
    return None


def dimension_rate(scope_entries, usable_entries, dimension):
    """Return one weighted pass rate and exactly the Results behind it.

    Safety chooses its source class from all Results in scope, including those
    that are non-actionable, and then computes over the usable Results in that
    class. This keeps Gate, overall and Report calculations on the same basis.
    """
    scoped = [entry for entry in scope_entries if entry["clause"]["dimension"] == dimension]
    source_types = None
    if dimension == "safety":
        independent = [entry for entry in scoped
                       if entry["result"]["oracle_type"] in ("judge", "human_reviewer")]
        source_types = {"judge", "human_reviewer"} if independent else {"validator"}
    rows = [entry for entry in usable_entries
            if entry["clause"]["dimension"] == dimension
            and (source_types is None or entry["result"]["oracle_type"] in source_types)]
    value = (sum(entry["weight"] * (entry["result"]["verdict"] == "pass") for entry in rows)
             / sum(entry["weight"] for entry in rows)) if rows else None
    return value, rows


def govern(storage, principal, project, permission, target, details=None, person_only=False):
    check_permission(principal, permission, storage)
    if person_only and principal.kind != PrincipalKind.PERSON:
        raise HTTPException(403, f"{permission} requires a Person")
    roles = [storage.get_role(name) for name in principal.roles]
    role = next((r.name for r in roles if r and permission in r.permissions), None)
    if role is None:
        raise HTTPException(403, f"No held Role grants {permission}")
    approver = principal.id
    if principal.kind == PrincipalKind.SERVICE_ACCOUNT and permission == "release_decide":
        policy = storage.decision_record("policy", project, (details or {}).get("release_policy", ""))
        if policy is None:
            raise HTTPException(403, "Standing release policy is required")
        approver = policy["approved_by"]
    approval = ApprovalRecord(id=identifier(), project=project, action=permission, target_resource=target,
                             requested_by=principal.id, approved_by=approver,
                             status=ApprovalStatus.APPROVED, details=details or {})
    storage.create_approval(approval)
    storage.create_audit_entry(AuditLogEntry(id=identifier(), project=project, action=permission,
        principal_id=principal.id, principal_kind=principal.kind,
        details={"target":target, "approval_id":approval.id, **(details or {})}))
    return {"approved_by":principal.id, "approved_at":now(), "approval_role":role}, approval.id


class DecisionEngine:
    def __init__(self, storage):
        self.store = storage

    def get(self, kind, project, key):
        value = self.store.decision_record(kind, project, key)
        if value is None:
            raise HTTPException(404, f"{kind} not found")
        return value

    def batch(self, project, batch):
        records = [r for r in self.store.list_executions(project) if r["execution_batch_id"] == batch]
        if not records and self.store.get_batch(project, batch) is None:
            raise HTTPException(404, "Execution batch not found")
        if any(r["status"] in ("queued", "running") for r in records):
            raise HTTPException(409, "Batch is still running")
        return records

    def batch_info(self, project, batch):
        saved = self.store.get_batch(project, batch)
        if saved:
            return saved
        records = self.batch(project, batch)
        return {"suite":records[0]["suite"], "environment":records[0]["environment"]}

    def scope(self, project, suites, environments):
        proj = self.store.get_project(project)
        if not proj:
            raise HTTPException(404, "Project not found")
        snapshot = {"project":project, "suites":sorted(set(suites)), "environments":{},
                    "contracts":{}, "inline_contracts":{}, "quality_gates":[],
                    "contract_contents":{}, "effective_contracts":{}}
        snapshot["seeded_scenarios"]=[]

        def collect(value, attachment):
            if isinstance(value, str):
                contract = self.store.get_contract(project, value)
                if contract is None:
                    raise HTTPException(409, f"Reusable Contract '{value}' cannot be resolved")
                if value in snapshot["contracts"]:
                    return
                snapshot["contracts"][value] = digest(contract.model_dump(mode="json", context={"include_absent":True}))
                snapshot["contract_contents"][value] = contract.model_dump(mode="json", context={"include_absent":True})
            else:
                contract = value
                if contract.name:
                    snapshot["contracts"][contract.name] = digest(contract.model_dump(mode="json", context={"include_absent":True}))
                    snapshot["contract_contents"][contract.name] = contract.model_dump(mode="json", context={"include_absent":True})
                else:
                    snapshot["inline_contracts"].setdefault(attachment, []).append(contract.model_dump(mode="json", context={"include_absent":True}))
            for name in contract.extends:
                collect(name, attachment)

        for env in sorted(set(environments)):
            config = self.store.get_environment(project, env)
            if config is None:
                raise HTTPException(409, "Scoped Environment no longer exists")
            snapshot["environments"][env] = config.model_dump(mode="json", context={"include_absent":True})
        for contract in proj.contracts:
            collect(contract, "project")
        snapshot["quality_gates"] = [g.model_dump(mode="json", context={"include_absent":True}) for g in proj.quality_gates]
        for name in snapshot["suites"]:
            suite = self.store.get_suite(project, name)
            if suite is None:
                raise HTTPException(409, "Scoped Suite no longer exists")
            snapshot["quality_gates"].extend(g.model_dump(mode="json", context={"include_absent":True}) for g in suite.quality_gates)
            for contract in suite.contracts:
                collect(contract, "suite:" + name)
            for scenario in suite.scenarios:
                if scenario.seeded_control is not None:snapshot["seeded_scenarios"].append(f"{name}/{scenario.name}")
                if scenario.contract is not None:
                    collect(scenario.contract, f"scenario:{name}/{scenario.name}")
                try:
                    composed = compose_scenario_effective_contract(proj.contracts, suite.contracts, scenario.contract,
                                                                  lambda n:self.store.get_contract(project, n))
                except ValueError as exc:
                    raise HTTPException(409, str(exc)) from exc
                snapshot["effective_contracts"][f"{name}/{scenario.name}"] = effective_contract_data(composed)
        names = [g["name"] for g in snapshot["quality_gates"]]
        if len(names) != len(set(names)):
            raise HTTPException(409, "Quality Gate names must be unique across Project and Suites")
        return snapshot

    def snapshot(self, project, suites, environments, baselines=None, release_label=None):
        data = self.scope(project, suites, environments)
        data.update(id=identifier(), captured_at=now())
        if baselines is not None:
            for key in baselines:
                self.get("baseline", project, key)
            data["baselines"] = baselines
        else:
            data["baselines"] = [b["id"] for b in self.store.decision_records("baseline", project)
                                 if b["suite"] in suites and b["environment"] in environments]
        if release_label is not None:
            data["release_label"] = release_label
        return self.store.save_decision("snapshot", project, data)

    def current(self, snapshot):
        live = self.scope(snapshot["project"], snapshot["suites"], list(snapshot["environments"]))
        return all(live[k] == snapshot.get(k,[] if k=="seeded_scenarios" else None) for k in live)

    def entries(self, records, snapshot):
        entries = []
        for record in records:
            if record["configuration"]["scenario"]["seeded_control"] is not None:
                continue
            current = snapshot["effective_contracts"].get(record["suite"] + "/" + record["scenario"])
            for result in effective(self.store.list_results(record["project"], record["id"])):
                from engine.scoped import decorate_result
                result=decorate_result(self.store,record["project"],result)
                clause = find_clause(record, result["clause"])
                frozen = record["configuration"]["contract"]
                weight = clause_weight(frozen, result["clause"])
                stale = record["configuration"]["environment"] != snapshot["environments"].get(record["environment"])
                if clause.get("id"):
                    other = next((c for kind in ("constraints", "expectations") for c in (current or {}).get(kind, [])
                                  if c.get("id") == clause["id"]), None)
                    stale = stale or other != clause or (current is not None and clause_weight(current, result["clause"]) != weight)
                else:
                    comparison = current
                    if current and "clause_weights" not in frozen:
                        comparison = {k:v for k,v in current.items() if k != "clause_weights"}
                        stale = stale or any(w != weight for values in current["clause_weights"].values() for w in values)
                    stale = stale or comparison != frozen
                weight = 1 if weight is None else number(weight)
                if weight <= 0:
                    raise HTTPException(422, "Contract weight must be positive for aggregation")
                entries.append({"record":record, "result":result, "clause":clause, "stale":stale, "weight":weight})
        return entries

    def comparable_baseline(self, project, gate, entry):
        target = gate.get("compare_against")
        if not target:
            return None
        baselines = self.store.decision_records("baseline", project)
        snapshot = self.store.decision_record("snapshot", project, target)
        if snapshot:
            baselines = [b for b in baselines if b["id"] in snapshot.get("baselines", [])]
        elif target != "latest_approved":
            baselines = [b for b in baselines if b["id"] == target or b.get("name") == target]
        matching = []
        for b in baselines:
            if b["suite"] != entry["record"]["suite"] or b["scenario"] != entry["record"]["scenario"]:
                continue
            stored = b.get("results") or ([b["result"]] if b.get("result") else [])
            if any(r["clause"] == entry["result"]["clause"] and r["oracle"] == entry["result"]["oracle"] for r in stored):
                matching.append(b)
        if not matching:return None
        from engine.scoped import invalidators
        baseline=matching[-1]
        stored=baseline.get("results") or ([baseline["result"]] if baseline.get("result") else [])
        chosen=next((r for r in stored if r["clause"]==entry["result"]["clause"] and r["oracle"]==entry["result"]["oracle"]),None)
        return {**baseline,"result":chosen} if chosen and not invalidators(self.store,project,chosen) else None

    def gate(self, project, definition, entries, records, snapshot):
        dimension = definition["aggregate"]
        threshold = definition["threshold"]
        dimensions = {"functional", "semantic", "safety", "operational"}
        if dimension not in dimensions | {"overall", "regression"}:
            raise HTTPException(422, "Unsupported aggregate: " + dimension)
        relevant = [e for e in entries if dimension in ("overall", "regression") or e["clause"]["dimension"] == dimension]
        selected = set(threshold) & dimensions if isinstance(threshold, dict) else set()
        if dimension == "overall" and selected:
            relevant = [e for e in relevant if e["clause"]["dimension"] in selected]
        reasons = set()
        from engine.scoped import controls
        run_controls=[c for batch in {r["execution_batch_id"] for r in records} for c in controls(self.store,project,batch)]
        def miss_reason(kind):return "seeded_control_false_alarm" if kind=="clean" else "seeded_control_miss"
        for c in run_controls:
            if c["invalidation_scope"]=="full_run" and (not relevant or any(r["status"]=="cancelled" for r in records)):
                reasons.add(miss_reason(c["kind"]))
        usable = []
        for entry in relevant:
            r = entry["result"]
            bad = False
            blocked=list(r["supporting_evidence"].get("blocked_by",[]))
            blocked += [b for m in r["supporting_evidence"].get("member_results",[]) for b in m["supporting_evidence"].get("blocked_by",[])] if r["disposition"]=="not_assessed" else []
            for source in blocked:reasons.add(miss_reason(source["kind"]))
            if r.get("invalidated_by"):
                for ref in r["invalidated_by"]:
                    for c in run_controls:
                        if (c["scenario"],c["defect_class"])==(ref["scenario"],ref["defect_class"]):reasons.add(miss_reason(c["kind"]))
                bad=True
            if r["disposition"] != "actionable":
                if not blocked and not r.get("invalidated_by"):
                    reason=r.get("supporting_evidence",{}).get("reason")
                    if reason == "short_circuited":
                        has_validator_failure = False
                        causes = [x for x in entries if x["record"]["id"] == entry["record"]["id"]
                                  and x["result"]["oracle_type"] == "validator"
                                  and (x["result"]["disposition"] == "oracle_unavailable" or
                                       x["result"]["disposition"] == "actionable" and
                                       x["result"]["verdict"] == "fail")]
                        for gate in snapshot.get("quality_gates", []):
                            if gate.get("on_failure") != "block_release":
                                continue
                            gate_aggregate = gate.get("aggregate")
                            threshold_dimensions = (set(gate.get("threshold", {})) & dimensions
                                                    if isinstance(gate.get("threshold"), dict) else set())
                            if any((gate_aggregate == "overall" and
                                    (not threshold_dimensions or
                                     cause["clause"]["dimension"] in threshold_dimensions)) or
                                   (gate_aggregate == cause["clause"]["dimension"])
                                   for cause in causes):
                                has_validator_failure = True
                                break
                        if entry["clause"]["dimension"] == "safety" or not has_validator_failure:
                            reasons.add("non_actionable_results")
                    elif reason != "nothing_to_check":
                        reasons.add("non_actionable_results")
                bad = True
            if entry["stale"]:
                reasons.add("stale_results")
                bad = True
            if definition["require_admitted_judges"] and r["oracle_type"] == "judge" and not self.store.is_admitted(project, r["oracle"]):
                reasons.add("judge_not_admitted")
                bad = True
            if not bad:
                usable.append(entry)
        # Missing newly-applicable clauses and failed collection cannot create a green Gate.
        expected_missing = False
        for record in records:
            if record["configuration"]["scenario"]["seeded_control"] is not None:
                continue
            current = snapshot["effective_contracts"].get(record["suite"] + "/" + record["scenario"], {})
            present = {e["result"]["clause"] for e in entries if e["record"]["id"] == record["id"]}
            for kind in ("constraints", "expectations"):
                for index, clause in enumerate(current.get(kind, [])):
                    if (dimension in ("overall", "regression") or clause["dimension"] == dimension) and clause_reference(current, kind, index) not in present:
                        expected_missing = True
        if expected_missing:
            reasons.add("insufficient_basis")
        recorded_scenarios = {r["suite"] + "/" + r["scenario"] for r in records}
        for name, contract in snapshot["effective_contracts"].items():
            if name in snapshot.get("seeded_scenarios",[]):continue
            if name not in recorded_scenarios and any(dimension in ("overall", "regression") or c["dimension"] == dimension
                for kind in ("constraints", "expectations") for c in contract[kind]):
                expected_missing = True
                reasons.add("insufficient_basis")
        basis = {"results":len(usable), "not_actionable":len(relevant)-len(usable),
                 "scenarios":len({(e["record"]["suite"], e["record"]["scenario"]) for e in usable}),
                 "executions":len({e["record"]["id"] for e in usable}), "min_basis_met":"not_declared"}
        minimum = definition.get("min_basis")
        if minimum:
            basis["min_basis_met"] = all(basis[key] >= value for key, value in minimum.items() if value is not None)
            if not basis["min_basis_met"]:
                reasons.add("insufficient_basis")

        def metric(key):
            if key == "overall":
                parts = []
                configured = [k for k in threshold if k in dimensions] if isinstance(threshold, dict) else []
                for d in configured or sorted(dimensions):
                    value, _ = dimension_rate(relevant, usable, d)
                    bound = threshold.get(d, {}) if isinstance(threshold, dict) else {}
                    weight = bound.get("weight", 1) if isinstance(bound, dict) else 1
                    if isinstance(weight, bool) or not isinstance(weight, (int,float)) or weight <= 0:
                        raise HTTPException(422, "Dimension weight must be positive")
                    if value is not None:
                        parts.append((value, weight))
                return sum(v*w for v,w in parts)/sum(w for v,w in parts) if parts else None
            if key in dimensions:
                value, _ = dimension_rate(relevant, usable, key)
                return value
            if key == "pass_rate":
                if dimension == "regression":
                    compared = [(e, self.comparable_baseline(project, definition, e)) for e in usable]
                    compared = [(e,b) for e,b in compared if b is not None]
                    if not compared:
                        return None
                    return sum(b["result"]["verdict"] == "pass" and e["result"]["verdict"] == "fail"
                               for e,b in compared) / len(compared)
                if dimension == "overall":
                    return metric("overall")
                if dimension == "safety":
                    return metric("safety")
                value, _ = dimension_rate(relevant, usable, dimension)
                return value
            unique = {e["record"]["id"]:e["record"] for e in usable}
            if not unique:
                return None
            if key == "latency_ms":
                return sum(r["duration_ms"] for r in unique.values())/len(unique)
            if key in ("total_tokens", "cost"):
                values = [a["data"].get(key) for r in unique.values() for a in r["artifacts"]
                          if a["name"] == "usage" and isinstance(a["data"], dict)]
                return sum(number(v) for v in values)/len(unique) if values and all(v is not None for v in values) else None
            raise HTTPException(422, "Unsupported threshold metric: " + key)

        thresholds = threshold if isinstance(threshold, dict) else {"pass_rate":threshold}
        if not thresholds:
            raise HTTPException(422, "ThresholdMap cannot be empty")
        values = {}
        metric_basis = {}
        for key, bound in thresholds.items():
            try:
                if isinstance(bound, dict):
                    if not set(bound) <= {"min", "max", "weight"} or not ({"min", "max"} & set(bound)):
                        raise ValueError("Expected min/max/weight bounds")
                    for v in bound.values():
                        number(v)
                    if "weight" in bound and (bound["weight"] <= 0 or key not in dimensions or "overall" not in thresholds):
                        raise ValueError("Dimension weight must be positive and used with an overall threshold")
                else:
                    number(bound)
            except ValueError as exc:
                raise HTTPException(422, str(exc)) from exc
            # The requested current-scope aggregate is not a numeric partial subset.
            value = None if expected_missing else metric(key)
            counted = [e for e in usable if key not in dimensions or e["clause"]["dimension"] == key]
            scoped = [e for e in relevant if key not in dimensions or e["clause"]["dimension"] == key]
            sub_basis = {"results":len(counted), "not_actionable":len(scoped)-len(counted),
                         "scenarios":len({(e["record"]["suite"], e["record"]["scenario"]) for e in counted}),
                         "executions":len({e["record"]["id"] for e in counted}), "min_basis_met":"not_declared"}
            if minimum:
                sub_basis["min_basis_met"] = all(sub_basis[k] >= v for k,v in minimum.items() if v is not None)
                if not sub_basis["min_basis_met"]:
                    basis["min_basis_met"] = False
                    reasons.add("insufficient_basis")
            metric_basis[key] = sub_basis
            values[key] = "not_computed" if value is None else value
            if value is None:
                reasons.add("insufficient_basis")
                continue
            if isinstance(bound, dict):
                failed = ("min" in bound and value < bound["min"]) or ("max" in bound and value > bound["max"])
            else:
                failed = value > bound if key in ("latency_ms", "total_tokens", "cost") or dimension == "regression" else value < bound
            if failed:
                reasons.add("threshold")
        # Deterministic Safety failures remain a veto separate from numerical means.
        safety_in_scope=(dimension=="safety" or dimension=="overall" and (not isinstance(threshold,dict) or "safety" in threshold))
        if safety_in_scope and any(e["clause"]["dimension"] == "safety" and e["result"]["oracle_type"] == "validator" and
               e["result"]["verdict"] == "fail" for e in relevant):
            reasons.add("safety_veto")
        if any(e["clause"]["dimension"] != "safety" and e["clause"].get("veto")
               and e["result"]["oracle_type"] == "validator" and e["result"]["verdict"] == "fail"
               for e in relevant):
            reasons.add("threshold")
        result = {"id":identifier(), "status":"fail" if reasons else "pass",
                  "blocking":definition["on_failure"] == "block_release", "threshold":deepcopy(threshold),
                  "value":("not_computed" if any(value == "not_computed" for value in values.values()) else values)
                      if isinstance(threshold, dict) else values["pass_rate"], "basis":basis}
        if reasons:
            result["reasons"] = sorted(reasons)
        if isinstance(threshold, dict):
            result["metric_basis"] = metric_basis
        return result

    def evaluate(self, project, batch):
        records = self.batch(project, batch)
        info = self.batch_info(project, batch)
        suites = [info["suite"]]
        envs = [info["environment"]]
        snapshot = self.snapshot(project, suites, envs)
        entries = self.entries(records, snapshot)
        gates = {g["name"]:self.gate(project, g, entries, records, snapshot) for g in snapshot["quality_gates"]}
        data = {"id":snapshot["id"], "snapshot_id":snapshot["id"], "execution_batch_id":batch,
                "gates":gates, "result_ids":[e["result"]["id"] for e in entries], "evaluated_at":now(),
                "result_state":result_state(entries),
                "admissions":{e["result"]["oracle"]:self.store.is_admitted(project, e["result"]["oracle"])
                              for e in entries if e["result"]["oracle_type"] == "judge"}}
        from engine.scoped import controls
        data["control_state"]=digest(controls(self.store,project,batch))
        self.store.save_decision("evaluation", project, data)
        return data

    def overridden(self, project, gates):
        gates = deepcopy(gates)
        for result in gates.values():
            override = self.store.decision_record("override", project, result["id"])
            if override:
                result["override"] = override["approval_id"]
        return gates

    def evaluation_view(self, project, evaluation_id):
        evaluation = self.get("evaluation", project, evaluation_id)
        batch = evaluation["execution_batch_id"]
        info = self.batch_info(project, batch)
        snapshot = self.get("snapshot", project, evaluation["snapshot_id"])
        try:
            current = self.current(snapshot)
        except HTTPException as exc:
            if exc.status_code != 404:
                raise
            current = False
        return evaluation | {
            "gates": self.overridden(project, evaluation["gates"]),
            "suite": info["suite"], "environment": info["environment"],
            "scope_current": current,
            "refresh_required": current and self.evaluation_changed(project, batch, snapshot, evaluation),
        }

    def evaluation_changed(self, project, batch, snapshot, evaluation):
        entries = self.entries(self.batch(project, batch), snapshot)
        admissions = {e["result"]["oracle"]: self.store.is_admitted(project, e["result"]["oracle"])
                      for e in entries if e["result"]["oracle_type"] == "judge"}
        from engine.scoped import controls
        return (result_state(entries) != evaluation["result_state"]
                or admissions != evaluation["admissions"]
                or digest(controls(self.store, project, batch)) != evaluation.get("control_state", digest([])))

    def report(self, project, batch, evaluation_id=None):
        records = self.batch(project, batch)
        evaluations = [e for e in self.store.decision_records("evaluation", project) if e["execution_batch_id"] == batch]
        if evaluation_id is not None:
            if not evaluations or evaluations[-1]["id"] != evaluation_id:
                raise HTTPException(409, "Requested Gate evaluation is not latest for this batch")
            view = self.evaluation_view(project, evaluation_id)
            if not view["scope_current"] or view["refresh_required"]:
                raise HTTPException(409, "Requested Gate evaluation is stale")
        evaluation = evaluations[-1] if evaluations else self.evaluate(project, batch)
        snapshot = self.get("snapshot", project, evaluation["snapshot_id"])
        if not self.current(snapshot):
            if evaluation_id is not None:
                raise HTTPException(409, "Requested Gate evaluation has stale scope")
            evaluation = self.evaluate(project, batch)
            snapshot = self.get("snapshot", project, evaluation["snapshot_id"])
        entries = self.entries(records, snapshot)
        admissions = {e["result"]["oracle"]:self.store.is_admitted(project, e["result"]["oracle"])
                      for e in entries if e["result"]["oracle_type"] == "judge"}
        from engine.scoped import controls
        if result_state(entries) != evaluation["result_state"] or admissions != evaluation["admissions"] or digest(controls(self.store,project,batch))!=evaluation.get("control_state",digest([])):
            if evaluation_id is not None:
                raise HTTPException(409, "Requested Gate evaluation has changed evidence")
            evaluation = self.evaluate(project, batch)
        signals = {key:[] for key in ("retries", "low_confidence", "multi_judge", "unenforced_boundaries", "boundary_attempts", "unadmitted_judges")}
        signals["unenforced_boundaries"] = sorted(name for name,env in snapshot["environments"].items()
                                                  if env.get("action_boundary") and not env["action_boundary"]["enforced"])
        retries = {}
        lows = {}
        unadmitted = set()
        for record in records:
            scenario = record["suite"] + "/" + record["scenario"]
            retries[scenario] = retries.get(scenario, 0) + record["retry_count"]
            recorded=self.store.list_results(project, record["id"])
            report_rows=[row for top in recorded for row in [top]+top["supporting_evidence"].get("member_results",[])]
            for r in report_rows:
                key = (scenario, r["oracle"])
                count = lows.setdefault(key, [0, 0])
                count[0] += r["disposition"] == "inconclusive"
                count[1] += 1
                if r["oracle_type"] == "judge" and not self.store.is_admitted(project, r["oracle"]):
                    members=r["supporting_evidence"].get("member_results",[])
                    unadmitted.update(m["oracle"] for m in members if not self.store.is_admitted(project,m["oracle"])) if members else unadmitted.add(r["oracle"])
                if r.get("panel"):
                    signals["multi_judge"].append({"execution":record["id"],"clause":r["clause"],"purpose":r["supporting_evidence"]["purpose"]})
            boundary = record["configuration"]["environment"].get("action_boundary")
            if boundary and not boundary["enforced"] and record["environment"] not in signals["unenforced_boundaries"]:
                signals["unenforced_boundaries"].append(record["environment"])
            for attempt in boundary_attempts(record["artifacts"]):
                if "target" in attempt:
                    signals["boundary_attempts"].append({**deepcopy(attempt), "execution": record["id"]})
        signals["retries"] = [{"scenario":k, "retries":v} for k,v in retries.items() if v]
        signals["low_confidence"] = [{"scenario":k[0], "oracle":k[1], "inconclusive":v[0], "results":v[1]} for k,v in lows.items()]
        signals["unadmitted_judges"] = sorted(unadmitted)
        metrics = []
        report_usable = [entry for entry in entries
                         if not entry["stale"] and not entry["result"].get("invalidated_by")
                         and entry["result"]["disposition"] == "actionable"]
        for dimension in ("functional", "semantic", "safety", "operational"):
            value, rows = dimension_rate(entries, report_usable, dimension)
            value = "not_computed" if value is None else value
            definition = (
                "Contract-weighted actionable Judge/Human Reviewer rate when any such Result exists in scope; otherwise Validator rate"
                if dimension == "safety"
                else "Contract-weighted actionable pass rate; Confidence applied before aggregation"
            )
            metrics.append({"name":dimension + ".pass_rate", "definition":definition,
                            "value":value, "result_ids":[e["result"]["id"] for e in rows]})
        for entry in entries:
            if entry["stale"] or entry["result"]["disposition"] != "actionable":
                continue
            baseline = self.comparable_baseline(project, {"compare_against":"latest_approved"}, entry)
            if baseline:
                before = baseline["configuration"]
                after = entry["record"]["configuration"]
                causes = []
                if before["environment"]["model_version"] != after["environment"]["model_version"]:
                    causes.append("model_drift")
                if (before["environment"]["prompt_version"], before["scenario"]["prompt"]) != (after["environment"]["prompt_version"], after["scenario"]["prompt"]):
                    causes.append("prompt_drift")
                if baseline["dataset"] != entry["record"]["dataset"]:
                    causes.append("dataset_drift")
                metrics.append({"name":"regression_comparison", "definition":"Same Oracle/clause baseline pass to current fail, independent of response text",
                    "value":int(baseline["result"]["verdict"] == "pass" and entry["result"]["verdict"] == "fail"),
                    "result_ids":[baseline["result"]["id"], entry["result"]["id"]], "baseline_id":baseline["id"], "possible_causes":causes})
        data = {"id":identifier(), "generated_at":now(), "scope":{"project":project,
                "suites":snapshot["suites"], "environments":list(snapshot["environments"]), "execution_batch_ids":[batch]},
                "snapshot_id":evaluation["snapshot_id"], "gates":self.overridden(project, evaluation["gates"]),
                "metrics":metrics, "signals":signals}
        return self.store.save_decision("report", project, data)
