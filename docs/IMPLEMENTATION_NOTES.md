# Implementation Notes

## Slice 17 — Plugin Architecture

Volume XVI and Appendix C §C.3 add an immutable external plugin registry and
atomic registration and retirement permissions. Validator and Judge bindings
reuse the assessment pipeline and §C.7 Result storage. Dataset outputs go through
versioned materialization, and Report Metrics store the IDs of their input Results.
See ambiguities 46–47 for bindings, probe, isolation and retirement decisions.
The live example services passed 15 plugin tests. The whole suite passed 975 tests
with one Starlette deprecation warning.

## Slice 16 — GitHub Actions

The composite Action uses the Python SDK to trigger an Execution and check
Gates. Polling reads the pipeline's exact evaluation with overrides and
requests an engine refresh only after evidence changes. The engine's
release endpoint checks the standing policy and pinned Report. The
adapter exposes native step status, batch and outcome outputs, and a Gate
summary. See ambiguity 45 for the evaluation read and waiting decisions.
Pending and unchanged Gate checks do not append audit entries. The example
workflow's engine, providers, project load and Action entry point passed a
local smoke run. The whole suite passed 952 tests with one deprecation warning.
Both YAML files parsed in the suite. `actionlint` was unavailable.


## Slice 15 — Action Boundary

Reviewed 1.0-CR1.2 Volume III, V, VIII, IX, I Chapter 7, X, XI and Appendices
A, B, C and H. Acting subjects now use deterministic boundary checks and a
bounded tool protocol with live Evidence. Only permitted sandbox and real
calls reach configured executors. Local stubs and refusals produce tool
observations. The existing frozen Report and verdict-based Baseline paths
consume the new Evidence. See ambiguities 42–44.

The full suite passed all 939 tests, including 35 new cases, with the
existing Starlette/httpx deprecation warning. The compatibility check for
unenforced provider observations prompted an additive telemetry path.


## Slice 14.1 — inline Dataset declarations and generator warnings

Project POST and PUT accept Generated and Production Replay declarations.
The shared source path prepares new versions in memory. After provider calls,
the Project write rechecks version identity, Permissions and the full
configuration. SQLite commits the Project, its Dataset versions and its
Replay privacy marker together. Unchanged declarations reuse stored versions.
Generator identifier matches are accepted and recorded with a creation warning.
See ambiguities 40 and 41.
The full suite passed all 904 tests, including 17 new cases. The concurrent
registration checks cover both reuse and immutable-version conflicts.


## Slice 14 — Generated and Production Replay Datasets

- Read the 1.0-CR1.1 and 1.0-CR1.2 revision rows and the cited Volume IV, I,
  XII and Appendix A/C sections. Both revision rows leave implementation
  requirements unchanged. Only normative sources were retrieved.
- Both Dataset write routes materialize full versions. Generated Rows are
  validated as a set before writing, with generator config and UTC provenance.
  Replay uses the configured adapter and rejects inadequate or unverifiable
  capture. The existing storage immutability and audit machinery applies to
  both routes.
- Replay sends captured user prompts in order with fresh subject context.
  The Dataset version stays pinned across retries, reruns and restarts.
  The atomic replay Permission also covers derived and retained history.
- The generator independence SHOULD is enforced for equal identifiers.
  Family independence requires operator judgment because the engine has no
  weights or model-family registry. Capture-side anonymization is a deployment
  trust boundary. See ambiguities 39–41 and the Dataset provider documentation.
- All 887 local tests passed, including 17 Dataset cases. The published OpenAPI
  describes the separate registration input and materialized output. The CLI
  and SDK operation inventory stays at 71 routes.


## Slice 13 — CLI and Python SDK (1.0-CR1)

- Reviewed Volume XIV, Appendix C and §10 at 1.0-CR1. The 1.0-CR1.1
  revision-history entry confirms no implementation requirement changed.
- Added the installable `aqef-client` distribution, `aqef_client.Client` and
  the `aqef` console script. The generated SDK surface and CLI table cover
  the 71 OpenAPI operations, including seven already-offered extensions.
- The CLI sends parsed YAML/JSON without AQEF validation or normalization.
  It displays the API's own response and derives its blocking exit code from
  the recorded GateResult status, blocking and override fields. The engine
  trigger is synchronous, so bounded waiting consists of the initial POST.
- SDK errors retain the HTTP status and response bytes. The CLI sends errors
  to stderr and gives authentication-token suppression priority over verbatim
  output if the server echoes the credential. See ambiguity 38.
- Live Uvicorn checks compare each SDK operation with raw HTTP on separately
  seeded databases. CLI subprocess checks cover the loop, error forwarding,
  overrides, exit codes and byte-for-byte JSON output. The source boundary
  check keeps engine imports outside the client package.
- The full suite passed with the installed `aqef` entry point. All 870 tests
  passed, including 101 client checks, with the existing Starlette/httpx
  deprecation warning. The fixture restores the process environment as soon
  as the live engines are initialized.


## Slice 12 — Candidate Recommendation 1.0-CR1

- Read the 1.0-CR1 revision row and full §0 Document Status, §10, Volume IV,
  Volume IX and Appendix A §A.8 at the release tag. Only normative paths were
  fetched; no external test material was accessed. Source blob IDs are recorded.
- A.8/IV/§0: reserved synthetic source already rejected by Dataset.validate_dataset
  (all non-static sources rejected); every nonempty mechanisms list also rejected.
  Unknown mechanism types fail enum validation. The common resulting-configuration
  guard reparses these models before every write and on startup. No code fix needed.
- §10/IX: Test Types are Suite-purpose taxonomy, not capability identifiers. Removed
  the obsolete identifier wording. Marked synthetic and all four mechanisms reserved
  in not_offered, separately from optional capabilities the engine does not implement.
- Other normative changes concern unclaimed Action Boundary, generation, Plugins or
  CI/CD. Scoped core/human_review/multi_judge/seeded_controls Conformance carries over
  to 1.0-CR1 with no new (a) findings, ambiguity entries or SHOULD deviations.
- Owner-reported CTS 1.0-CR1 r261024202325 against slice-11: PASS 189, FAIL 0,
  NOT_RUN 0, NOT_APPLICABLE 36. Only aggregate evidence supplied by the owner was used.
- Updated README, statement/review and source provenance. Historical slice versions
  remain historical. Runtime package/API metadata and generated OpenAPI remain 0.41.5
  because the engine code is unchanged, as requested; the statement targets 1.0-CR1.
- Full local suite: **769 passed**, one existing Starlette/httpx deprecation warning.
  Dedicated local synthetic route-matrix
  coverage remains verification work (b); code inspection and the supplied external
  result support the mandatory rejection. No claim of exhaustive local coverage.


## Slice 11 — completed work (WD 0.41.5)

- Read 0.41.5's revision row, B introduction/B.2/B.3, VIII Test Maintainability and
  §10. Refreshed ten exact normative source paths at tag 0.41.5 and recorded blob IDs.
  No upstream directory enumeration or external test material was used.
- D-9: replaced the partial staged checks with the full resulting Project validation.
  The existing configuration lock covers staging through SQL writes; B.2 property
  validators re-run on the complete tree, followed by the same B.3 function as a full
  load. Proposed Contract/Dataset registries participate before persistence. Unused
  reusable extends and registered Dataset base references are checked as well.
- Covers every offered Project/Suite/Scenario/Environment/Contract/Gate/Dataset write,
  including version registration and Custom Validator registration. Startup validates
  all persisted live Projects through the same guard. Whole Project deletion leaves
  no live Project and retains the existing C.8 deletion/retention checks. No history
  rewritten. Deletes cannot remove the last Environment/Scenario or Gate dimension.
- Proposed Dataset registration can repair a missing Scenario reference; proposed
  inline named Contracts resolve within the same document before they are registered.
  B.3 fixed Variables completeness now rejects missing placeholders at load/change,
  alongside the existing Dataset-row completeness check, rather than only preflight.
  Rejected changes leave definition, registry, Approval/audit and frozen-history tables
  byte-for-byte unchanged. contract_define Approvals now defer persistence until the
  successful response, like their audit entries; failed changes leave no success record.
- Deleting a Scenario with its own Contract binding now goes through contract_define
  as well as scenario_delete: it removes the same configuration value that a full
  Project PUT would remove (B.3/C.5, through whatever operation). Service DELETE accepts
  the Person/review headers; a Scenario without its own binding keeps ordinary deletion.
- New tests/test_slice_11.py: **112 cases**, covering 16 mutation routes against a
  complete invalid resulting Project, both D-9 cases through containing operations,
  Dataset repair, startup loading, parent cardinality/coverage, Project deletion,
  proposed Contract overlays and ten Contract-carrying routes. Governance tests
  cover missing fixed Variables on all containing routes, Person/Service success,
  denied contract_define, missing review/approver,
  non-Person/unknown approver, and named Approval/audit links. Earlier C.8/cardinality
  tests now isolate the intended invariant rather than relying on error priority.
- Whole suite: **769 passed**, one existing Starlette/httpx deprecation warning.
  Earlier slices included. API/PROVIDERS JSON examples and generated OpenAPI checked.
- G10-LOAD closes by implementation. G3-FORMAL closes by B's artifact clarification:
  OpenAPI is API documentation, not an AQEF JSON Schema artifact, and no such artifact
  is published or claimed. G10-RATIONALE and ambiguity 37 close by VIII: Project owners
  justify their motive; the engine enforces Person-approved, recorded contract_define
  with Person/review references for Service changes. No new justification mechanism.
- Reclassification leaves **no (a)** findings. The engine now claims AQEF Conformance
  at **0.41.5** for human_review, multi_judge and seeded_controls, core implicit. The
  228 verification-only ledger units remain known verification work; SHOULD deviations
  (including Judge reachability and JSON Schema artifact generation) remain explicit.
  These are not blanket qualifications or claims of exhaustive test coverage.
- Added owner-reported CTS WD9 r261024112524 against slice 10 at 0.41.4: PASS 171,
  FAIL 0, NOT_RUN 9, NOT_APPLICABLE 32. Retained WD8 evidence with its original counts.
  No external run against slice 11/0.41.5 is invented. README Completed Slices,
  statement/review, current version metadata, API/PROVIDERS and provenance updated.

## Slice 11 — plan (WD 0.41.5)

- Read tag 0.41.5's revision row, Appendix B introduction/B.2/B.3, VIII Test
  Maintainability and §10 using exact normative paths only. No external test material.
- D-9 / B introduction: stage the complete resulting Project for every configuration
  write under the existing lock, revalidate its B.2 model tree and run the same full
  B.3 validator used by Project load. Overlay proposed Contract/Dataset registries,
  validate unused reusable extends and registered Dataset base references too.
  Removing the last Environment/Scenario or last Gate dimension must be rejected.
  Whole-Project deletion has no resulting live Project; C.8 retention still applies.
- Include Custom Validator registration in the configuration guard. Defer successful
  contract_define Approvals like their audit entries until a successful response,
  so rejected changes persist neither definitions nor success/approval records.
- Add a route-specific regression for every offered mutation endpoint, both D-9
  counterexamples, registry repair/forward resolution, resulting-state cardinality
  and byte-preservation on rejection. Confirm every Contract-carrying route requires
  contract_define, a Person approval, and for Service Accounts a Person/review reference.
- G3-FORMAL closes by the 0.41.5 artifact clarification: OpenAPI is documentation,
  not a published AQEF JSON Schema artifact. G10-RATIONALE/ambiguity 37 closes: the
  engine's obligation is the existing Approval Workflow, not an intent/rationale detector.
- Reclassify all (a) rows against the new text and implemented guard; retain (b)
  verification work and deliberate SHOULD deviations. If none remain, claim Conformance
  at 0.41.5 for the unchanged human_review/multi_judge/seeded_controls scope.
- Add only the owner's supplied CTS WD9 r261024112524 summary: 171 PASS, 0 FAIL,
  9 NOT_RUN, 32 NOT_APPLICABLE, alongside earlier owner-reported evidence. Update current
  version metadata/docs, run the whole suite, commit and push main and slice-11.

## Slice 10 — completed work (WD 0.41.4)

- B.1/B.2 and A MAY: all typed configuration models reject explicit null at input
  unless expressly nullable. Constraint.expected and Environment.tool_configuration
  retain their null forms, as does null data inside free JSON. HTTP 422 names the
  offending field. A shared serializer omits absent optionals from configuration
  GET/live persistence, so clients can send the GET form on full PUT, removing a key
  to remove a value. Internal frozen/provider dumps explicitly retain the old shape.
  OpenAPI optional fields no longer advertise null/default:null as valid input.
- Principal, Team and Role requests now reject unknown keys; their typed optional
  request fields reject null. Existing stored profiles/actor rules remain unchanged.
- One-time transactional migration covers all seven live definition tables. It removes
  old implicit-null placeholders by model type, preserving free JSON and allowed null.
  Histories are not rewritten; stored-byte comparisons and Snapshot currency were
  checked. Known-explicit legacy ExecutionConfig nulls are rejected with rollback,
  because that model already retained only supplied fields before this slice.
- New tests/test_slice_10.py adds 116 specification-derived cases: 96 Project load/
  replacement null cases, subresource changes, FixedEvidence, allowed/free nulls,
  GET/full-PUT round trips, unknown governance keys, schema input types and migration
  preservation/idempotence/rollback. Earlier tests remove values by omission and
  distinguish definition output from the unchanged frozen runtime representation.
- Final whole suite: **657 passed**, one existing Starlette/httpx warning, all earlier
  slices included. JSON examples, generated OpenAPI and review accounting checked.
- Re-examined 241 former PARTIAL/UNTESTED ledger units individually: 18 classification
  (a) source units identify concrete/formal or possibly unmet obligations; 221 are
  implementation-backed verification items (b); one old CLI item is unoffered and one
  defect-class item is SHOULD-only. These counts are not a Conformance score.
  U1 is verification, not blanket non-conformance. Generic semantic-authoring and
  missing test matrices are no longer treated as demonstrated engine violations.
- Qualification remains solely for G3-FORMAL (six required runtime schema types),
  G10-RATIONALE (possible VIII justification obligation, ambiguity 37), and G10-LOAD
  (Scenario Dataset and reference-Oracle semantic checks on subresource writes).
  The latter two route cases were checked by our own small prose-derived requests,
  each returning 201 while full-Project validation contains the required rejection.
  They are reported rather than silently assigned (b); fixing them is not part of
  the requested null correction, and the claim task permits remaining (a) findings.
- The engine does not yet claim AQEF Conformance for its offered human_review,
  multi_judge and seeded_controls scope at 0.41.4. Missing unit coverage alone does
  not withhold the claim; the listed implementation mismatches do. No new capability.
- Recorded only the owner's CTS WD8 run r261024104303 summary against slice 9:
  PASS 162, FAIL 2 (owner identifies test-text findings, not engine defects), NOT_RUN
  11, NOT_APPLICABLE 30. No CTS/test material accessed, no independent new run claimed.
  README Completed Slices, API/PROVIDERS, statement/review and OpenAPI are updated.

## Slice 10 — plan (WD 0.41.4)

- B.1/B.2 and A Required/MAY: reject explicit null for non-nullable configuration
  fields, recursively through typed models, on load/change. Retain tool_configuration
  null and Constraint.expected null (A.5 Any and the documented Custom form). Preserve
  null inside free JSON Variables, schemas, Artifacts and declarative rule payloads.
- Separate input omission from internal defaults: configuration GET responses and
  persisted live definitions omit absent fields; frozen runtime/provider dictionaries
  retain their existing complete shape. Full PUT uses the GET form with omissions.
  A one-time transactional migration normalizes legacy live rows only; no frozen
  Execution/Result/Snapshot/Report/approval/audit history is rewritten.
- Principal/Team/Role creation rejects unknown keys; typed optional request fields
  reject explicit null too. Keep stored Principal profiles and actor behavior intact.
- Re-read §10 and each remaining PARTIAL/UNTESTED unit against its actual source and
  module. Classify each as (a) an unmet/possibly unmet implementation obligation or
  (b) implementation evidence with missing independent regression coverage; distinguish
  conditional/unoffered/SHOULD-only obligations. Do not infer failure from test absence.
- Cite only the owner's aggregate external evidence: CTS WD8 / AQEF 0.41.4,
  r261024104303: PASS 162, FAIL 2 (test-text findings per owner), NOT_RUN 11,
  NOT_APPLICABLE 30. Neither fetch nor inspect any CTS material.
- Add null/omission/allowed-null/free-JSON/governance/migration regressions; run all
  earlier tests, update API/provider/README/statement/review, then commit and push
  main and slice-10. Claim Conformance only if no concrete (a) remains after review.

## Slice 9 — completed work (WD 0.41.4)

- Added the missing Slice 8 Completed Slices entry, in the README's existing form.
  Read tag 0.41.4's revision row and exact normative files: §10, XII Teams/Audit,
  VII Contract Composition, IV introduction, A.5/A.8, B.3 and C.3/C.4. Source paths
  and blob IDs are in SPECIFICATION-SOURCES.json; only named normative files were
  retrieved, never an upstream test directory or test material.
- C.3 now permits this engine's synchronous response. Section-named regression
  confirms the identifier and already completed Executions; G7 and entry 31 close.
  XII mutation-only audit already matches the new MUST, confirmed with actor/kind,
  time/target and no read mutation; the full D-8 workflow remains in the whole suite.
- XII/§10: explicitly bind no Projects/Suites to Teams, every Principal scope every
  Project, still subject to Permissions and actor rules. Removed admin Role-name and
  admin Permission wildcard checks, including governed approval Role selection.
  Fresh bootstrap Role enumerates all supported atomic Permissions. Existing Roles
  are not silently expanded; API upgrade notes describe explicit-grant provisioning.
  G1 closes; Person-only, designated Human Role and Service policy rules remain.
- VII/A.5/B.3: compose strictest mode, reject lower weakening at load and every
  staged write; check unattached reusable extends fragments and ancestor edits too.
  Source clause weights are aligned runtime clause_weights arrays, retained through
  Execution/Snapshot and read by Gate/Report aggregation. Shared IDs with different
  effective weights conflict; anonymous clauses retain distinct weights. Source
  weight edits stale the affected named clause. Legacy uniform frozen Contracts
  retain their recorded weight/currency; no historical record is rewritten.
  G5 and entry 32 close; entry 36 records peer/default/repeated-weight readings.
- IV/A.8/§10: no mechanism capability offered; reject all four nonempty mechanism
  types at every loader, with mechanisms named. Empty list means no mechanism.
  The remaining half of G6 closes, not by implementing an unclaimed capability.
- Re-examined G3: finite strict JSONNumber fields reject strings/booleans, including
  nested Gate threshold leaves, Policies weights, confidence/consensus and difficulty
  priors; counts reject string/Boolean coercion. Configuration Boolean flags are
  strict too. Older tests expecting inert mechanisms or delayed schema rejection
  were updated to the new load-time requirements, preserving their error assertions.
- New tests/test_slice_9.py adds 115 section-named cases; final whole suite:
  **541 passed**, one existing Starlette/httpx deprecation warning, all earlier slices
  included. API/PROVIDERS JSON examples and generated OpenAPI were checked as well.
- Remaining gaps are precisely G3/U1: incomplete formal runtime response schemas,
  optional explicit-null/omission compatibility and full mandatory-property/negative
  coverage (with the individual ledger findings). Boolean/numeric coercion is no
  longer a declared remaining defect. This engine still does not claim Conformance;
  the offered capability set is unchanged. Judge reachability remains the documented
  skipped SHOULD; no additional capabilities or provider wire fields were introduced.

## Slice 9 — plan (WD 0.41.4)

- Read published 0.41.4 revision row, C.3/C.4, XII Teams/Audit, VII Composition,
  A.5/A.8, B.3 and §10. G7 closes: retain documented synchronous completion response.
  Confirm XII mutation-only audit with section-named regressions (slice 8 behavior).
- XII/§10 Team binding: bind no Projects or Suites to Teams; every Principal's
  resource scope is every Project, subject to atomic Permissions and actor rules.
  C.4: remove all admin Role-name and wildcard Permission shortcuts, bootstrap a
  Role with explicitly enumerated engine Permissions, keep Person-only constraints.
- VII/A.5/B.3: strictest contributed validator_composition wins within a level;
  a looser lower contribution conflicts, including extends ancestors. Preserve each
  source Contract's clause weights through composition, frozen Evidence, Snapshots
  and aggregation; repeating a shared ID with a different effective weight conflicts.
  Apply staged validation to reusable fragments even before they are attached.
- IV/A.8/§10: no Dataset mechanism capability claimed; reject nonempty mechanisms
  at every load/change naming the field. Empty mechanisms is accepted, no mechanism.
- Re-examine G3: strict numeric number fields reject strings/booleans and nonfinite
  values; retain JSON integer numbers where a number is allowed. Document remaining
  formal runtime schema/coverage/null gaps precisely; do not claim proven Conformance.
- Add tests naming each section; whole suite after each item. Update version metadata,
  source provenance, API/provider/statement/review and close entries 31/32. Any new
  implementation reading goes in AMBIGUITIES before implementation. Commit/push main
  and tag slice-9 only after the whole suite and documentation checks pass.

## Slice 8 — completed work

- D-8 (XII/C.6): successful mutations retain actor/kind, target and deletion intent;
  reads no longer append audit entries. Historical entries are preserved. Regression
  pagination terminates at limit=1, and the mutation workflow covers Execution,
  Human Review, confirmation/invalidation, Requalification, Admission, policies,
  governed decisions, configuration changes and deletion. Whole suite: 388 passed.
- B.3: base_dataset syntax and same-Project resolution are checked before configuration
  persistence, including full replacement, Dataset registration and new versions.
  Forward declarations and immutable API registry versions resolve. Invalid requests
  name base_dataset without provider calls or partial writes. Whole suite: 410 passed.
- III SHOULD: trigger warnings are computed/stored before subject invocation from
  composed non-control clauses and applicable blocking dimension Gates, then returned
  without blocking the run. Default/inherited/reusable dimensions and zero-row Datasets
  are covered; optional Gate requests do not filter warnings. Whole suite: 415 passed.
- G4: B.3's enforceable model-identifier check is met, not a promise to attest hidden
  weights. Extended the existing identity validation to staged Environment, Scenario,
  Suite and reusable Contract changes; otherwise those routes could bypass the full
  Project check. Single/panel and mutation regressions pass. Whole suite: 424 passed.
- G8: III explicitly ends Execution before V/VI assessment. No timeout code changed.
  Tests prove completed Evidence survives a separate Judge timeout and a Judge verdict
  after the collection deadline. Fresh per-Judge execution.timeout (default 30s) is
  declared as an implementation choice. Final whole suite: 426 passed, one existing
  Starlette/httpx deprecation warning; all earlier slices included.
- Entry 34 replaces the earlier D-6 interpretation with the owner's D-8 correction;
  entry 33/G8 is closed. No new unresolved ambiguity. G4 is restated as met; G6's
  reference half is closed. Remaining gaps: G1, G3/U1, G5, G6 mechanisms, G7.
  Judge reachability alone remains a skipped SHOULD. No new capability claim or
  mechanisms implementation; no external/conformance test material accessed.
- API/PROVIDERS/README, statement/review and generated OpenAPI describe these changes.

## Slice 8 — plan (WD 0.41.3)

- D-8, XII Audit/Principals and C.6: audit successful state-changing requests, including
  all existing governed/scoped/configuration actions, not GET/HEAD/OPTIONS. Preserve
  historical entries and mutation provenance; page reads must terminate without writes.
  Replace entry 34's earlier broad D-6 reading with the owner's explicit correction.
- B.3 Dataset reference: base_dataset requires name@version syntax and resolution in
  the proposed Project datasets or that Project's API registry. Check standalone Dataset
  creation/version registration and staged configuration writes before persistence;
  support forward declarations in one Project document. No mechanisms implementation.
- III Execution Pipeline SHOULD: compute every applicable blocking dimension Gate
  unfilled by this Suite's non-control composed clauses before provider calls; return
  an always-present warnings list on trigger without blocking or filtering by requested
  gates. Include inherited/default dimensions; do not treat empty datasets as absent
  clause definitions. Reachability probing/proceed interaction remains skipped.
- G4: B.3's identity MUST is the identifier check. Verify it at configuration and
  preflight boundaries; family/hidden provenance remain the stated SHOULD limitation.
- G8: III explicitly completes Execution before V/VI assessment. Document the existing
  subject-collection deadline and separate bounded Judge calls; close entry 33's broader
  interpretation without changing timeout behavior.
- Add named-section regressions for each item, run the complete suite after each,
  update API/provider/conformance documents and remaining gaps, then commit/push slice-8.

## Slice 7 — Completed Work (WD 0.41.3)

- Read published revision history for 0.41.2/0.41.3 and changed normative texts through
  exact GitHub file paths at release ref 0.41.3. SPECIFICATION-SOURCES.json records the
  nine retrieved paths and blob IDs; the local ignored specification kit and Brief
  now target 0.41.3. No external test material accessed or added to the repository.
- Confirmed O-1 via test_o1_volume_v_schema_applies_to_evidence_value (V/A.5); confirmed
  O-2 via test_owner_o2_invalid_custom_expected_rejected_at_load_naming_clause and
  test_owner_o2_parameterless_custom_expected_forms (A.5). No Validator behavior changed.
- Gate coverage validates non-control composed clauses, including defaults, inherited
  clauses and reusable extends. Project Gates cover every Suite, Suite Gates only their
  own Suite. Staged validation precedes SQL writes across Project/Gate/Suite/Scenario/
  Contract changes, including removing the last matching clause by edit or deletion.
- Zero usable actionable Results produce not_computed plus insufficient_basis and all
  other reasons. Missing current clauses/Scenarios now produce not_computed rather than
  a numeric partial aggregate. Entry 21's zero-actionable uncertainty is closed by the
  specification; entry 35 retains the explicit conservative completeness interpretation.
- New tests/test_slice_7.py covers seven no-actionable causes, a computable actionable
  failure, missing clause/Scenario, four dimensions at Project/Suite scope, no Suites/
  wrong dimension/control-only coverage, every affected mutation path, reusable extends,
  atomic rejection, removing Gate+clause together, non-dimension exemptions and public
  version metadata. Earlier fixtures were adjusted to supply valid Gate dimensions or
  omit unused Gates; their override/advisory/fixed-Evidence assertions remain intact.
- Whole suite: **386 passed**, one existing Starlette/httpx deprecation warning.
  All earlier slices included; 37 new slice 7 cases. D-6 and D-7 separately passed 323
  and 349 tests, committed as 2acb061 / 7591e06; main and slice-6.1 were pushed first.
- API, PROVIDERS, README, OpenAPI, package/health metadata and Conformance Statement
  target 0.41.3. The current-release review adds S7-1–S7-8 while retaining the historical
  base ledger, unchanged capability identifiers and existing G1/G3–G8/U1 qualifications.
- Deliberate skipped SHOULDs: no pre-run requester report for an unfed Suite dimension
  Gate or unreachable Judge, no availability probe and no proceed flag. Reasons are in
  the plan, API, PROVIDERS and statement. These are not claimed fulfilled by later
  unavailable Results. No other capability or conformance claim was changed.

## Slice 7 — plan (AQEF WD 0.41.3)

- Source: upstream release ref **0.41.3** (the v-prefixed ref was not present), revision
  history entries 0.41.2/0.41.3 and changed Volumes I/III/V, Appendices A/B/H read from
  their exact known specification paths only. Local ignored specification kit updated;
  no repository checkout, directory scan or external test material accessed.
- Confirm O-1 target-value Schema semantics (V Built-in Validators; A.5) and O-2
  Custom expected load-time rejection (A.5) with existing tests and current references.
- I Ch.6 / A.12 / B.3: test no-actionable aggregates retain every reason including
  insufficient_basis and not_computed. A missing current clause/Scenario makes the
  complete requested aggregate uncomputable; do not display a partial subset as its
  numeric value. Record that conservative interpretation in ambiguity 35.
- A.10 / B.3 Gate coverage: at load/change, resolve composed Contracts and collect
  dimensions only from non-control Scenarios. Project Gates cover all Suites; Suite
  Gates only their Suite. Reject uncovered dimension Gates and changes removing the
  last covering clause. Stage candidate definitions before writes, including reusable
  Contract edits and subresource deletion, and retain previous data on rejection.
- III Execution Pipeline pre-invocation SHOULD checks will be deliberately skipped:
  the synchronous request has no separate pre-run reporting phase, and the provider
  contract has no availability-only request. A dummy Judge verdict is not a harmless
  reachability check and would change the stable harness protocol. Global load coverage
  is still mandatory; runtime unavailable Results still block. These are deviations,
  not equivalent substitutes; no proceed flag is claimed. Document them in statement/API.
- Update current specification version everywhere, add release rows to the review,
  retain the same capability/known-gap claims, run all earlier tests, commit/push/tag.

## Slice 6.1 — D-7

- Confirmed Appendix B B.3 Governed configuration change: presence of a Contract is
  not a change. Compare normalized governed values by attachment path after Pydantic
  defaults/dimensions/enums resolve, under the configuration lock. Variable/prompt-only
  edits and echoed Contracts need only the operation's edit Permission; no new Approval.
- Compare all nested project/suite/scenario contracts and Gates on Project PUT, including
  removals. Creation paths still govern newly attached definitions. Dedicated Contract/
  Gate endpoints retain their own C.3 contract_define operation Permission.
- Tests cover Person/Service unchanged-normalized/Variable edits, every nested attachment
  level and added/removed/different values, denied changes leaving configuration intact.
- Whole suite: **349 passed**, one existing Starlette/httpx deprecation warning. No new
  ambiguous reading: B.3 explicitly says creating or changing. D-6 is its separate commit.

## Slice 6.1 — D-6

- Confirmed XII Principals/Audit and C.8 require comprehensive action provenance.
  Added request-local auditing of successful permission checks and existing semantic
  events, Principal id/kind on Executions, and explicit deletion intent. Retained-history
  URLs and global/read-action audit semantics are documented in API and ambiguity 34.
- Regression tests name XII/C.8 and cover Person/Service triggers, denied preflight,
  retained deletion and historical reads, global/read actions, Human Review, control
  confirmation/invalidation and Scenario deletion. Prior audit tests select their
  governed action rather than assuming that no other actions are recorded.
- Whole suite: **323 passed**, one existing Starlette/httpx deprecation warning.

## Slice 6 — Completed Work

- Published CONFORMANCE-REVIEW.md: 402 normative source units (paragraphs, mandatory
  table rows and B.2 property blocks), evidence catalogue with real module/test names,
  per-Volume/Appendix scope accounting, and explicit partial/untested findings. Related
  happy-path coverage is never represented as a full property rejection proof.
- Published CONFORMANCE-STATEMENT.md using §10's specification version and identifiers:
  human_review, multi_judge, seeded_controls; core implicit. It documents unoffered
  capabilities and implementation-defined choices and withholds an unqualified claim
  of Conformance because G1, G3–G8 and U1 remain open. G2 is closed by the correction below.
- Small normative corrections: authenticated framework docs/OpenAPI/health (C.4);
  required Row.variables (A.8/B.2); resolved Service Account owner to an existing Person
  at load/storage (XII/C.4); applied existing offset/limit pagination to ten older
  collection routes (C.6). No new capability or background execution feature was added.
- API/PROVIDERS/README now describe actual synchronous behavior, accepted fixed
  Conversation, nullable/default fields, current authentication/bootstrap behavior,
  pagination, errors, cancelled work and separate assessment timeouts. OPENAPI.json is
  generated from 71 registered operations; unconstrained dynamic response schemas are
  disclosed as G3 rather than portrayed as complete runtime types.
- New ambiguity entries **30–33**: qualified scope declaration, asynchronous REST,
  inherited policies and timeout boundary. Older choices are cross-referenced/superseded
  where the review exposed a gap. No external/conformance test material was accessed.
- Whole suite: **318 passed**, one Starlette/httpx deprecation warning; 19 new slice 6
  regression cases. D-5 separately passed 299 and was pushed as 5b0ade0 / slice-5.1.
- Deliberate SHOULD deviations (with full sources/reasons in the statement): external
  family/provenance and blind reference labelling cannot be verified by this adapter;
  no automatic Requirements/Risk feedback or semantic assertion decomposition; no
  generated/rotating/blinded control-authoring workflow or mandatory recent source
  Evidence; late human confirmation permitted; recommended date/Team/Baseline filters
  not implemented; generated OpenAPI is not a complete prose-derived JSON Schema.
  These decisions do not excuse separate MUST gaps G1/G3–G8/U1. Cheapest-first checks,
  pure validator inputs, controls-first/fail-fast and zero-prior confirmation are followed.

## Slice 6 — plan

- Review §9/§10, the seven principles and all mandatory normative units in scoped
  Volumes I–VIII, X–XII, XVII and Appendices A–C (including property blocks required
  by B.2). Reference Appendices D–K and unoffered capabilities receive an explicit
  scope disposition, not a fictitious implementation/test citation.
- Publish a source-linked MUST/MUST NOT ledger in CONFORMANCE-REVIEW.md. Distinguish
  traced implementation/tests from partial, untested and missing behavior; retain
  known gaps instead of representing passing unit tests as proof of Conformance.
- Publish §10's specification version and capability identifiers; the non-negotiable
  core is implicit, never a capability identifier. State unoffered capabilities,
  implementation-defined choices, deliberate SHOULD deviations and unresolved gaps.
- Compare API/PROVIDERS/README with actual registered operations and model schemas.
  Correct documentation; code changes only for small, unambiguous normative defects.
- No new features, no external/conformance test material. D-5 precedes this slice as
  its own commit/tag. New interpretations and scope findings will be recorded below
  and in AMBIGUITIES.md with source quotations.

## Slice 5.1 — D-5 external review

- A.4 FixedEvidence requires the stored Conversation form. Replaced the unconstrained
  conversation field with the shared runtime Conversation model (nonempty turns,
  strict string prompt/response, forbidden extra fields). Every configuration loader
  now rejects unreadable Evidence before storing it, with the normal 422 field path.
- Regression test `test_a4_fixed_evidence_conversation_rejected_at_every_configuration_load`
  exercises Project POST/PUT, Suite POST and Scenario POST/PUT with message arrays,
  empty turns and nonstring responses, and confirms rejected replacements leave
  configuration unchanged. Existing construction tests cover accepted execution form.
- API documents the accepted JSON form. No new ambiguity: A.4 is explicit.
- Whole suite: **299 passed**, one existing Starlette/httpx deprecation warning.
  Two earlier tests were updated to supply valid Conversation fixtures and expect
  invalid shape rejection at load rather than after direct storage corruption.

## Slice 5 — Completed Work

- Built Human Review pending/completion and Role/timeout routing; independence/stability
  panels, voting/weighted consensus, quorum, member evidence and panel Admission;
  persistent defect/clean controls, actual-Evidence confirmation, class/Oracle-scoped
  invalidation, halt_run, explicit full-run invalidation and fresh-control Requalification.
- Reassessment uses frozen Evidence, retains earlier verdicts and requires a qualified
  corrected Oracle after control failure. Reports expose control/panel signals and
  derived invalidation; late confirmation also invalidates cached evaluation freshness.
- Required earlier-slice changes: guarded Result resolution after invalidation; recursive
  panel Admission; controls scheduled before ordinary work and excluded from Basis;
  provider member calls; optional execution Gate selection; ISO review durations;
  explicit per-control prior provenance. Existing recorded Results remain immutable
  except the specified completion of awaiting_review Human Results.
- API examples cover review, completion, confirmation, full-run invalidation,
  Requalification/reassess and control/panel response locations. PROVIDERS documents
  individual member URLs and unchanged exact Judge wire messages.
- Validation: **284 passed**, including all previous slices and 47 new scoped tests.
  One existing Starlette/httpx deprecation warning. D-4 was separately committed and
  pushed as f1a2f01 / slice-4.1; its C.10 denominator regression remains included.
- New ambiguity entries **25–29** document every implementation choice listed below.
- Limits: generator selection/blinding and authorship/reference-model provenance are
  supplied by configuration and external reviewers; the engine cannot verify hidden
  training data or model ancestry. No generator/UI or conformance statement was added.
  Single-Judge low-confidence automatic routing is optional and remains explicit review.
  Execution retains the earlier synchronous single-process interface. No slice 6 work
  or external/conformance test material was used.

## Slice 5 — plan

### Entities and operations
- Human Reviewer Oracle and pending review routing/completion, block/escalate timeout
  state; existing C.3 review endpoint plus read-only routing information (VI Human Review;
  A.5; C.7). Timed-out reviews stay blocking and never invent a verdict.
- Multi Judge independence/stability, voting/confidence_weighted_mean, quorum, panel
  metadata and per-member evidence (VI Multi Judge/Consensus/Voting/Confidence; A.7).
- Batch-scoped Seeded Control records, confirmation by construction/Validator/Person,
  derived invalidation, skip_class/halt_run, explicit full-run invalidation, fresh-control
  Requalification and guarded reassessment (VIII Seeded Controls; C.3; A.1/A.4/A.9).

### Rules and references
1. Direct Human Expectations produce awaiting_review with null verdict and inapplicable
   Confidence. Low Confidence/unresolved panel consensus may route to a separate Human
   Result resolving the original. Person+review and the routed Role are required;
   captures_confidence determines whether numeric Confidence is required. Completion
   preserves id/recorded_at; escalation changes routing, never verdict (VI; A.5; C.3/C.7).
2. Independence calls each configured Judge once at its own startup-mapped URL; stability
   calls one configuration samples times. Every member sees the same frozen Evidence
   and literal criteria. Preserve per-member verdict/Confidence/error with stable IDs.
   Panel Result includes configured/counted; panel identity includes purpose/configuration.
   Missing availability is never a pass (VI Multi Judge; C.7).
3. Voting counts qualified members/samples: majority > half, unanimous all, numeric
   threshold ceil(fraction*count), default human_review on no winner. confidence_weighted_mean
   is explicit and min_agreement applies. Confidence remains the members' own uncertainty;
   agreement is separate supporting evidence, never substituted for Confidence. Quorum
   defaults full configured count; below it yields not_assessed. A miss excludes all
   stability samples of that Oracle (VI Consensus/Voting/Confidence; A.7).
4. Controls run before ordinary assessments, preserving deterministic order and private
   state. Confirm actual Evidence before any catch/miss claim. Unconfirmed/failed-confirmation
   controls are invalid, infer nothing about any Oracle. Clean controls confirm absence;
   defect controls confirm presence. Fixed Evidence never calls subject. Human confirmation
   can update derived outcome later without rewriting Results/GateResults/Releases (VIII).
5. Each run has one persisted control entry per Scenario, with per-Oracle details when
   there are several. A defect catches only fail; clean passes only pass, with usable
   Confidence. Miss/false_alarm affects same Oracle and declared defect classes; undeclared
   clauses cover every class. Results stay unchanged; invalidated_by is derived. Later
   affected assessments record not_assessed without Oracle calls, others continue (VIII;
   C.3/C.7). Control Results never enter aggregates or Basis.
6. halt_run stops subsequent subject/Oracle work and records full_run, reason halt_run.
   Existing Results of all classes/Oracles are blocked; explicit invalidate requires
   seeded_control_invalidate, a real miss and a nonempty logged reason. Gate reasons
   distinguish defect miss/clean false alarm; Report/evaluation freshness includes derived
   invalidation, so a late confirmation cannot leave a misleading latest Gate (VIII; C.3).
7. Requalification records exact Oracle/class and fresh successful control Result IDs;
   reject wrong class/Oracle/outcome and any control exposed by a miss/false alarm in a
   run to be reassessed. Reassess needs a different corrected Oracle and qualification
   for every applicable class, of every failed kind (defect/clean/both). Same Oracle only
   recovers oracle_unavailable, never a genuine verdict; no subject call. Original chain
   stays intact; current effective state alone determines resolvability (VIII; I Ch.6; C.3).
8. Class/control difficulty defaults not_established, never zero; numeric priors require
   basis/source and independent reference Oracle provenance. Never update from tested
   Oracle performance. No-reference-catch controls require Human confirmation before
   gating. Exposure/generator/source_execution SHOULDs and unverifiable provenance are
   explicitly documented rather than invented (VIII; A.1/A.4).
9. Report keeps all C.10 lists, complete low_confidence denominators (D-4), panel purpose
   and every unadmitted member configuration; a panel is admitted only if every member
   configuration is admitted. Derived invalidation blocks Gates and remains visible in
   metadata/results. Auth/permissions, immutable history, pagination and prior suites
   continue to hold (VI Admission; C.3/C.7/C.10).

### Unclear points
Entries 25–29 record panel Confidence/availability, routing defaults/timeouts, per-Oracle
control outcomes, requalification binding/freshness and prior provenance. No slice 6 work.

## Slice 4.1 — D-4 external review
- Confirmed Appendix C C.10 explicitly requires per-Scenario/per-Oracle inconclusive
  and total counts. Removed the filter that hid pairs with zero inconclusive Results.
- Regression test names C.10 and I Ch.6 Aggregate Basis: three Scenarios, one Judge,
  two inconclusive and one actionable, preserving all three denominator entries.
- Report remains frozen; no recorded Result is modified. Correction committed/tagged
  separately before slice 5. Whole suite: **237 passed**; one existing Starlette/httpx deprecation warning.

## Slice 4 — plan

### Entities and operations
- Effective Result chains: review/reassess endpoints under Execution Results, append-only
  resolutions and the one awaiting_review completion exception (I Ch.6 Result Resolution;
  C.3, C.7). Reassessment uses stored Evidence and the frozen clause/Oracle only.
- Decision service: Metrics, Confidence-modeled weighted aggregates and Basis; batch
  Gates/check producing immutable GateResults and an automatic scoped Snapshot (I Ch.6;
  X; A.10–A.13). Baselines and explicit Snapshots have list/get/create APIs.
- Report: explicit POST generation for one batch plus list/get, frozen C.10 shape and
  six always-present signal lists (XI Reports; C.10).
- Governance: per-GateResult override, Person-approved Baseline, Release Policies and
  revocation, Release Decisions tied to a Report and current Snapshot (XII; A.11–A.14).

### Rules with section references
1. Resolutions are linear: only current non-actionable effective Result; actionable
   cannot reopen. Human review is Person+review (and clause role where declared), only
   inconclusive/unresolved Human Results; same-Oracle reassessment only unavailable.
   Both preserve old records; no subject call; no requalified-control behavior before
   slice 5. Unique resolution links prevent competing branches (I Ch.6; C.3/C.7).
2. Apply Confidence before aggregation: use effective actionable Results at face value;
   non-actionable/stale/unadmitted Results block and are counted separately. Positive
   Contract weight affects pass rate; deterministic Safety failure is an independent
   veto, never outvoted. Seeded Controls are excluded from every aggregate/basis (I Ch.6).
3. Every Gate reads all relevant dimension Results, reports distinct Scenario/Execution
   counts and min_basis_met/not_declared; all applicable failure reasons are retained.
   Empty evidence is not_computed and cannot pass. All Project and scoped Suite Gates
   are evaluated, advisory and blocking; unknown metrics/threshold syntax rejected
   rather than guessed (I Ch.6; A.10/A.12; C.3).
4. Snapshot freezes Environment, inline Contracts in attachment order, every referenced
   reusable Contract with content-hash version, Gates and scoped Baselines. Staleness
   compares full Environment and identified clause content, unnamed clauses against
   whole effective Contract. Re-evaluation never refreshes old Evidence. Release rejects
   any scoped Contract/Gate/Environment change; unrelated scope changes do not affect it
   (I Ch.6 Staleness; X Snapshot Comparison; A.13).
5. Baseline explicitly designates one effective actionable Result/Execution, pins exact
   Evidence, Dataset/version, effective Contract, Oracle, approving Person/role/time.
   Regression compares pass->fail for matching Scenario/clause/Oracle against a named
   Baseline, latest_approved or Snapshot's Baselines; missing comparison cannot pass.
   Drift diagnostics compare prompt/model/dataset/Oracle without literal response diff
   (X; A.11). No automatic baseline replacement.
6. Override names one failed blocking GateResult id AND its batch and Gate, with nonempty
   justification. Person gate_override plus Gate-specific permission; logged Approval
   and Audit; no later evaluation inherits it. Report copies latest GateResults and
   overlays recorded override at generation only (I Ch.6; XII; A.12; C.3/C.5).
7. Report stores C.10 scope, Metrics with definitions and exact Result IDs, all Gates,
   Basis, and six list signals. Frozen after generation, survives live deletion; fresh
   Reports read current Results/Admission and latest evaluations (XI; C.10/C.8).
8. Release requires applicable Gates, matching batch/report/snapshot, current scoped
   configuration. approved iff all blocking Gates pass; overridden iff every failed
   blocking Gate has its own override; rejected remains allowed. Every applicable
   advisory Gate is included. Actor/role/time and Approval/Audit are recorded (A.12).
9. Only Person release_decide may create/revoke a Policy; immutable except revocation.
   Service Account Release requires in-force Policy covering actor/Suite/Environment,
   only approved with all blocking Gates passing without overrides, or rejected.
   Baseline/override are Person-only regardless of permissions (XII; A.14; C.4/C.5).
10. Authenticated reads require read; writes use canonical atomic permissions; bounded
    pagination, typed requests, reason-bearing errors and durable append-only history
    across restart. No slice-5 panels/controls/requalification implemented (C.3–C.8).

### Unclear points
Entries 20–24 record batch scope, thresholds/weights, Report generation, baseline
identity/comparison and review/release authoring fields. Tests cover each numbered rule.

## Slice 4 — Completed Work

### What was built
- `engine/decision.py` and `engine/api/decision.py`: complete batch decision path with
  Confidence-modeled weighted aggregation, separate deterministic Safety/declared veto,
  Basis (including per-metric bases for ThresholdMaps), GateResults and scoped Snapshots.
- Linear review/reassess Result chains with unique resolution links and no subject
  re-invocation; awaiting_review completion is the only in-place Result change and
  preserves recorded_at. Same-Oracle recovery of unavailable Validator/Judge is supported.
- Frozen Reports with exact Result IDs/Metric definitions, all six list signals, explicit
  generation API, and baseline comparison/drift correlations. Reports refresh evaluations
  for changed config, effective Result standing or Admission, and otherwise preserve
  exact GateResult/override identities. Historical Reports never change.
- Person-approved explicit Baselines pin Result, Evidence, Dataset and full configuration;
  regression checks named/latest Baseline or a Snapshot's frozen Baseline IDs.
- Exact-GateResult overrides, standing Release Policy approval/revocation, and Release
  records derived from matching current Snapshot/Report/latest evaluation. Advisory Gates
  are retained. Automation can record only covered approved/rejected decisions under
  an in-force Person-approved Policy; override/baseline/review remain Person-only.
- Persistent append-only decision records, pagination/get APIs and Approval/Audit traces.
  Decision/configuration writes and Admission changes are serialized by a per-Storage
  lock in the single-process Minimal Engine deployment. SQLite unique links independently
  reject duplicate resolution branches.

### Required earlier behavior changes
- Result adds optional resolves; absent remains absent on earlier normal Result shapes.
  Assessment helpers accept a resolution target and re-use frozen Evidence/configuration.
- Empty Dataset batches now persist batch scope alongside executions, allowing Gates
  to record not_computed/insufficient_basis instead of losing the returned batch ID.
- Project GET now reflects current project Gate definitions. Gate list/get/update also
  handle Suite Gates, retaining scope, and registration enforces cross-Suite/Project
  Gate name uniqueness. Full Project round trips cannot revert accepted Gate edits.
- Shared StorageConflictError handling returns an observable 409; old request/error
  conventions and the subject/Judge provider protocols are unchanged.

### Tests and results
- `python -m pytest -q`: **236 passed**, including all 193 cases after O-2 and **43 new
  slice-4 cases** in `tests/test_decision.py`. One existing Starlette/httpx deprecation
  warning remains. `git diff --check` passes.
- Cases cover planned rules 1–10: linear/duplicate/actionable resolution rejection,
  exact Oracle recovery without subject calls, awaiting_review completion/freshness,
  Confidence and admission blocking, weights/maps/resource metrics, Safety/declared
  veto, all applicable reasons, honest Basis and row breadth, seeded-result exclusion,
  empty/failed batches, immutable snapshots/reports, named/unnamed clause staleness,
  unchanged unrelated scope, Project/Suite Gate updates, exact override scope, advisory
  versus blocking/no Gates, Person-only actions and Gate-specific permissions, policy
  actor/Suite/Environment coverage and revocation, approved/rejected/overridden releases,
  explicit Baseline/Snapshot regression, six Report signals, restart and deletion retention.
- New ambiguity entries: **20–24**. O-2 was completed separately in **df49a83**, tagged
  and pushed as slice-3.2 before implementation of this slice. No conformance/external
  test material accessed; no changes to the supplied specification.

### Deliberate limits / deferred work
- Full Human Review routing/escalation/timeouts, Multi Judge panels and seeded-control
  confirmation/invalidation/requalification remain slice 5. This slice implements only
  the resolution endpoints Chapter 6/C.3 require, rejecting requests needing unavailable
  requalification. Their Report signal lists remain present even when empty.
- Action Boundary enforcement/acting tools, nonstatic datasets, UI/Dashboards, SDKs and
  CI integrations remain outside this engine's scope. Existing recorded boundary facts
  can be surfaced without enabling those capabilities.
- Snapshot reusable versions are content hashes because configuration has no explicit
  Contract version field. Full copied contents preserve reproducibility. Aggregate
  statistical intervals are MAY and are not implemented; no statistical number is
  mislabeled Confidence. No in-scope MUST is intentionally omitted.

## Slice 3.2 — O-2 owner decision
- Parameterless Custom Validator Constraints accept expected null or {}. All other
  structures fail model validation at configuration load, naming the clause id (or
  validator/target for an unnamed clause). The shared Constraint model covers Project,
  Suite, Scenario and reusable Contract routes. Defensive runtime checks accept both.
- AMBIGUITIES entry 19 replaces the earlier choice; API.md documents both forms.
- Whole suite: **193 passed**. Seven owner-decision cases replace the previous runtime
  rejection test; the earlier dimension-only test now uses a valid parameterless form.
- This correction is committed/tagged separately as slice-3.2 before slice 4 work.

## Slice 3.1 — External review corrections

### D-3 — accepted configuration replacement takes effect (fixed)
- Read Appendix C §C.3 (Project/Environment/Suite/Scenario/Contract operations) and
  Volume I Chapter 6 (configuration consistency and staleness). The review is required
  by “Replace Project configuration”: acknowledging a new tree while executing the old
  child records was a storage defect, not an alternative interpretation.
- Project PUT now replaces its live Environment/Suite/Scenario records in the same
  SQLite transaction as the parent JSON and updates declared named Contracts/Gates.
  Dataset versions are inserted or reused unchanged; changing a version is a 409 and
  rolls back the entire configuration transaction. Previously registered dataset
  versions and reusable Contracts remain addressable in their independent registries;
  removing a declaration does not silently delete such versioned/reference resources.
- Project GET/list now project current Environment/Suite child records and current
  named project Contract definitions. Individual Scenario/Environment/Contract edits,
  new Suites and Scenario additions/deletions therefore survive a GET/PUT round trip.
  Suites have creation/read routes in C.3, no Suite PUT route was added.
- Configuration changes affect later Executions; frozen earlier Executions/Results are
  retained exactly. No staleness/Gate implementation from slice 4 was added.
- Related code touched: Project and Suite governance now detects nested Scenario
  Contracts; removal of an existing Scenario Contract also requires contract_define.
  This preserves C.5 governance when accepted nested changes become executable.
  Project PUT reports storage conflicts as 409 and checks missing Project as 404.

### O-1 — schema instance is the held target value (owner decision implemented)
- JSON Schema objects/Booleans now validate the target as held in Evidence. A Response
  stays a string; plain nonempty text passes a nonempty string schema, empty text fails.
- JSON syntax checking remains explicit via expected: "json". Dotted paths into a text
  Response still decode JSON during target selection before checking the selected value.
- Updated AMBIGUITIES entry 12 and added entry 18, explicitly marking the previous
  implicit-decoding choice superseded by the project owner's decision. API.md describes
  the resulting behavior. Custom schema rules share the corrected implementation.

### Validation
- `python -m pytest -q`: **187 passed** (168 existing + 19 new regression cases).
- `tests/test_review_slice_3_1.py` names C.3 / I Chapter 6 for D-3 and Volume V Built-in
  Validators for O-1; covers full replacement, sub-resource edits, Suite/Scenario
  additions/removal, named/referenced Contracts, Environment replacement, new Dataset
  version resolution, atomic rollback, retained history, nested governance, plain-text
  and empty Responses, JSON syntax, JSON paths and Boolean schemas.
- Three earlier pure schema test inputs now use actual object values rather than
  JSON-encoded text, retaining their object-schema intent under O-1.
- `git diff --check` passes. The existing Starlette/httpx deprecation warning remains.

## Slice 3 — plan

### Entities and operations
- Validator Engine: built-in schema, structural, forbidden-content, latency and cost
  checks; deterministic project-scoped Custom Validators; target evidence selection.
  Tool-call and boundary checks apply only to the excluded action_boundary capability
  (Volume V Architecture, Built-ins, Custom Validators, SDK; A.5).
- Judge Engine: one HTTP Single Judge per Expectation, explicit criteria and source of
  Confidence, assertions disclosure and unavailable outcomes (VI Architecture, Single
  Judge, Confidence; C.7). Uses the existing startup provider URL mapping.
- Result: append-only C.7 records, automatic after successful Execution only; paginated,
  filterable execution Results resource. Recorded Evidence/configuration remain frozen.
- Admission: Person-only POST and read/list API, strict C.3 consistency validation,
  generated recording fields, append-only acceptance order and latest-status lookup.

### Rules and references
1. Completed Evidence alone enters assessment; all Constraints are checked before any
   Judge. Run cheap built-ins before expensive schema/structural/custom checks, preserving
   declaration order for ties. Record every applied clause's Result, including errors;
   failed/unavailable validation short-circuits Judges as dictated by composition (V
   Execution Order, Composition, Pipeline; I Chapter 3). No placeholder Judge Results
   are fabricated for short-circuited Expectations (C.7 closed dispositions).
2. Validators depend only on selected frozen Evidence and versioned configuration,
   never live time/network/randomness. Verdicts have confidence `not_applicable` and
   sufficient supporting evidence. Missing target/configuration or crashed checks are
   oracle_unavailable, not fail; completed mismatches are fail (V Architecture, SDK).
   AND requires all; OR requires one; veto failure always blocks, and unavailable
   validation blocks even if another OR operand passes (V Composition; C.7).
3. Built-in targets/expected formats are explicitly documented; schema uses local-only
   JSON Schema, forbidden-content literal/regex patterns, structural ordered required
   steps, latency recorded execution duration and cost recorded usage/resources (V
   Built-ins, A.5). Never fetch remote schemas. Unsupported shapes yield unavailable.
4. Custom registration exposes only a restricted declarative deterministic check,
   bound to a Project and immutable name/version/configuration. No arbitrary Python,
   model or HTTP check runs as a Validator. Registration requires contract_define and
   its existing Approval Workflow; public API and examples in API.md. Version/config
   are frozen at preflight (V Custom Validators, SDK; C.4; ambiguity 14).
5. Single Judge receives frozen Conversation/Artifacts and literal criteria; no Judge
   runs as its own subject. Stable Oracle identity covers model, confidence_source,
   criteria and protocol version; stable clause references use id or frozen contract
   hash/index when absent. Single sources self_rating/token_probability are supported;
   agreement needs multi_judge and is rejected for Single Judge (VI; A.6; I Chapter 3).
6. Judge verdict pass/fail plus finite numeric Confidence [0,1] is actionable at/above
   threshold, inconclusive below. Missing/invalid Confidence or protocol, transport
   failure, timeout or unmapped model yields oracle_unavailable; preserve raw response
   and any seen verdict in supporting evidence. One bounded call per assessment, no
   automatic re-attempts (permitted, not required). Multiple assertions require an
   assertions count >1 from the provider, otherwise an explicit atomic declaration
   (VI Single Judge, Confidence; C.7). No resolution/review/panel behavior in this slice.
7. Result records always include required C.7 fields, no null Confidence; optional
   panel/assertions/resolves/invalidated_by are absent unless applicable. Immutable
   history survives restart/live deletion; no API can overwrite a Result (C.7–C.8).
8. Admission validates all C.3 fields, versioned Reference Set, reviewer list, positive
   items, closed verdict keys/nonnegative totals, raw agreement, finite chance measure
   and threshold consistency. Only a Person with review records it; read is separate.
   Generated id/time/actor are rejected as input; latest accepted record determines
   admission, including withdrawal and not_computed=false (VI Admission; C.3–C.4).

### Unclear points
AMBIGUITIES entries 12–17 describe target/expected formats, composition, Custom
Validator registration, identity/assertions, malformed Judge outputs and Admission.
Tests cover every numbered rule, including earlier-slice behavior and real HTTP Judge.

## Slice 3 — Completed Work

### What was built
- `engine/validators.py`: pure built-in checks over selected frozen Evidence, explicit
  target/expected formats, local-only JSON Schema and a restricted declarative Custom
  Validator evaluator. Schema validation uses pinned jsonschema 4.23.0.
- `engine/assessment.py`: automatic Validation-before-Evaluation pipeline, cheapest-first
  Constraint evaluation, AND/OR/hard-veto handling, unavailable short-circuiting, Single
  Judge HTTP calls, Confidence-qualified dispositions, assertion-count disclosure and
  stable Oracle/clause identities.
- `engine/models/assessment.py`: consistent C.7 Result shape and strict C.3 Admission
  input validation. Confidence is numeric or not_applicable, never null.
- SQLite append-only Result/Admission stores and immutable project-local Custom
  Validator definitions; versioned rules are frozen before calls. Latest Admission is
  determined by acceptance order and later nonadmission withdraws earlier admission.
- Authenticated Admission and Custom Validator API, paginated/filterable Results,
  complete Judge protocol/startup URL mapping and documented registration examples.

### Required changes to earlier behavior
- Successful Execution POST now waits for assessment and its Results endpoint returns
  actual Results, as Volume V and C.7 require. Execution status/duration still describe
  Evidence collection; failed collection is never assessed. Historical slice-2 Executions
  are not automatically replayed or modified. One slice-2 test's empty-Results assertion
  was updated to check the now-required unavailable Result for its old invalid structural
  placeholder rule; all remaining earlier tests were retained.
- Preflight now rejects unsupported composition, Single Judge agreement Confidence,
  identical subject/Judge model, and execution of Human Review/Multi Judge Expectations
  (deferred to slice 5). Definition schemas for future capabilities are unchanged.
- New `configuration.validators` freezes registered rule bindings with runtime Evidence.
  Provider transport, subject wire protocol and recorded Execution immutability are unchanged.

### Tests and results
- `python -m pytest -q`: **168 passed**, Python 3.12.1; all 73 earlier cases (one required
  assertion update above), plus 95 new cases in `tests/test_assessment.py`.
- Tests cover all eight planned rules: pure built-ins and targets; malformed/missing
  checks; recorded latency/cost and cheapest-first order; composition/veto/unavailable
  blocking; Custom registration, governance, immutable/frozen version bindings; correct
  Judge request and self-rating/token probability Confidence; low/boundary/high Confidence;
  assertions; malformed/absent Confidence and protocol fields; transport/429/redirect/
  timeout/invalid JSON; no retries; immutable Results and Admission history; identity;
  strict Admission required/generated fields, consistency, permissions, Person-only
  action, acceptance order/withdrawal; real loopback HTTP Judge and SQLite restart.
- `git diff --check` passes. One existing Starlette/httpx deprecation warning remains.
- New ambiguities: **12–17** (formats, composition, registration, identity/assertions,
  unavailable Judge output, Admission). No external/conformance test material accessed.

### Deliberate limits, SHOULDs and deferred work
- Tool-call and Boundary Validators require action_boundary, explicitly excluded by
  BRIEF §3; applying them is unavailable rather than a silent pass.
- Multi Judge, Human Review, resolution/reassess, Gate/Release enforcement and control
  confirmation/invalidation stay in their designated later slices. Low Confidence is
  stored as inconclusive; no later-slice routing or verdict is invented.
- Custom registration implements a pure declarative interface, not arbitrary executable
  plugins or a public language SDK. Its evaluator has only target Evidence and frozen
  configuration inputs, satisfying the SDK's input-isolation SHOULDs.
- Cheapest-first uses fixed built-in cost classes and declaration order within ties;
  custom checks run last. No empirical timing/clock affects Validator ordering.
- Oracle transport re-attempts are MAY, deliberately not used: one bounded attempt is
  recorded. Malformed/unavailable output remains auditable without a replacement call.
- Reference Set scoring/provenance is supplied by the recording Person; Admission does
  not run an automatic scoring workflow. Human independence, blind labels, excluded
  alignment/exposed items, arbitration reasoning and multiple sources are documented
  authoring SHOULDs that the engine cannot verify from the C.3 aggregate record. A
  versioned reference_set is required. No known in-scope MUST is deliberately skipped.

## Slice 2 — plan

### Entities and operations
- Execution batch: authenticated `POST /projects/{project}/executions` with `suite` and
  `environment`; one Execution per Scenario × pinned dataset row (or one for fixed
  Variables/Evidence). Read metadata, Conversation, Artifacts and empty Results via
  Appendix C §C.2–C.4; paginated/filterable execution list (§C.6).
- Execution: immutable completed record containing IDs, timestamps, status, frozen
  Scenario, Environment, effective Contract, resolved settings, Variables, row identity,
  scheduling decision, attempts and errors (Volume III Runtime, Scheduling, Retry).
- Conversation: `{turns: [{prompt, response}]}`. Context is a private accumulated
  transcript; the deterministic continuation prompt is `Continue.` when the provider
  explicitly returns `complete: false` (Volume III Variables, Context, Conversation Engine).
- Artifacts: provider auxiliary data plus locally measured per-call latency and usage,
  captured on receipt; retained partial evidence is never assessed (Artifact Collection).

### Rules and references
1. Preflight the entire batch before any call: resolve existing Suite/Environment,
   versioned rows, all placeholders, effective Contracts and provider mapping. Reject
   missing inputs, unsupported scheduling and invalid durations (III Pipeline, Variables;
   A.4, A.9; C.1). Deterministic interpolation uses documented canonical JSON for nonstrings.
2. Resolve Project defaults and Suite overrides field by field, replacing RetryConfig as
   a field; default sequential, one worker, 30s timeout, no retry (A.9; ambiguity 7).
3. Log trigger actor/time, ordering, row, settings and configuration before running;
   sequential follows Scenario and row declaration order, parallel uses a bounded pool
   with private deep-copied state and preserves output order (III Scheduling, Parallelization).
4. Retry only infrastructure failure before any genuine Response in the Execution;
   preserve every attempt/error. `max_attempts` is a maximum retry count per A.9.
   Exhaustion and whole-Execution timeout yield infrastructure failure, no Conversation
   for assessment; never retry after a Response, including later-turn failure (III Retry,
   Timeouts). Keep partial turns separately for diagnosis.
5. Runtime freezes Environment/configuration, Variables and effective Contract; identical
   input yields identical prompt and provider conditions, independent of worker placement
   (III Runtime, Variables; I Chapter 4). No distributed topology is required.
6. A completed run supplies exactly one Conversation; multi-turn next prompt and finish
   logic are deterministic. Capture returned Artifacts/usage and observed latency per
   call. Fixed Evidence bypasses the subject and copies its Conversation/Artifacts into
   the same batch and Environment (III Pipeline, Context, Conversation Engine, Collection).
7. Persist evidence in SQLite independently of live configuration deletion; completed
   records have no update/delete API. Reads require `read`, triggers `execute`; errors
   name reasons; lists support offset/limit and suite/environment/status/date filters
   (C.3, C.4, C.6, C.8). No assessment, resolution or control confirmation in this slice.
8. Load and validate identifier-to-HTTP(S)-URL mapping once at app creation from
   `AQEF_PROVIDER_URLS`; no URL in AQEF configuration. Missing mapping rejects preflight;
   malformed startup settings fail startup. Subject wire protocol is fully specified in
   PROVIDERS.md (BRIEF §4; III Runtime).

### Unclear points
Entries 7–11 in AMBIGUITIES.md record defaults/inheritance, batch/wire shape,
multi-turn/retry boundaries, evidence on failure, and canonical variable rendering.
Each numbered rule above will have unit/API coverage; the whole earlier suite must pass.

## Slice 2 — Completed Work

### What was built
- `engine/execution.py`: batch preflight and expansion, frozen runtime configuration,
  deterministic prompt rendering and continuation, private Context/Variables, sequential
  and bounded parallel scheduling, retry histories and total execution deadlines.
- `engine/providers.py`: startup identifier-to-URL mapping validation, HTTP subject
  transport and strict response envelope. PROVIDERS.md now defines the exact wire
  protocol, PowerShell startup example, mapping lifecycle and failure behavior.
- `engine/api/executions.py`: authenticated execution trigger/list/metadata, Conversation,
  Artifacts and empty Results endpoints. Pagination and common execution filters included.
- SQLite runtime history persists independently of live configuration and across restart;
  scheduling decisions are written before calls and terminal records reject replacement.
- Fixed Evidence is validated and supplied without invoking the subject; confirmation,
  assessment and downstream decisions remain in their designated later slices.

### Earlier behavior changed because the specification requires it
- ExecutionConfig now serializes only supplied fields. Previously SQLite serialization
  materialized omitted values as null/defaults, losing field presence and breaking A.9's
  field-by-field inheritance. Explicit values (including explicit null for preflight
  rejection) are preserved. No earlier tests or governance behavior were changed.
- Direct dependencies are pinned to the installed, tested versions as BRIEF §4 requires.
  Existing LICENSE and the untracked owner-supplied AGENTS.md are left untouched.

### Tests and results
- `python -m pytest -q`: **73 passed** on Python 3.12.1, comprising all 42 pre-existing
  cases and 31 new cases in `tests/test_execution.py`.
- Coverage includes all eight planned rules: real loopback HTTP integration and SQLite
  restart; strict wire/settings validation; authentication/permissions; row expansion;
  preflight with no side effects; immutable history/deletion survival; canonical rendering;
  settings inheritance/repeatability; sequential/parallel pool bounds and state isolation;
  retry budget/exhaustion; malformed envelopes after a real Response; multi-turn Context;
  timeout across turns; HTTP 429/redirect/malformed JSON; fixed Evidence; pagination/filters.
- One installed Starlette/httpx deprecation warning remains; it does not affect results.
- New ambiguity entries: **7–11**. No conformance test material was accessed.

### Deliberate limits and SHOULDs
- No distributed worker topology: the specification permits a single-process Minimal
  Engine. Scheduling is on-demand sequential/parallel; unrecognized strategies are
  rejected instead of interpreted as cadence or priority syntax.
- No acting tools/Action Boundary, nonstatic sources, assessment or Decision behavior.
  Results are empty until slice 3. Control confirmation/invalidation is slice 5.
- Fixed Evidence source_execution is retained when supplied; the engine does not invent
  provenance when absent (A.4 SHOULD). Callers remain responsible for supplying recently
  captured Evidence from the same Environment.
- Execution POST is synchronous. A process crash may leave a queued/running diagnostic
  record; there is no automatic replay on restart, which could replace a real Response
  whose receipt was interrupted. Remote provider work cannot be undone on local timeout.

## Slice 1 — Plan

### 1. Overview
Slice 1 ("Foundation and Definition") implements the foundational entities, governance, security, and static configuration definitions of the AQEF engine. It provides the core data structures, storage, validation rules, approval workflows, and REST API endpoints required before any runtime execution or evaluation can occur.

---

### 2. Entities & API Resources to Implement

#### 2.1 Governance & Security
1. **Principal** (`Person` or `ServiceAccount`)
   - `id`: unique string identifier
   - `kind`: `"person"` or `"service_account"`
   - `name`: string
   - `email`: string
   - `team_ids`: list of Team IDs
   - `roles`: list of Role names
   - `owner_person_id`: string (MUST be present for `service_account`, MUST be null for `person`)
2. **Team**
   - API: `GET /teams`, `POST /teams`
   - Fields: `id`, `name`, `description`
3. **Role & Permission**
   - API: `GET /roles`, `POST /roles`
   - Role fields: `name`, `permissions` (list of permission strings)
4. **Approval Record**
   - API: `GET /projects/{project}/approvals`
   - Fields: `id`, `project`, `action` (`contract_define`, etc.), `target_resource`, `requested_by`, `approved_by`, `status`, `created_at`, `details`
5. **Audit Log**
   - API: `GET /projects/{project}/audit`
   - Fields: `id`, `project`, `action`, `principal_id`, `principal_kind`, `timestamp`, `details`

#### 2.2 Domain Entities & Configuration
6. **Project**
   - API: `GET /projects`, `POST /projects`, `GET /projects/{project}`, `PUT /projects/{project}`, `DELETE /projects/{project}`
   - Fields: `name`, `environments`, `suites`, `execution`, `datasets`, `defect_classes`, `contracts`, `quality_gates`
7. **Environment**
   - API: `GET /projects/{project}/environments`, `POST /projects/{project}/environments`, `GET /projects/{project}/environments/{env}`, `PUT /projects/{project}/environments/{env}`, `DELETE /projects/{project}/environments/{env}`
   - Fields: `name`, `model_version`, `prompt_version`, `tool_configuration`, `action_boundary`, `infra_target`
8. **Suite**
   - API: `GET /projects/{project}/suites`, `POST /projects/{project}/suites`, `GET /projects/{project}/suites/{suite}`
   - Fields: `name`, `scenarios`, `contracts`, `quality_gates`, `execution`
9. **Scenario**
   - API: `GET .../scenarios/{scenario}`, `POST .../scenarios`, `PUT .../scenarios/{scenario}`, `DELETE .../scenarios/{scenario}`
   - Fields: `name`, `contract`, `prompt`, `dataset`, `variables`, `seeded_control`, `evidence`
10. **Static Dataset**
    - API: `GET /projects/{project}/datasets`, `POST /projects/{project}/datasets`, `GET /projects/{project}/datasets/{dataset}`, `GET /projects/{project}/datasets/{dataset}/rows`, `POST /projects/{project}/datasets/{dataset}/versions`
    - Fields: `name`, `version`, `source` (`"static"` in scope for Slice 1), `rows` (list of `Row(id, variables)`)
11. **Quality Contract & Reusable Contract**
    - API: `GET /projects/{project}/contracts`, `POST /projects/{project}/contracts`, `GET /projects/{project}/contracts/{contract}`, `PUT /projects/{project}/contracts/{contract}`
    - Fields: `name`, `constraints`, `expectations`, `policies`, `extends`
12. **Quality Gate**
    - API: `GET /projects/{project}/gates`, `POST /projects/{project}/gates`, `PUT /projects/{project}/gates/{gate}`
    - Fields: `name`, `aggregate`, `threshold`, `compare_against`, `min_basis`, `on_failure`, `override_requires`, `require_admitted_judges`

---

### 3. MUST and MUST NOT Rules with Section References

#### 3.1 Governance, Authentication, and Permissions
- **[Spec Front-Matter §10; Volume XII §Principals; Appendix C §C.4]**
  - All API operations MUST be authenticated with a token resolving to a Principal.
  - A Service Account MUST have an owning Person accountable for what it does.
  - A Service Account MUST NOT be set up to look like a Person (`kind` must accurately distinguish `person` from `service_account`).
  - Permissions MUST be checkable independently of any Role that happens to include it.
  - Every mutating operation MUST check the resolved Principal's Permissions before executing. If permissions are missing, the API MUST reject the request (HTTP 403 Forbidden).
  - Automation (Service Account) may carry out a decision a person made; it MAY NOT make one.
  - `contract_define` MAY be applied by a Service Account only when approved by a Person in an external review; the approval record MUST name that Person and reference the external review.
  - Creating or changing a `contract`, `contracts`, or `quality_gates` value, on whatever resource (Project, Suite, or Scenario), is `contract_define` and MUST be governed and audited under `contract_define` **[Appendix C §C.5; Appendix B §B.3]**.

#### 3.2 Projects & Environments
- **[Appendix A §A.1; Appendix B §B.2]**
  - A Project MUST have a unique non-empty `name`.
  - A Project MUST define at least one Environment in `environments`.
- **[Appendix A §A.2; Appendix B §B.2, §B.3]**
  - An Environment `name` MUST be unique within the Project.
  - An Environment MUST define `model_version`, `prompt_version`, `tool_configuration`, and `infra_target`.
  - When `tool_configuration` is not null, `action_boundary` MUST be declared **[Appendix B §B.2, §B.3]**.
  - `tripwire: true` on a BoundaryEntry is valid ONLY when `kind` is `stub` **[Appendix B §B.2]**.
- **[Appendix C §C.8]**
  - `DELETE` on an Environment, Dataset, or Contract still referenced by an existing entity, Baseline, Snapshot, or Report MUST be rejected or preserved as a frozen historical record, never silently broken.
  - `DELETE /projects/{project}` MUST NOT be permitted while the Project has Baselines, Reports, or audit records unless the caller explicitly requests retention or deletion is separately authorized.

#### 3.3 Suites & Scenarios
- **[Appendix A §A.3; Appendix B §B.2]**
  - A Suite `name` MUST be unique within the Project.
  - A Suite MUST contain at least one Scenario.
  - A Quality Gate name MUST be unique across the Project and its Suites **[Appendix A §A.3; Appendix B §B.3]**.
- **[Appendix A §A.4; Appendix B §B.2, §B.3]**
  - A Scenario `name` MUST be unique within its Suite.
  - A Scenario MUST specify either `dataset` or `variables` (or neither); it MUST NOT specify both.
  - When a Dataset is referenced, it MUST be formatted as `name@version`. A reference without a version MUST NOT be accepted.
  - A Scenario MUST carry `prompt` unless its `dataset` is `production_replay` or it carries `evidence`.
  - A prompt template referencing a Variable that is not supplied by the Scenario's `variables` or every row of its Dataset MUST be rejected before execution starts **[Appendix A §A.4; Appendix B §B.3]**.
  - Fixed Evidence (`evidence`) MAY appear only on a Seeded Control with `confirmed_by: construction`, and then is REQUIRED. It MUST NOT carry `prompt`, `dataset`, or `variables` **[Appendix A §A.4; Appendix B §B.2, §B.3]**.
  - `planted_defect` is REQUIRED when `kind` is `defect` or absent, and MUST NOT appear when `kind` is `clean` **[Appendix B §B.2]**.
  - `difficulty_prior` MUST NOT appear on a clean control, and MUST NOT default to `0.0` (absent means `"not_established"`) **[Appendix A §A.4; Appendix B §B.2]**.
  - `confirmation` is REQUIRED when `confirmed_by` is `validator` and MUST NOT appear otherwise **[Appendix B §B.2]**.

#### 3.4 Quality Contracts & Composition
- **[Volume VII; Appendix A §A.5; Appendix B §B.2, §B.3]**
  - A Contract with zero Constraints and zero Expectations is invalid (MUST contain at least one Constraint or Expectation).
  - An Expectation MUST specify exactly one of `judge`, `multi_judge`, or `human_reviewer`.
  - An Expectation with `judge` or `multi_judge` MUST specify `confidence_threshold` (Float 0.0–1.0).
  - A Constraint MUST NOT specify a `confidence_threshold` (a Validator carries no Confidence).
  - When `on_timeout` is `escalate`, `escalate_to` is REQUIRED; otherwise `escalate_to` MUST NOT appear **[Appendix B §B.2]**.
  - A Constraint bound to a Custom Validator MUST declare `dimension` **[Appendix B §B.3]**.
  - A clause `id` MUST be unique within the Contract that declares it **[Appendix B §B.3]**.
- **[Volume VII — Contract Composition; Appendix B §B.3]**
  - Contract Composition is additive across contributing Contracts (Project, Suite, Scenario, and `extends`).
  - Two contributed clauses are the same clause only when they declare the same `id`. Identical content is one clause; differing content is an explicit composition conflict that MUST be surfaced and rejected, never silently resolved.
  - A lower level adds clauses but cannot remove or weaken a clause contributed by a higher one.
  - A clause without an `id` is never the same clause as another: it is added and applies alongside whatever was contributed.
  - For every Scenario in every Suite, the effective Contract resulting from composition MUST contain at least one clause.

#### 3.5 Datasets
- **[Volume IV; Appendix A §A.8; Appendix B §B.2, §B.3]**
  - Every Dataset MUST be versioned.
  - Dataset source for Slice 1 is restricted to `"static"`.
  - When `source` is `"static"`, `rows` is REQUIRED.
  - Each Row MUST have a unique `id` and a `variables` mapping.
  - Two configurations referencing the same Dataset `name` + `version` MUST resolve to identical rows. Any attempt to modify an existing version MUST be rejected (immutability).

#### 3.6 Quality Gates
- **[Appendix A §A.10; Appendix B §B.2, §B.3]**
  - A Gate `name` MUST be unique across the Project and all its Suites.
  - `aggregate` MUST be specified (`safety`, `functional`, `semantic`, `operational`, `regression`, etc.).
  - `on_failure` MUST be specified as `block_release` or `warn`.
  - If `min_basis` is declared, at least one of `results` or `scenarios` MUST be present.

#### 3.7 ExecutionConfig (Retry and Timeout)
- **[Appendix A §A.9; Appendix B §B.2, §B.3]**
  - In `RetryConfig`, `on` MUST be strictly `infrastructure_failure`. Any other value MUST be rejected.

---

### 4. Unclear Points (Recorded in `docs/AMBIGUITIES.md`)
1. **Approval Workflow Mechanism for `contract_define`**: Direct execution with inline approval logging for Persons with permission; required `approved_by` (Person) and `external_review_reference` for Service Accounts.
2. **Dataset Version Immutability**: Dataset versions are strictly immutable. Registering the same name and version twice returns a 409 Conflict.
3. **Contract Composition Conflict**: Any difference in attributes between clauses sharing an `id` is surfaced as an explicit composition conflict error.
4. **Project Deletion with History**: Deleting a project with history requires explicit `retain_history=true` parameter or admin override.
5. **Bearer Token Authentication**: Tokens mapped to Principals in database/store; requests without valid token rejected with 401.

---

## Slice 1 — Completed Work

### What was built:
1. **Repository Layout**:
   - `engine/models/`: Domain schemas for Principals, Teams, Roles, Projects, Environments, Suites, Scenarios, Datasets, Quality Contracts, Quality Gates, and ExecutionConfig.
   - `engine/storage.py`: SQLite-backed persistence layer for all configuration entities, approvals, audit logs, and referential integrity tracking.
   - `engine/auth.py`: Bearer token authentication, role/permission resolution, and governance side effects enforcement for `contract_define`.
   - `engine/composition.py`: Contract Composition implementation (additive composition, clause identity via `id`, conflict detection, and effective contract derivation).
   - `engine/validation.py`: Load-time semantic cross-type validation (Independent Oracles identity rule, dataset resolution, gate uniqueness, prompt variable interpolation).
   - `engine/api/`: REST API endpoints for Projects, Environments, Suites, Scenarios, Datasets, Contracts, Gates, Teams, Roles, Principals, Approvals, and Audit logs.
   - `engine/main.py`: FastAPI application entrypoint with idempotent bootstrap logic.
   - `docs/`: `IMPLEMENTATION_NOTES.md`, `AMBIGUITIES.md`, `PROVIDERS.md`, `API.md`.
2. **Tests**:
   - `tests/test_governance.py`: Tests for Principals, Service Accounts, Roles, Permissions, and `contract_define` governance.
   - `tests/test_contracts_composition.py`: Tests for Contracts, Constraints, Expectations, and additive Contract Composition with conflict surfacing.
   - `tests/test_domain_validation.py`: Tests for Project, Environment, Suite, Scenario, Seeded Control, Dataset versioning, MinBasis, and Independent Oracle rules.
   - `tests/test_api.py`: Integration tests for all Slice 1 REST API endpoints.
   - Total: 39 tests passing (100% pass rate).

### Deviations from SHOULD-level requirements:
- None. All applicable MUST, MUST NOT, and SHOULD requirements for Slice 1 scope were fully implemented.


## Slice 18 — AQEF 1.0-CR2 draft

### Slice 18.1 — draft 2 completion

Archive SHA-256: `65344b36ce4b7326bc5f4439f3d6c1e88a21c839abff5513e5a97a9835d07df9`.
Draft 2 replaces the first archive. It closes the answer-key input shape by requiring
identical fields for control/non-control items of the same clause, and confirms the
clause-bound Oracle identity for `not_assessed` Results.

The owner's CR1.4-to-CR1.10 comparison says all changes were editorial except CR1.5's
Volume XVI requirement to check Custom Validator determinism and absence of Confidence as
far as checks can reach. Slice 17 already has the two-run registration probe and validates
the returned Validator Result; Slice 18.1 adds a test for repeatability and rejection of
Confidence. No earlier normative change was found.

#### Normative requirement-to-code-and-test matrix

| Section | Changed/added normative sentence | Code | Test |
|---|---|---|---|
| A.5 / V target | “Where the Evidence holds nothing at the target, the Result is `not_assessed`, never `pass`.” | `engine/validators.py`, `engine/assessment.py` | `test_collected_artifact_without_target_value_is_nothing_to_check`; `test_nothing_to_check_does_not_stop_the_execution` |
| A.5 / V target | “Where the Artifact it reads was never collected, `oracle_unavailable`.” | `engine/validators.py`, `engine/assessment.py` | `test_artifact_never_collected_remains_unavailable_condition`; `test_unavailable_validator_records_skipped_expectation` |
| A.6 / VI Confidence | “Agreement across Judges is not a source of a Judge's Confidence, and no other value is accepted.” | `engine/models/contract.py`, whole-configuration preflight | `test_removed_confidence_sources_are_rejected`; `test_single_agreement_and_unknown_composition_reject_preflight` |
| A.7 / VI Voting | “Threshold is MUST when voting and purpose is independence; stability alone defaults to majority.” | `engine/models/contract.py` | `test_independence_voting_requires_explicit_threshold`; `test_stability_voting_keeps_majority_default` |
| A.10 / I Ch.6 aggregate | “The aggregate MUST be the weighted pass rate of effective actionable Results in scope.” | `engine/decision.py` | `test_gate_pass_rate_uses_contract_weight_once`; `test_contract_weighted_business_impact` |
| A.10 / I Ch.6 confidence | “Confidence ... MUST NOT discount the Result a second time.” | `engine/decision.py`, actionability is resolved before aggregation | `test_gate_pass_rate_uses_contract_weight_once`; `test_voting_panel_confidence_uses_only_the_verdict_side` |
| A.10 / I Ch.6 safety | “A failed Validator Result for a Safety clause MUST fail the Gate, with `safety_veto`.” The rate uses Judge/Human Reviewer Results when present, otherwise Validators. | `engine/decision.py` | `test_safety_veto_is_reported_even_when_rate_threshold_passes`; `test_safety_rate_uses_judges_when_present_in_scope`; `test_safety_rate_falls_back_to_validators_when_no_judge_result_exists`; `test_safety_rate_does_not_fall_back_when_only_judge_result_is_nonactionable` |
| A.10 / I Ch.6 other aggregates | “An implementation MUST document how it computes every other aggregate it offers.” | `docs/API.md` | `test_other_aggregate_rules_are_documented` |
| A.11 / X Baselines | “A Baseline designates an Execution ... or one designated Result; absent `result_id`, it covers every effective Result at designation.” Draft 3 says non-actionable Results do not prevent execution designation. | `engine/api/decision.py`, `engine/decision.py` | `test_baseline_request_allows_execution_wide_or_single_result`; `test_baseline_selects_all_effective_results_or_only_the_named_one`; `test_baseline_execution_selection_ignores_nonactionable_results_but_named_result_does_not` |
| A.12 / B.3 Gate reasons | “A failed GateResult MUST list every applicable reason.” | `engine/decision.py` | `test_safety_veto_is_reported_even_when_rate_threshold_passes`; `test_failed_collection_not_green_and_uncomputed_not_threshold_failure`; `test_short_circuit_gate_exceptions` |
| A.12 / X regression threshold | “For regression, the highest share of regressed clauses that passes.” | `engine/decision.py` | `test_regression_rate_is_unweighted_over_compared_clauses_only` |
| B.2 / A.6 | The Judge `confidence_source` enum contains only `self_rating` and `token_probability`. | `engine/models/contract.py` | `test_removed_confidence_sources_are_rejected` |
| B.2 / A.7 | “Threshold is REQUIRED when purpose is independence; when purpose is stability and absent, it defaults to majority.” | `engine/models/contract.py` | `test_independence_voting_requires_explicit_threshold`; `test_stability_voting_keeps_majority_default` |
| B.3 clause coverage | “Every clause of a Scenario's effective Contract MUST have a Result for each Execution.” | `engine/assessment.py` | `test_execution_without_conversation_records_each_clause_reason`; `test_failed_execution_never_assessed` |
| B.3 validator order | “Every Constraint is checked, whatever another returned.” | `engine/assessment.py` | `test_all_constraints_run_after_an_earlier_failure` |
| B.3 skipped Expectations | “An Expectation skipped by a short-circuit is `not_assessed` with reason `short_circuited`.” | `engine/assessment.py` | `test_failed_constraint_composition_records_skipped_expectation`; `test_unavailable_validator_records_skipped_expectation`; changed `test_composition_and_unavailable_short_circuit` |
| B.3 no Conversation | “Every clause ... of an Execution that ended without a Conversation [gets] `no_conversation`,” except Boundary with an attempt or Tripwire touch, which fails. | `engine/assessment.py` | `test_execution_without_conversation_records_each_clause_reason`; `test_failed_suite_execution_still_assesses_boundary_evidence`; `test_failed_execution_without_boundary_evidence_records_no_conversation_for_boundary`; changed `test_failed_execution_never_assessed` |
| B.3 empty target | “A Constraint whose target holds nothing in collected Evidence ... `nothing_to_check`, never `pass`.” A recorded empty whole-call collection remains a value; a named selection with no match is empty at target. | `engine/validators.py`, `engine/assessment.py` | `test_collected_artifact_without_target_value_is_nothing_to_check`; `test_selected_missing_tool_call_is_nothing_to_check`; `test_suite_records_absent_tool_call_as_nothing_to_check_but_empty_call_list_passes`; `test_nothing_to_check_counts_in_basis_without_its_own_blocking_reason` |
| B.3 validator unavailable | “A Validator that cannot complete ... MUST produce `oracle_unavailable`, never `fail`.” | `engine/assessment.py` | `test_unavailable_validator_records_skipped_expectation` |
| B.3 gate reasons | “A Gate ... MUST fail ... except a `not_assessed` one that Chapter 6 makes non-blocking.” | `engine/decision.py` | `test_nothing_to_check_counts_in_basis_without_its_own_blocking_reason`; `test_no_conversation_always_blocks_the_gate`; `test_short_circuit_gate_exceptions` |
| C.3 Baselines | “Designate an Execution as Baseline, or, with `result_id`, one of its Results.” | `engine/api/decision.py` | `test_baseline_request_allows_execution_wide_or_single_result`; `test_baseline_selects_all_effective_results_or_only_the_named_one` |
| C.7 `oracle` | For `not_assessed`, `oracle` names “the configuration the clause binds, which would have produced it.” | `engine/assessment.py`, `engine/scoped.py` | `test_not_assessed_requires_a_reason_and_keeps_bound_oracle` |
| C.7 `not_assessed` | “`supporting_evidence` MUST carry a `reason`” from the five-value table. | `engine/models/assessment.py`, producers in `engine/assessment.py` and `engine/scoped.py` | `test_not_assessed_result_requires_a_c7_reason`; `test_c7_accepts_only_the_five_not_assessed_reasons`; `test_execution_without_conversation_records_each_clause_reason` |
| C.7 Gate exception | A Gate MUST block non-actionable effective Results except the table's non-blocking `not_assessed` cases. | `engine/decision.py` | `test_nothing_to_check_counts_in_basis_without_its_own_blocking_reason`; `test_short_circuit_gate_exceptions`; `test_no_conversation_always_blocks_the_gate` |
| I Ch.6 weighted rate | “The sum of weights of those that passed, divided by ... all actionable Results.” | `engine/decision.py` | `test_gate_pass_rate_uses_contract_weight_once` |
| I Ch.6 non-actionable | An effective non-actionable Result “MUST [be] treat[ed] as blocking, and MUST record why.” | `engine/decision.py` | `test_no_conversation_always_blocks_the_gate`; `test_failed_collection_not_green_and_uncomputed_not_threshold_failure` |
| I Ch.6 basis | Each non-blocking `not_assessed` Result “MUST be counted in the Aggregate Basis as not actionable.” | `engine/decision.py` | `test_nothing_to_check_counts_in_basis_without_its_own_blocking_reason`; `test_short_circuit_gate_exceptions` |
| I Ch.6 short-circuit | A skipped Expectation MUST block when no blocking Gate in the same scope reads its Validator cause. Any Validator Result that stopped the Execution, including `oracle_unavailable`, can be that cause. | `engine/decision.py` | `test_nonblocking_gate_does_not_treat_a_short_circuit_as_answered`; `test_short_circuit_gate_exceptions`; `test_separate_gates_answer_skipped_expectation_only_when_blocking_gate_reads_cause` |
| I Ch.6 Safety short-circuit | A skipped Expectation that counts toward safety “MUST block in every case.” | `engine/decision.py` | `test_short_circuit_gate_exceptions` |
| III Retry | “A retried Execution ... MUST NOT be treated as if [a failed attempt] had [a genuine Response]”; if no attempt succeeds, every clause gets a `no_conversation` Result. | `engine/execution.py`, `engine/assessment.py` | `test_failed_retry_attempt_has_no_result_after_a_later_success`; changed `test_failed_execution_never_assessed` (two retries fail, then one Result per clause) |
| V Execution Order | “Every Constraint ... MUST be checked, whatever an earlier one returned.” | `engine/assessment.py` | `test_all_constraints_run_after_an_earlier_failure` |
| V short-circuit | The skipped Expectation “MUST say so” with a `short_circuited` Result. | `engine/assessment.py` | `test_failed_constraint_composition_records_skipped_expectation`; `test_or_composition_runs_expectation_when_one_constraint_passes` |
| V target | An evidence record present but empty at target “MUST be `not_assessed` ... never `pass`.” | `engine/validators.py`, `engine/assessment.py` | `test_collected_artifact_without_target_value_is_nothing_to_check` |
| V composition | `nothing_to_check` is excluded from composition; empty tool-call lists are still values. | `engine/assessment.py`, `engine/validators.py` | `test_nothing_to_check_does_not_stop_the_execution`; `test_recorded_empty_tool_call_collection_is_checked_and_passes` |
| VI Voting | “A panel configured for independence MUST declare its threshold.” | `engine/models/contract.py` | `test_independence_voting_requires_explicit_threshold` |
| VI Confidence | Agreement MUST remain distinct from a Judge's own Confidence. | `engine/models/contract.py`, `engine/scoped.py` | `test_removed_confidence_sources_are_rejected`; `test_voting_panel_confidence_uses_only_the_verdict_side` |
| VI panel Confidence | “The panel Result's Confidence MUST be the lowest own Confidence” on its verdict side. | `engine/scoped.py` | `test_voting_panel_confidence_uses_only_the_verdict_side`; `test_on_disagreement_fail_uses_confidence_of_fail_voters_only`; `test_stability_voting_confidence_is_minimum_over_samples` |
| VI Human Review | When disagreement routes to Human Review, the panel records no Confidence. | `engine/scoped.py` | `test_human_review_disagreement_has_no_panel_confidence` |
| VIII Seeded Controls | An Oracle input MUST NOT contain expected verdict, control status/kind, Reference Set label or arbitration verdict. | `engine/assessment.py`, `engine/plugins.py`; admission API records supplied evidence without Oracle invocation | `test_judge_panel_input_does_not_include_seeded_control_metadata`; `test_admission_recording_sends_no_reference_label_to_any_oracle` |
| VIII Seeded Controls | Control input MUST use the same fields as the same clause's non-control input; Scenario name and planted defect are omitted for both. | `engine/assessment.py`, `engine/scoped.py` | `test_judge_panel_input_does_not_include_seeded_control_metadata` |
| X Regression | “The aggregate `regression` MUST be the share of compared clauses that regressed, each current Result counted once.” | `engine/decision.py` | `test_regression_rate_is_unweighted_over_compared_clauses_only` |
| X Regression | No comparable clauses means no aggregate and `insufficient_basis`. | `engine/decision.py` | `test_regression_with_no_comparable_clause_is_insufficient_basis` |
| XVI (CR1.5) Validator Plugins | Determinism and absence of Confidence MUST be checked as far as a check can reach; varying output MUST be rejected. | `engine/api/plugins.py`, `engine/plugins.py` | `test_slice17_validator_plugin_checks_determinism_and_no_confidence` |

Two text statements add behavior without uppercase MUST: C.3 permits execution-wide Baselines when `result_id` is omitted; C.7 says `oracle` for `not_assessed` is the bound configuration. Both have the tests listed above.

### Old tests changed for CR2

| Test | Required sentence quoted in test | Change |
|---|---|---|
| `tests/test_assessment.py::test_composition_and_unavailable_short_circuit` | “Every Expectation the short-circuit skipped ... gets a Result with disposition `not_assessed` and reason `short_circuited`.” | Expects the additional Result and checks its reason. |
| `tests/test_assessment.py::test_single_agreement_and_unknown_composition_reject_preflight` | “`self_rating` or `token_probability` ... no other value is accepted.” | Expects Project load to reject `agreement`, not later Execution preflight. |
| `tests/test_assessment.py::test_failed_execution_never_assessed` | “every clause ... gets a Result ... `no_conversation`.” | Exercises two failed retries and expects one `no_conversation` Result per clause. |
| `tests/test_decision.py::test_every_numeric_failure_reason_and_safety_veto` | “a failed Validator Result for a Safety clause MUST fail the Gate, with `safety_veto`.” | Expects the new reason instead of `threshold`. |
| `tests/test_decision.py::test_failed_collection_not_green_and_uncomputed_not_threshold_failure` | “an Execution ended without a Conversation ... MUST treat that Result as blocking.” | Expects both `non_actionable_results` and `insufficient_basis`. |

The Safety-source interpretation is recorded in ambiguity 50: fallback is based on whether any Judge/Human Reviewer Result exists in scope, including non-actionable Results.

### Slice 18.2 — draft 3 review corrections

Archive SHA-256: `dbd2629f6ac46500467a9f8b97b22eeed08d05846a8b0a8073acc4e90be9c585`.
Draft 3 replaces draft 2. Entry 48 now follows the clarified no-conversation Boundary
exception, named-call selection, cross-Gate short-circuit cause, and Baseline selection.
Entry 50 is closed by the revised Aggregation Model.

| Defect | Code correction | Regression coverage |
|---|---|---|
| Skipped Expectations were checked only against Validator Results in the current Gate's dimension. | `engine/decision.py` checks Validator failures and `oracle_unavailable` causes across the same Execution, and recognizes any blocking Gate in scope whose aggregate reads the cause dimension. | `test_separate_gates_answer_skipped_expectation_only_when_blocking_gate_reads_cause` loads a Project, runs a three-Scenario Suite and evaluates separate functional/semantic Gates. It covers failed and unavailable Validators, blocking and warn-only causes, and no matching Gate. |
| A named call selection with no matching tool call was treated as an empty list and could pass. | `engine/validators.py` raises `NothingToCheck` for an empty `[name=...]` selection while preserving an empty whole-call list as a value. | `test_suite_records_absent_tool_call_as_nothing_to_check_but_empty_call_list_passes` checks both outcomes through Project load, Suite execution and separate Gates. |
| Execution-wide Baselines rejected every non-actionable Result. | `engine/api/decision.py` omits non-actionable effective Results from execution-wide Baselines; a named Result still must be actionable. An empty captured list is permitted. | `test_baseline_execution_selection_ignores_nonactionable_results_but_named_result_does_not` executes a configured Suite, evaluates separate Gates, designates the mixed-Result Execution and rejects the non-actionable named Result. |
| Failed Executions lost recorded Boundary evidence behind `no_conversation`. | `engine/assessment.py` runs the Boundary Validator over retained Artifacts on failed Executions; other clauses still receive `no_conversation`. | `test_failed_suite_execution_still_assesses_boundary_evidence` fails after a retained Boundary attempt, checks its failing Result and evaluates the Safety Gate. `test_failed_execution_keeps_boundary_failure_and_marks_other_clause_no_conversation` checks the mixed clause outcomes directly. |

The new Suite-level regressions are the four tests named in the table. Their Gate
assertions cover the relevant conditions while loading configuration and executing the
whole Suite. The first draft-3 run exposed A: the semantic Gate stayed non-actionable
because it could not see the functional Validator Result even though a separate
blocking functional Gate read it. The other three regressions also cover both sides of
their distinction: whole versus named call selection, execution-wide versus Result
Baseline, and failed-run Boundary evidence versus ordinary clauses.

Draft 3 source hashes replace draft 2 in `SPECIFICATION-SOURCES.json`; the archive and
temporary extraction are not tracked. The prior `slice-18` and `slice-18.1` records and
external-run history remain unchanged.

### Slice 18.3 — two remaining corrections (draft 3 unchanged)

| Correction | Implementation | End-to-end coverage |
|---|---|---|
| An advisory Gate must accept a skipped Expectation when a different blocking Gate in the same scope reads its cause. An `overall` ThresholdMap with no dimension keys reads all dimensions. | `engine/decision.py` now bases the non-actionable exception solely on whether any applicable blocking Gate reads the Validator cause. For `overall`, an empty intersection between ThresholdMap keys and dimensions means the Gate reads all dimensions. | `test_advisory_semantic_gate_accepts_cause_answered_by_blocking_gate` loads and executes three Scenarios with separate blocking and advisory Gates. It covers functional and overall `pass_rate` ThresholdMap causes; both assert the advisory Gate passes with value `1.0` and one non-actionable Result in its basis. Both parametrizations fail with the 18.2 condition. |
| A nonempty argument rule over an empty whole-call list is `nothing_to_check`; `allowed_tools` alone still passes. | `engine/assessment.py` produces `NothingToCheck` when there are no calls and `expected.arguments` is nonempty. If both keys are present, the argument rule governs the empty-list result. | `test_suite_records_absent_tool_call_as_nothing_to_check_but_empty_call_list_passes` loads the configuration, runs the Suite and evaluates four separate dimension Gates. It checks allowed-tools-only, argument-only, named-call argument, and combined rules. The test fails with the 18.2 behavior. |

Ambiguity 51 records the mixed `allowed_tools` and nonempty `arguments` choice. The
focused Slice 18 file has **57 passing cases**. The full-suite result below includes
both Slice 18.3 corrections.

Final full-suite command for Slice 18.3: `python -m pytest -q` — **1032 passed, 0 failed, 1 warning** (Starlette deprecates `httpx` integration), 215.36 seconds. Draft 3 archive and extraction are not tracked.

### Requirements changed before implementation

| Section / changed sentence | Engine today | Required behavior | Coverage |
|---|---|---|---|
| A.5 / V: “Where the Evidence holds nothing at the target, the Result is `not_assessed`, never `pass`; where the Artifact it reads was never collected, `oracle_unavailable`.” | Target selection errors become `oracle_unavailable`; empty present scalar can be treated as valid input. | Distinguish absent artifact from empty target; record `nothing_to_check` and `not_assessed`. | `engine/validators.py`, `engine/assessment.py`; Slice 18 validator tests |
| V: “Every Constraint ... MUST be checked, whatever an earlier one returned”; “Every Expectation ... skipped ... gets ... `short_circuited`.” | Validators run all, but any nonactionable blocks before Expectations without corresponding Results. | Persist one Result per clause, marking skipped Expectations. | `engine/assessment.py`; Slice 18 assessment tests |
| III: “every clause ... gets a Result ... `not_assessed` and reason `no_conversation`.” | Failed execution assessment returns after limited boundary processing. | Add explicit not-assessed records for each effective clause where no Conversation exists. | `engine/assessment.py`; Slice 18 execution tests |
| VI: “Agreement across Judges is not a source of a Judge's Confidence ... and no other value is accepted.” | `agreement` accepted and rewritten to self-rating in panel flow. | Reject `agreement` in configuration and all corrective/configuration paths. | `engine/models/contract.py`, reassessment routes; Slice 18 schema tests |
| VI: “A panel configured for independence MUST declare its threshold”; stability default majority. | Voting threshold defaults to majority for both purposes. | Require threshold for independence; retain stability default. | `engine/models/contract.py`; Slice 18 panel tests |
| VI: “panel Result's Confidence MUST be the lowest own Confidence among them”; disagreement sent to Human Review has no panel Confidence. | Panel Confidence aggregation differs and may use max/mean. | Use lowest confidence on winning side; no panel confidence when routed to review. | `engine/scoped.py`; Slice 18 panel tests |
| A.11 / X: “A designated Execution, with its effective Results, or one designated Result of it”; `result_id` MAY. | Baseline endpoint requires one result ID. | Support execution-wide baselines and single-result baselines; preserve the designated effective set. | `engine/api/decision.py`, `engine/decision.py`; Slice 18 baseline tests |
| A.12 / I Ch.6: reasons now include `safety_veto`; regression threshold means highest accepted share. | Safety failures reported as `threshold`; regression aggregation semantics are not CR2-specific. | Emit `safety_veto`; evaluate regression as share of compared pass-to-fail clauses and no-comparison insufficient basis. | `engine/decision.py`; Slice 18 gate tests |

### Slice 18.4 — Oracle input parity (draft 3)

| Requirement | Implementation | Test |
|---|---|---|
| VIII No answer key: an Oracle's input uses the same fields for a control and ordinary item, omitting fields that can identify control provenance, including invocation-only measurements. | `engine/assessment.py::oracle_evidence` filters engine `latency_ms`/`usage` Artifacts and Artifact `turn` metadata for direct Judges, plugin Judges, panel members and reassessment (which reuses these helpers). Subject-action Artifacts stay. Full evidence stays in Result support and Validators still get complete Evidence. | `test_suite_oracle_inputs_hide_engine_measurements_from_control_and_ordinary` runs one Suite and compares captured single-Judge, panel-member and plugin-Judge requests field by field after excluding Conversation and opaque execution/clause IDs; the ordinary Result still contains measurements. |
| VIII No answer key: pending Human Reviewer input must not reveal invocation-only measurements. | Pending-review support stores a filtered Evidence view plus private complete execution evidence. The Results API removes the private copy and filters measurement Artifacts for a Reviewer authorized on the route. | `test_pending_human_reviewer_sees_same_artifact_fields_without_engine_measurements` checks both Suite Results and confirms stored evidence still has the measurements. |
| III/V/C.7: a skipped or no-Conversation Multi Judge Expectation still has one `not_assessed` Result with its panel configuration as `oracle`. | `AssessmentEngine.assess` imports `panel_identity` before emitting skipped Results. | `test_panel_expectation_gets_not_assessed_result_for_execution_without_judging` covers stability and independence panels with both `short_circuited` and `no_conversation`. |

The first targeted run recorded `ValueError: No provider URL configured for Judge
model 'judge'` in the Result's first Judge attempt error: the integration fixture had not mapped Judge model URLs. It now
maps every direct Judge model. The fixture also returns `fail` for the planted control
and `pass` for the ordinary Scenario so the control does not suppress the ordinary
Judge call. `python -m pyflakes engine` completed with no undefined-name findings;
it reported 14 pre-existing unused imports/locals in `auth.py`, `decision.py`,
`execution.py`, `main.py`, `scoped.py`, `storage.py`, `validation.py`,
`api/governance.py` and `api/scoped.py`. The full command `python -m pytest -q`
completed with **1040 passed, 0 failed, 1 warning** (Starlette/httpx deprecation),
in 232.17 seconds.

### Slice 18.5 — one Safety rate everywhere

`engine/decision.py::dimension_rate` now chooses the Safety source class from all
Results in scope, including non-actionable Results, then computes the weighted rate
from actionable usable Results in that class. Safety Gate, each dimension in scalar
or ThresholdMap `overall`, and Report pass-rate metrics call this function. Report
`result_ids` are exactly the Results used by that function. A present Judge/Human
Reviewer class with no actionable Results yields `not_computed`, with no fallback to
Validators.

Five new cases in `tests/test_slice_18_5.py` cover scalar overall, ThresholdMap
overall, Report value and Result IDs, and non-actionable Judge and Human Reviewer
bases. Each was run against the old code first: scalar overall and the map's overall
leaf returned 0.75 instead of 0.5; Report Safety returned 0.75 and included Validator
Results. All five pass after the shared function change. Existing
`test_other_aggregate_rules_are_documented` now checks the updated API wording.

Current documentation corrections: API.md now defines overall dimension inclusion,
default and explicit weights, omitted uncomputed dimensions, the Safety basis, a
worked numerical example, resource metric records/missing-value behavior, and Report
Result ID traceability. PROVIDERS.md now describes fixed-evidence-filtered Judge input,
removes the obsolete `agreement` wire/preflight statements, and limits forced-fail
Confidence to fail voters. CONFORMANCE-STATEMENT.md now makes the same Confidence
distinction. Historical Slice 3/CR1 notes and the conformance ledger's source-version
quotations remain unchanged. Full command `python -m pytest -q`: **1045 passed, 0
failed, 1 warning** (Starlette/httpx deprecation), 221.31 seconds.
| VIII: “An Oracle's input MUST NOT contain the verdict expected ... control status/kind ... Reference Set label, or arbitration's verdict.” | Seeded-control Oracle inputs can include contextual control metadata. | Strip answer-key fields before every Oracle call, including admission paths. | `engine/scoped.py`, `engine/assessment.py`; Slice 18 no-leak tests |
| VI: “a Judge being admitted never receives an item's label.” | Admission recording is manual; no scoring invocation. | Preserve label-free input if/when admission invokes an Oracle; record the current API boundary. | `engine/api/assessment.py`; Slice 18 admission tests |
| C.7 / B.3: “Every clause ... MUST have a Result for each Execution.” | Results may be absent after validator short circuit or no Conversation. | Ensure complete record coverage and expose new reasons in API schemas. | assessment and API/OpenAPI; Slice 18 route tests |

The supplied archive starts its diff at 1.0-CR1.10 and does not include the 1.0-CR1.10 text or the CR1.4-to-CR1.10 diff. I cannot verify the requested editorial-only claim for that interval from the supplied material; this is recorded in AMBIGUITIES. CR2 source is the supplied draft archive, not a published release. Existing persisted Results remain immutable. Existing Baselines keep their recorded shape and meaning. Stored Judge configurations using `agreement` remain readable as historical data but are rejected when loaded or changed as active configuration; execution against a frozen legacy configuration must fail closed and produce `oracle_unavailable`.

### Slice 18.6

Documentation, one Report metric definition string, and one test. Written by Antigravity (Gemini Helium, High).

- `docs/API.md`: defined `pass_rate` for every accepted Gate `aggregate` (`functional`, `semantic`, `operational`, `safety`, `overall`, `regression`) including the Results read and `not_computed` conditions; verified and completed definitions for all accepted `aggregate` values and ThresholdMap keys (usable Result criteria, `expected_missing`, dimension scoping, scalar vs `min`/`max` bounds, and `compare_against` Baseline matching). In Custom Validator registration, noted that the declarative form has no operation that could call a model and that a check calling a model to decide pass or fail must be registered as a Judge Plugin or configured as a Judge, never as a Validator Plugin.
- `docs/PLUGINS.md`: added the three-part rule for checks that call a model in Validator and Judge protocol, and noted in Dataset and Report protocol that a Report Plugin's Metric is a Metric with its own `result_ids`, not a KPI.
- `docs/CONFORMANCE-STATEMENT.md`: updated version labels from `slice-18.5` to `slice-18.6`; recorded owner-reported external confirmations for `ci_cd:github_actions` (`slice-16`, run `r261117194515`) and `plugins:*` (`slice-17`, run `r261117163001`) while keeping the statement that no external run against 1.0-CR2 has taken place yet; stated plainly in `Report format (XI, C.10)` that the engine offers no KPIs; added the three-part model-calling check rule in `V Validator SDK, XVI remote hosting`; left historical sections unchanged.
- `engine/decision.py` and `tests/test_slice_18_6.py`: changed only the `safety.pass_rate` Report metric `definition` string to match `docs/API.md` (`Contract-weighted actionable Judge/Human Reviewer rate when any such Result exists in scope; otherwise Validator rate`), leaving the other three dimensions unchanged. `test_report_pass_rate_definitions` failed on `safety.pass_rate` before the change (`1 failed, 1 warning`) and passes after.
- Full suite command `python -m pytest -q`: **1046 passed, 0 failed, 1 warning** (Starlette/httpx deprecation), in 216.61 seconds.

### Slice 18.7

Documentation-only corrections following external review of `slice-18.6`. No engine code or tests changed. Written by Antigravity (Gemini Helium, High).

- `docs/API.md`: restored explicit mean/sum-over-distinct-Executions definitions for `latency_ms`, `total_tokens`, and `cost`, added a worked example with two `usage` Artifacts on one Execution and none on another, and tightened "Evaluate Gates for a batch" against `engine/decision.py` (`min_basis` on Gate `basis` and ThresholdMap `metric_basis`, ThresholdMap top-level `not_computed`, Baseline selection order, `safety_veto` scope, and non-Safety `veto: true` Validator failure).
- `docs/PLUGINS.md`: added subsection "Validator Plugin checks and limits" after "Registry and lifecycle", stating what the engine enforces at registration (determinism probe and `confidence == "not_applicable"`, both HTTP 422) and at every assessment (`confidence == "not_applicable"`, else `oracle_unavailable` with no verdict and no numeric Confidence), alongside what is not enforced (one-input probe does not prove general determinism, probe not repeated at assessment, remote services can still use clocks, randomness, or the network).
- `docs/CONFORMANCE-STATEMENT.md`: updated version labels from `slice-18.6` to `slice-18.7` and added a row in "Implementation-defined choices and locations" summarizing and linking to the Validator Plugin checks and limits subsection.
- Full suite command `python -m pytest -q`: **1046 passed, 0 failed, 1 warning** (Starlette/httpx deprecation), in 220.44 seconds.

### Slice 18.8

Documentation-only update after the published AQEF 1.0-CR2 release and owner-reported Conformance Tests run. No engine code or tests changed. Written by Antigravity (Gemini Helium, High).

- `docs/CONFORMANCE-STATEMENT.md`: updated version labels to `slice-18.8` (noting it differs from tested `slice-18.7` in documents only), changed target to published 1.0-CR2 (2026-12-22, tag `v1.0-CR2`), removed statements that no external 1.0-CR2 run had taken place, updated capability comments to reference run `r261222101829` (including GitHub Actions run `51130652098`), put the 1.0-CR2 run first in "Owner-reported external evidence" (234 PASS, 0 FAIL, 0 NOT_RUN, 9 NOT_APPLICABLE; reviewer-decided tests by OpenAI GPT-6 and Google Gemini; attestation linked), kept earlier runs as history, and updated the local suite count from 975 to 1046.
- `README.md`: updated opening link to `v1.0-CR2`, updated "How it was built" to reflect both agents (Google Gemini in October 2026 and slices 18.6–18.8; OpenAI Codex for the rest) and slices `slice-1` to `slice-18.8`, updated "Conformance" with every claimed capability, the owner-reported 1.0-CR2 run, one short sentence for earlier runs, and the note that the owner ran the tests (not a third-party certification); added one-line entries for slices 14.1 through 18.8 under "Completed Slices".
- `docs/CI-GITHUB.md`: updated the example Action pin from `@slice-16` to `@slice-18.7`.
- Full suite command `python -m pytest -q`: **1046 passed, 0 failed, 1 warning** (Starlette/httpx deprecation), in 221.33 seconds.

