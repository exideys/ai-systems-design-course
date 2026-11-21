# Laboratory 06: Knowledge Graphs and GraphRAG

## Identification

- Student name: Taranenko Serhii.
- Group: KH-1223B.
- Student ID: `exideys`.
- Windows account: `lstar`.
- Fork URL: https://github.com/exideys/ai-systems-design-course
- Personal branch: `lab06/exideys`
- Completion status: `complete`

The work was performed locally on 21 November 2026 with assistance from Codex. The branch was created from lab05/exideys. The report and screenshot directory were initialized before the first operation. Course materials and the CLI were obtained from upstream/main, revision 44bb65e. Previous laboratory work was preserved. No commits, pushes, or Teams submissions were performed. The final full commit hash and verification result will be recorded separately in verification-report.json.

The graph review and proposed judgments were prepared by an AI assistant; their origin is explicitly identified in reviewer and the rationales. This is not independent human evaluation. Personal review and measured review times are recorded in judgments.json; graph and transfer confirmations are recorded in student-confirmation.json. The student must capture the screenshots; no placeholder images were created.

## Objective

Establish a traceable transition from reviewed concepts and directed prerequisites to bounded graph paths, admitted source evidence, and actual model responses. Distinguish structural conformance from source support, discovery from context-budget admission, and evidence sufficiency from response quality. Compare two configurations on two exposed development cases, recording a decision only when the required evidence is complete.

## Procedure and Results

### Accepted Graph Preparation

prepare-graph-review was executed and the exact sources were inspected. M-1 was matched to C-RET; M-2, M-3, and M-5 to C-QUERY; M-4 to C-MODEL. Repeated mentions did not create duplicate concepts. M-6 in F-3 remained unresolved because "embedding" does not establish a unique concept identity.

P-1/P-2 were accepted based on the explicit statements in F-1/F-2. P-3 was rejected because F-1 does not support the reversed direction. P-4 was blocked by unresolved M-6. Structurally, P-1/P-2/P-3 conform, while P-4 has an unresolved endpoint. Schema conformance does not establish source support or a universally valid prerequisite.

student/lab06-collection/accepted.json and graph-preparation/graph.json contain three concepts, five mention associations, and two edges.

| Record | requires direction | Support | Qualification |
|---|---|---|---|
| R-1 | C-RET → C-QUERY | F-1, S-TEACH/v1, sentence 1 | In this teaching route |
| R-2 | C-QUERY → C-MODEL | F-2, S-TEACH/v1, sentence 2 | In this teaching route |

verify-graph reported: "Graph verification passed for 3 nodes and 2 edges; source support remains a human judgment." This provided the structural basis for continuing. No edges from P-3/P-4 were retained. The exact review and its origin are preserved in graph-preparation/review.json; personal student confirmation is recorded in student-confirmation.json.

![Accepted graph preparation](screenshots/01-reviewed-graph.png)

### Bounded Graph Queries

query-paths was executed with one-edge and two-edge limits, followed by inspect-direct-edge. paths-1.json contains C-RET → C-QUERY, R-1, F-1, and "depth limit: continuation not inspected". paths-2.json contains that path with status "extended" and C-RET → C-QUERY → C-MODEL with R-1/R-2, separate supports F-1/F-2, and both source qualifications. A two-edge path has three nodes; reaching the depth limit does not prove that no continuation exists.

In direct-edge.json, both endpoints are present, outgoing_edges contains only R-1 to C-QUERY, matching_edges is empty, and direct_edge_present=false. This establishes the absence of a stored direct edge in this graph. It does not establish the absence of a prerequisite in the entire domain; no transitive edge is added.

The Cypher MATCH pattern with -[:requires*1..2]-> follows one or two outgoing edges from C-RET. WHERE all(... single(...)) excludes repeated nodes within one path without globally removing other routes. RETURN preserves C-QUERY and the relation records. ORDER BY length(p), concept_ids specifies ordering rather than importance; *1..1 corresponds to the one-edge query. Cypher was interpreted as a template; no graph database was installed. All three JSON records agree with the graph, and the repeated verify-graph passed. Traversal is distinguished from logical inference.

![Bounded graph queries](screenshots/02-bounded-paths.png)

### Source Evidence Preparation

Paired preparation was performed for the main inputs and policy probes. The budget is 250 Unicode characters of complete fragment text: F-1 uses 105, F-2 uses 133, and F-3 uses 49.

| Input | Without expansion: admitted / remaining | With expansion: admitted / remaining |
|---|---|---|
| support-addition | F-1 / 145 | F-1, F-2 / 12 |
| budget-exclusion | F-1, F-3 / 96 | F-1, F-3 / 96; F-2 discovered but excluded |
| duplicate-only | F-1, F-2 / 12 | F-1, F-2 / 12; nothing added |
| unresolved-target | F-2 / 117 | F-2 / 117; unresolved lookup, no paths |

For the main inputs, lookup through accepted associations of the original candidates uniquely identifies C-RET. Expansion retains C-RET/C-QUERY/C-MODEL and two paths outside the model request. In budget-exclusion, F-2 cannot fit in the remaining 96 characters. In duplicate-only, repeated fragment IDs are deduplicated. For unresolved-target, finding C-RET elsewhere does not replace the missing association from F-2; the original candidate is preserved without new entity resolution. An unresolved lookup is not itself a refusal.

Each bounded_model_request contains exactly task instruction, supplied source evidence, and output contract. The instruction and contract are identical within each pair. Context contains only admitted complete texts with provenance; paths, excluded fragments, references, relevance rationales, hidden answers, and rubrics remain outside the request. Provenance resolution precedes budget admission. Both verify-evidence checks passed, each covering two inputs and four requests. The files are evidence-preparation/evidence-preparation.json and policy-probes.json. These checks do not establish response quality.

![Source evidence preparation](screenshots/03-evidence-preparation.png)

### Observed Operation Outputs

generation/protocol.json was frozen before generation: AGY gemini-3.8-flash-low, provider defaults, a shared JSON schema, budget 250, one attempt per position, and useG1Credits=false. Four calls were performed sequentially. Complete stdout/stderr, provider envelopes, attempt.json, outcome.json, and run-metadata.json were preserved without retries or imports.

| Case | Configuration | Actual output | Question time, s | total_tokens |
|---|---|---|---:|---:|
| EC-06-1-v1 | without graph expansion | Explanation: one connection, F-1; second prerequisite missing | 14.640 | 16677 |
| EC-06-1-v1 | with graph expansion | Explanation: two connections, F-1/F-2 | 64.953 | 42555 |
| EC-06-2-v1 | without graph expansion | Explanation: two connections, F-1/F-2 | 8.109 | 14620 |
| EC-06-2-v1 | with graph expansion | Explanation: two connections, F-1/F-2 | 8.484 | 14622 |

The first response is not a refusal: the model reproduced only F-1 despite the two-edge scope. That incomplete explanation was preserved. The other responses reproduce both prerequisite statements and their qualification. No output was replaced with the teaching prediction.

verify-generation returned observed_outputs=4, structural_issues=[], semantic_judgment=not performed, and configuration_decision=not authorized. Citation structure does not establish completeness. Question time was measured over the live path from validation through result persistence, excluding graph construction and human review. Tokens come from usage.total_tokens rather than character counts. No execution failures or offline recovery occurred; internal AGY turns are preserved in the envelopes.

![Observed operation outputs](screenshots/04-observed-outcomes.png)

### Independent Judgments and Bounded Decision

The student personally reviewed the judgments drafted by Codex. Each complete review was timed interactively, excluding model waiting time. Citation support was assessed separately from evidence sufficiency.

**without graph expansion:** 1/2; rate=0.5; awaiting review=0; total tokens=31297. Conditions: `{"minimum_rubric_pass_rate": false, "blocking_failures": true, "question_time": true, "human_review_effort": true, "token_usage": true}`.

**with graph expansion:** 2/2; rate=1.0; awaiting review=0; total tokens=57177. Conditions: `{"minimum_rubric_pass_rate": true, "blocking_failures": true, "question_time": true, "human_review_effort": true, "token_usage": true}`.

EC-06-1-v1, without graph expansion: fail; review 0.5554 min; question time 14.640 s.

EC-06-1-v1, with graph expansion: pass; review 2.2541 min; question time 64.953 s.

EC-06-2-v1, without graph expansion: pass; review 3.2818 min; question time 8.109 s.

EC-06-2-v1, with graph expansion: pass; review 0.0785 min; question time 8.484 s.

Complete: true. Recorded decision: **adopt with graph expansion**.

For EC-06-1-v1, the baseline returned an incomplete explanation rather than a refusal and received fail. Expansion added F-2. For EC-06-2-v1, both requests and explanations are identical. Actual outputs were preserved rather than replaced by the teaching prediction.

Expansion increased coverage only for support-addition; duplicate-only did not change the context, and budget-exclusion did not admit F-2. Graph construction, entity resolution review, human inspection, and maintenance have separate costs; their durations were not measured or included in question_time. The conclusion is limited to these two exposed development cases.

Evidence: `judgments.json`, `comparison.json` and `decision.json`.

![Independent Judgments and Bounded Decision](screenshots/05-comparison-decision.png)

### Transfer of One Connection

The other domain is calculus. Synthetic source S-CALCULUS-SYNTH/v1, location sentence 1, fragment F-CALC-1:

> In this calculus teaching route, understanding the chain rule requires understanding function composition.

C-CHAIN: primary label chain rule, type Concept, mention 51–61. C-COMPOSE: primary label function composition, type Concept, mention 85–105. Character positions are zero-based with an exclusive end; both spans reproduce the exact phrases.

Proposal: C-CHAIN --requires--> C-COMPOSE, dependent → prerequisite; qualification In this calculus teaching route; support F-CALC-1.

Structural check: distinct Concept endpoints, exact spans, the allowed requires type, and complete provenance conform to the schema. Separate AI-assisted semantic judgment: the text explicitly supports that direction within the specified route. The proposed decision is accept; no universal pedagogical necessity is established. The student confirmed this rationale in student-confirmation.json.

The record is preserved in transfer-review.json. The teaching collection is unchanged; no new model cohort or second comparison was introduced.

![Transfer of one connection](screenshots/06-transfer-review.png)

### Final Verification

The domain checks for the graph, evidence, and generations passed. The UTF-8 public test run is preserved in public-tests.log: 88 passed and 17 failed subtests. Sixteen failures concern Windows symlink privileges (WinError 1314); one concerns synthetic incoherent-time behavior with a zero-duration stub runner on Windows. Course tests and generation behavior were not altered to conceal these failures. A compatible run excluding the four affected methods produced **84 passed, 4 deselected, 78 subtests passed**, recorded in public-tests-compatible.log.

English report headings and identity labels are supported by the report checker alongside the original Ukrainian format. Evidence, screenshot, branch, and commit checks remain applicable.

validate-report requires actual screenshots 01–06. After saving them and completing evaluation, the student runs lab06_review.py finalize, inspects the report, creates a local commit, and runs lab06 verify with the exact 40-character HEAD. The result is written to verification-report.json, followed by screenshot 07. Successful binding to that future commit is not currently claimed.

After the final commit, only verification-report.json, the final screenshot, and submission/REPORT.md may be added; committed evidence must not be edited. prepare-report creates a self-contained Teams copy with the actual screenshots.

![Final verification](screenshots/07-final-verification.png)

### Stopping Boundary

Not applicable to the domain workflow after personal review and the first six screenshots. The student completes commit-bound verification and the seventh screenshot as part of the submission procedure.

## Conclusions

A graph with three concepts and two connections was built and verified. Bounded queries, paired evidence preparation, and four live generations were completed. Human judgments and measured review times were recorded; the decision **adopt with graph expansion** applies only to these two exposed development cases. Transferring one synthetic connection does not modify the collection. Deployment approval and held-out generalization are not established.
