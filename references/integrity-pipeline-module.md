# Enforced Integrity Pipeline

`scripts/pipeline_gate.py` is the canonical state machine. Instructions cannot waive a deterministic mandatory gate.

| Stage | Required evidence | Transition rule |
|---|---|---|
| `intake` | RQ, scope, eligibility | Strategic frame recorded |
| `research` | Search, inventory, literature matrix | Source boundary explicit |
| `claim_audit` | Candidate crosswalk rows | Claims typed and stable IDs assigned |
| `crosswalk` | Evidence, locator, caveat and status | Important claims dispositioned |
| `graph` | Graph plus provenance JSON report | Mandatory approval; no missing provenance |
| `writing` | Separate draft built from allowed claims | Unsupported claims excluded/weakened |
| `review` | Multi-reviewer manifest and issue reports | P0/P1 disposition plan exists |
| `revision` | Re-review report and comparison | Responses verified against changes |
| `final_integrity` | Citation identity/status, Claim Integrity v2, Claim Provenance v3, faithfulness and approval reports | Mandatory approval; terminal findings closed/caveated and statement-to-source traceability complete |
| `visual_communication` | Abstract/visual provenance | Visible claims match final graph |
| `complete` | Submission manifest | Package immutable/versioned |

## Fail-Closed Rules

- A mandatory stage cannot advance without `--approval user` or a previously authorized delegated decision recorded with `--approval delegated`.
- Missing artifacts, empty directories and placeholder reports fail.
- API service errors are `unresolvable`, never `verified`.
- Cross-model review is optional and cannot replace deterministic checks.
- The state history is append-only in normal use; corrections require a decision-log entry.

## Final Integrity Bundle

At minimum retain graph provenance, citation existence/identity/status, Claim Integrity v2, Claim Provenance v3 when manuscript claims exist, claim faithfulness, experiment lock/verification when applicable, figure/table fidelity when applicable, reviewer issue disposition, final approval and tool-run log.
