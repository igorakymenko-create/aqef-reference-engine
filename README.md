# AQEF Reference Engine

A minimal engine that implements the
**[AI Quality Engineering Framework (AQEF)](https://github.com/igorakymenko-create/AQEF)**,
Candidate Recommendation [1.0-CR2](https://github.com/igorakymenko-create/AQEF/tree/v1.0-CR2): an open
specification for testing AI systems, with Quality Contracts, independent Judges,
Confidence, Seeded Controls, Quality Gates, and governed Release Decisions.

**Why it exists.** It shows that the specification can be implemented as written. It is
a feasibility proof, not a product: one process, SQLite, and a plain HTTP interface for
the system under test and its Judges ([docs/PROVIDERS.md](docs/PROVIDERS.md)).

**How it was built.** Two AI coding agents wrote it from the specification text alone,
across slices tagged `slice-1` through `slice-18.8` (including point slices): Google
Gemini wrote the first part, in October 2026, and the documentation slices 18.6 to 18.8;
OpenAI Codex wrote the rest. Neither agent saw the AQEF
Conformance Test Specification. Every unclear point in the text was recorded in
[docs/AMBIGUITIES.md](docs/AMBIGUITIES.md), not decided silently. After each slice, the
project owner ran the Conformance Tests against it. Engine defects came back here; a
point the specification left unclear went back to the specification, as a new release.

**Conformance.** The engine claims AQEF Conformance at 1.0-CR2 (published 2026-12-22,
tag `v1.0-CR2`) for the core and for `human_review`, `multi_judge`, `seeded_controls`,
`cli`, `sdk:python`, `dataset:generated`, `dataset:production_replay`, `action_boundary`,
`ci_cd:github_actions`, `plugins:validator`, `plugins:judge`, `plugins:dataset`, and
`plugins:report`. See:
- the [Conformance Statement](docs/CONFORMANCE-STATEMENT.md): its scope, its
  implementation choices, and the SHOULDs it does not follow;
- the [normative review](docs/CONFORMANCE-REVIEW.md): rule by rule, where each MUST is
  met, and the verification work that remains.

The project owner reports that the external run of Conformance Tests 1.0-CR2 against
`slice-18.7`, run `r261222101829`, found no failure: 234 passed, 0 failed, 0 were not
run, and 9 were not applicable (unclaimed capabilities, Team binding, KPIs, and features
the engine does not offer). It includes the GitHub Actions tests from GitHub Actions
run `51130652098`. `slice-18.8` differs from `slice-18.7` in documents only. Tests that
needed a reviewer were decided by two AI reviewers, OpenAI GPT-6 and Google Gemini; some
failed at first on documentation at `slice-18.5` and `slice-18.6` and passed after slices
18.6 and 18.7. Records and attestation:
[`reviews/ATTESTATION-CR2.md`](https://github.com/igorakymenko-create/aqef-cts-harness/blob/main/reviews/ATTESTATION-CR2.md).
The owner ran the tests; this is not a third-party certification.

Earlier owner-reported runs covered WD8, WD9, 1.0-CR1 (`r261024202325` against
`slice-11`), and the 1.0-CR1.2 capability runs for slices 13 to 17. The tests are
published with the specification, in its `conformance-tests/` folder and as a PDF on
each release. The harness, run evidence, and review records are in
[aqef-cts-harness](https://github.com/igorakymenko-create/aqef-cts-harness).

OpenAPI ([docs/OPENAPI.json](docs/OPENAPI.json)) is published as API documentation,
not as an AQEF JSON Schema artifact.

**License.** Apache 2.0 ([LICENSE](LICENSE)). The AQEF specification itself is CC BY
4.0, in its own repository.

## Completed Slices

- [x] **Slice 1: Foundation and Definition**
  - Principals, Teams, Roles, Permissions, authentication, audit log
  - Projects, Environments, Suites, Scenarios
  - Static Datasets with versioning and immutability
  - Quality Contracts with additive composition and conflict detection
  - Quality Gates with basis requirements and name uniqueness
  - Approval Workflow governing contract and quality gate changes
- [x] **Slice 2: Execution and Evidence**
  - Suite × Environment batches, static row expansion, isolated sequential/parallel runs
  - Deterministic Variables/Context, multi-turn Conversations, captured Artifacts
  - Infrastructure retries, subject collection timeouts, durable frozen Evidence
  - HTTP subject provider; startup mapping and wire contract in [docs/PROVIDERS.md](docs/PROVIDERS.md)
- [x] **Slice 3: Assessment**
  - Deterministic built-in and registered Custom Validators with composition/veto
  - HTTP Single Judge, Confidence, immutable Results and Admission records
- [x] **Slice 4: Decision and Release**
  - Result resolution, weighted aggregation/Basis, Gates and exact-result overrides
  - Frozen Snapshots/Reports/Baselines, staleness and regression comparisons
  - Governed Release Decisions and standing Service Account Release Policies
- [x] **Slice 5: Scoped Capabilities**
  - Human Review routing/completion, Multi Judge consensus and quorum
  - Confirmed Seeded Controls, invalidation, halt_run and fresh-control Requalification
- [x] **Slice 6: Conformance Statement**
  - Specification rule ledger with implementation/test references and explicit findings
  - Scope, implementation choices, deliberate SHOULD deviations and known gaps
- [x] **Slice 7: Working Draft 0.41.3**
  - Dimension Gate coverage at load/change and uncomputable aggregate reasons
  - Schema/Custom Validator clarifications confirmed; pre-run SHOULD deviations documented
- [x] **Slice 8: Audit and scope corrections**
  - Mutation-only audit history and versioned base Dataset resolution
  - Nonblocking pre-run Suite/Gate warnings; identity and timeout findings clarified

- [x] **Slice 9: Working Draft 0.41.4**
  - Explicit atomic administrative Permissions; no Project/Suite Team bindings
  - Strict policy composition, source clause weights and rejection of unoffered mechanisms
  - Synchronous triggering and audit clarified; primitive schemas tightened

- [x] **Slice 10: Input schemas and final claim review**
  - Reject typed optional nulls and unknown governance keys; migrate live definitions
  - Preserve free JSON/frozen history; document full PUT omission form
  - Separate implementation gaps from verification and cite owner-reported external evidence

- [x] **Slice 11: Working Draft 0.41.5 and Conformance claim**
  - Validate the complete resulting Project on every configuration route and startup
  - Confirm approved Contract changes; close artifact/rationale findings under 0.41.5
  - Claim scoped Conformance with external evidence, verification work and skipped SHOULDs

- [x] **Slice 12: Candidate Recommendation 1.0-CR1**
  - Confirm reserved Dataset source/mechanism rejection; no engine change
  - Refresh Conformance scope, Test Types terminology and external evidence

- [x] **Slice 13: CLI and Python SDK**
  - Thin REST clients covering all published engine operations
  - Shell exit codes, raw response output and governed-header forwarding

- [x] **Slice 14: Generated and Production Replay Datasets**
  - Immutable materialized versions with provenance and pinned Scenario replay
  - Capture policy and access controls for replay data and derived history
- [x] **Slice 14.1:** Materialize inline generated and production replay Dataset declarations atomically
- [x] **Slice 15:** Enforce Action Boundaries for tool-capable subjects
- [x] **Slice 16 (and 16.1):** Integrate AQEF Gates with GitHub Actions
- [x] **Slice 17 (and 17.1):** Add versioned plugin registry and external plugin integrations
- [x] **Slice 18 (to 18.5):** Implement AQEF 1.0-CR2 updates and unify Safety aggregate rates
- [x] **Slice 18.6:** Define `pass_rate`, KPI and model-check rules, align `safety.pass_rate` definition, and refresh status
- [x] **Slice 18.7:** Clarify resource metric formulas and Validator Plugin checks and limits
- [x] **Slice 18.8:** Update documents and Conformance Statement after the published 1.0-CR2 run

See [Dataset sources](docs/DATASETS.md) for provider, capture and privacy setup.

## CLI and Python SDK

Install with `python -m pip install ./client`. Set `AQEF_URL` and `AQEF_TOKEN`,
then try `aqef project list --json`. Python callers can use
`from aqef_client import Client`. See the [CLI operation table](docs/CLI.md)
and the [Python SDK guide](docs/SDK.md) for the load, run, Results and Gates workflow.

## Installation and Usage

The engine is built on Python 3.12, FastAPI, SQLite, and pytest.

For installation, bootstrapping, running the API server, authentication details, and HTTP status codes, see **[docs/API.md](docs/API.md)**.

### Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run test suite
pytest

# Start the REST API server
uvicorn engine.main:app --host 127.0.0.1 --port 8000
```
