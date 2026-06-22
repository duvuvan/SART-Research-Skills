# SART Research Skills — Logic Errors Analysis Report

**Generated**: 2026-06-18  
**Repository**: SART-Research-Skills v1.0.0  
**Total Documentation Files**: 204 markdown files  
**Errors Found**: 8 logic errors across 3 severity levels

> NOTE: This report documents the pre-release audit findings for the original v1.0.0 snapshot. Subsequent repository updates have addressed the main `academic-pipeline` / `sart-research-graph` integration gaps in `README.md`, `academic-pipeline/SKILL.md`, and `academic-pipeline/references/pipeline_state_machine.md`.


This repository contains **8 logic errors** with significant impact on usability and correctness:
- **2 CRITICAL** errors affecting the pipeline architecture
- **3 HIGH** priority errors affecting functionality
- **3 MEDIUM** priority errors affecting documentation clarity

**Root Cause**: sart-research-graph was integrated late in development (2026-06-10) after academic-pipeline was locked (2026-06-08), resulting in incomplete integration across the orchestrator.

---

## CRITICAL ERRORS

### ❌ Error #1: STAGE NUMBERING INCONSISTENCY

**Severity**: 🔴 CRITICAL  
**Location**: README.md (lines 39-64) vs academic-pipeline/SKILL.md (lines 99-130)

**The Problem**:
The README and academic-pipeline use completely incompatible stage numbering schemes.

**README.md Pipeline**:
```
[Stage 0]   sart-research-graph  ── Intake
[Stage 1]   deep-research        ── Literature
[Stage 1.5] sart-research-graph  ── Claim extraction
[Stage 2]   academic-paper       ── Draft
[Stage 2.5] academic-pipeline    ── Integrity verification
[Stage 3]   academic-paper-reviewer ── Review
[Stage 4]   academic-paper       ── Revision
[Stage 4.5] academic-pipeline    ── Final integrity
[Stage 5]   academic-paper       ── Format
[Stage 13]  sart-research-graph  ── Scientific anti-slop
```

**academic-pipeline/SKILL.md Pipeline**:
```
Stage 1   → RESEARCH
Stage 2   → WRITE
Stage 2.5 → INTEGRITY
Stage 3   → REVIEW
Stage 4   → REVISE
Stage 3'  → RE-REVIEW
Stage 4'  → RE-REVISE
Stage 4.5 → FINAL INTEGRITY
Stage 5   → FINALIZE
Stage 6   → PROCESS SUMMARY
```

**Why It's Wrong**:
- README shows stages: 0, 1, 1.5, 2, 2.5, 3, 4, 4.5, 5, **13** (jumps to 13!)
- academic-pipeline shows stages: 1, 2, 2.5, 3, 4, 3', 4', 4.5, 5, 6
- These are fundamentally different numbering schemes
- Users following README will be confused by academic-pipeline's stage numbers

**Impact**:
- Documentation is self-contradictory
- Users cannot map README stages to academic-pipeline stages
- API consumers cannot reliably reference stages

---

### ❌ Error #2: SART-RESEARCH-GRAPH NOT INTEGRATED INTO PIPELINE ORCHESTRATOR

**Severity**: 🔴 CRITICAL  
**Location**: academic-pipeline/SKILL.md (lines 99-130)

**The Problem**:
The academic-pipeline documentation claims to be the "full orchestrator" but completely omits sart-research-graph from the 10 pipeline stages table.

**What's Missing**:

The README explicitly shows sart-research-graph at:
- **Stage 0**: Intake (before research begins)
- **Stage 1.5**: Claim extraction (after research)
- **Stage 13**: Scientific anti-slop (after formatting)

But academic-pipeline/SKILL.md **Stage Table** has NO mention of sart-research-graph:

```markdown
| Stage | Name | Skill / Agent Called |
|-------|------|---------------------|
| 1 | RESEARCH | deep-research |
| 2 | WRITE | academic-paper |
| 2.5 | INTEGRITY | integrity_verification_agent |
| 3 | REVIEW | academic-paper-reviewer |
| ... | ... | ... |
```

**Why It's Wrong**:
- The README is the official documentation showing sart-research-graph as a core component
- The academic-pipeline orchestrator is supposed to coordinate all skills
- The orchestrator doesn't account for the 3 sart-research-graph touch-points
- This creates ambiguity about whether these stages are optional, mandatory, or auto-triggered

**Critical Questions Left Unanswered**:
1. Is Stage 0 (sart-research-graph intake) optional or mandatory?
2. Does Stage 1.5 (claim extraction) auto-trigger after Stage 1, or is it user-initiated?
3. Is Stage 13 (anti-slop) required before publication, or informational only?
4. What's the routing logic from deep-research → sart-research-graph?
5. What's the routing logic from academic-paper → sart-research-graph?

**Impact**:
- Users cannot understand the complete workflow from the orchestrator
- Implementers cannot code the full pipeline without reverse-engineering from the README
- The "full orchestrator" is incomplete by its own definition

---

## HIGH PRIORITY ERRORS

### ⚠️ Error #3: SART-RESEARCH-GRAPH MISSING FROM DEPENDENCIES

**Severity**: 🟠 HIGH  
**Location**: academic-pipeline/SKILL.md (line 7)

**The Problem**:

```yaml
# Current (WRONG)
depends_on: "deep-research, academic-paper, academic-paper-reviewer"

# Should be
depends_on: "deep-research, academic-paper, academic-paper-reviewer, sart-research-graph (optional)"
```

**Why It's Wrong**:
- The README explicitly lists sart-research-graph as one of the "Five Skills"
- The README pipeline shows sart-research-graph at 3 stages (0, 1.5, 13)
- The orchestrator cannot function without acknowledging this dependency
- The dependency list is objectively incomplete

**Evidence**:
- sart-research-graph/SKILL.md metadata says it "Integrates with... academic-pipeline"
- README.md line 39 lists sart-research-graph as a core skill
- README.md lines 46-64 show sart-research-graph in the official pipeline

**Impact**:
- Tool configuration systems (package managers, skill loaders) cannot resolve dependencies correctly
- API contract is broken
- Version tracking becomes unreliable

---

### ⚠️ Error #4: NO DOCUMENTED TRANSITIONS FOR SART-RESEARCH-GRAPH

**Severity**: 🟠 HIGH  
**Location**: academic-pipeline/references/pipeline_state_machine.md

**The Problem**:
The pipeline state machine defines all legal transitions between stages, but makes NO mention of when/how to invoke sart-research-graph.

**Current State Machine** (incomplete):
```
Stage 1 RESEARCH        → checkpoint → Stage 2
Stage 2 WRITE           → checkpoint → Stage 2.5
Stage 2.5 INTEGRITY     → PASS → Stage 3 / FAIL → retry
Stage 3 REVIEW          → Decision → Stage 3'|4|end
... (no sart-research-graph transitions defined)
```

**Missing Transitions**:
1. How does user get from initialization to Stage 0 (sart-research-graph intake)?
2. After Stage 1 (deep-research), is there a mandatory transition to Stage 1.5 (sart-research-graph)?
3. Before Stage 5 (finalize), is there a transition to Stage 13 (sart-research-graph anti-slop)?
4. Are these optional or mandatory checkpoints?
5. Can users skip them?

**Why It's Wrong**:
- The state machine is supposed to be complete per its documentation
- It doesn't define all legal states for a complete pipeline
- Users following the state machine will miss required steps

**Impact**:
- Pipeline state tracking is incomplete
- Error handling cannot cover sart-research-graph stages
- Orchestrator implementation is impossible without ad-hoc modifications

---

### ⚠️ Error #5: AGENT BUCKET CLASSIFICATION INCOMPLETE (academic-paper)

**Severity**: 🟠 HIGH  
**Location**: academic-paper/SKILL.md (lines 153-155)

**The Problem**:
The academic-paper skill has 12 agents but only classifies 9 of them into bucket categories. 3 agents are completely unclassified.

**Classified Agents** (Accounted For):
- **Bucket A** (7 agents): literature_strategist, structure_architect, draft_writer, citation_compliance, abstract_bilingual, peer_reviewer, formatter
- **Bucket B** (2 agents): argument_builder, visualization
- **Total**: 9 agents

**UNCLASSIFIED Agents** (Not Accounted For):
1. `intake_agent`
2. `socratic_mentor_agent`
3. `revision_coach_agent`

**Why It's Wrong**:
The documentation explicitly states:
```markdown
The 7 Bucket A agents in academic-paper are: [list]
Multi-phase agents (Bucket B: `argument_builder` P3+Plan, `visualization` P4+P7)
```

But there are 12 agents total! No mention of Buckets C/D or any classification for the remaining 3.

**Comparison (Correct)**:
academic-paper-reviewer correctly classifies all 7 agents:
- Bucket A: 6 agents
- Bucket D: 1 meta-agent (field_analyst)
- ✓ **All 7 accounted for**

**Why It's Wrong**:
The phase-boundary enforcement rule (v3.9.2) depends on bucket classification:
```
Phase Boundary blocks on Bucket A agents + advisory verifier
```

Without classification for the 3 unclassified agents, the enforcement rule cannot be applied correctly.

**Impact**:
- Phase boundary enforcement is incomplete
- Mode B (phase-by-phase invocation) may have undefined behavior for these agents
- Logical conflicts possible during cross-session resume scenarios

---

## MEDIUM PRIORITY ERRORS

### ⚠️ Error #6: STATE MACHINE DOESN'T ACCOUNT FOR SART-RESEARCH-GRAPH

**Severity**: 🟡 MEDIUM  
**Location**: academic-pipeline/references/pipeline_state_machine.md

**The Problem**:
The state machine completely omits the possibility of sart-research-graph stages, despite the README showing them as part of the pipeline.

**Current State Matrix** (incomplete):
- Defines material dependencies for: RQ Brief, Bibliography, Synthesis, Paper Draft, etc.
- NO mention of sart-research-graph materials: Intake Records, Claim Extractions, Citation Graphs, Provenance Reports

**Missing Material Definitions**:
- What materials does sart-research-graph Stage 0 (Intake) produce?
- What materials does it expect from Stage 1 (deep-research)?
- What materials does it produce at Stage 1.5 (Claim extraction)?
- What materials does Stage 13 (anti-slop) consume and produce?

**Why It's Wrong**:
Users following the state machine to implement the orchestrator will miss sart-research-graph entirely.

**Impact**:
- Implementation of the pipeline will be incomplete
- Material handoff contracts are missing 3 stages' worth of definitions

---

### ⚠️ Error #7: "10-STAGE" CLAIM IS AMBIGUOUS

**Severity**: 🟡 MEDIUM  
**Location**: README.md (line 39) and academic-pipeline/SKILL.md (line 3)

**The Problem**:
Both claim "10 stages" but count differently.

**README Count**:
- Lists 10 items: Stage 0, 1, 1.5, 2, 2.5, 3, 4, 4.5, 5, 13
- Counts: 0, 1, 1.5, 2, 2.5, 3, 4, 4.5, 5, 13 = 10 items ✓

**academic-pipeline Count**:
- Lists 10 stages: 1, 2, 2.5, 3, 4, 3', 4', 4.5, 5, 6
- These are 10 numbered stages with decimals and primes ✓

**Why It's Ambiguous**:
- Are they the same 10 stages or different 10 stages?
- README has Stage 0, 1.5, and 13 (not in academic-pipeline)
- academic-pipeline has 3', 4', 6 (not explicitly in README)
- **They are NOT the same 10 stages!**

**Impact**:
- Users cannot correlate the two "10 stages"
- Creates confusion about whether the pipeline is the same across documents

---

### ⚠️ Error #8: VERSION TIMELINE SUGGESTS HASTY INTEGRATION

**Severity**: 🟡 MEDIUM  
**Location**: Metadata timestamps across SKILL.md files

**The Problem**:

| Skill | Last Updated | Days Before Release |
|-------|--------------|-------------------|
| deep-research | 2026-05-18 | 23 days |
| academic-paper | 2026-06-01 | 9 days |
| academic-paper-reviewer | 2026-06-01 | 9 days |
| **academic-pipeline** | **2026-06-08** | **2 days** |
| **sart-research-graph** | **2026-06-10** | **0 days (release date)** |
| Repository v1.0.0 | 2026-06-10 | — |

**Why It's Wrong**:
- academic-pipeline was locked 2 days before release
- sart-research-graph was updated on the release date itself
- This suggests sart-research-graph was a last-minute addition
- academic-pipeline was never re-updated to integrate it properly

**Evidence of Rushed Integration**:
1. ✗ sart-research-graph missing from academic-pipeline dependencies
2. ✗ No sart-research-graph in pipeline stages table
3. ✗ No sart-research-graph in state machine
4. ✗ README has sart-research-graph but orchestrator doesn't
5. ✓ CHANGELOG documents sart-research-graph as an "Added" feature (indicating new addition)

**Impact**:
- Integration may be incomplete
- Further updates may be needed post-release
- Suggests the feature wasn't fully tested in the orchestrator context

---

## ROOT CAUSE ANALYSIS

### Timeline of Integration Issues

```
2026-05-18: deep-research finalized (23 days before release)
2026-06-01: academic-paper and academic-paper-reviewer finalized (9 days before release)
2026-06-08: academic-pipeline finalized (2 days before release)
           └─ At this point, only 4 skills existed
           └─ Dependencies: deep-research, academic-paper, academic-paper-reviewer
           └─ Stage table defined: Stages 1-6
           └─ State machine defined: No sart-research-graph

2026-06-10: sart-research-graph added (release date)
           └─ Metadata indicates it was updated TODAY
           └─ README updated to include sart-research-graph in "Five Skills"
           └─ README pipeline diagram updated with Stages 0, 1.5, 13
           └─ BUT academic-pipeline NOT re-updated
           └─ Dependencies NOT updated
           └─ Stage table NOT updated
           └─ State machine NOT updated

v1.0.0 Released 2026-06-10
```

### Why This Happened

1. **Late Addition**: sart-research-graph was added after the orchestrator was finalized
2. **Incomplete Handoff**: The orchestrator wasn't re-validated after adding the new skill
3. **README-Only Update**: The README was updated to show sart-research-graph, but the orchestrator (which should be the source of truth for the pipeline) was not
4. **No Cross-Validation**: Before release, no one checked that README.md and academic-pipeline/SKILL.md agree on the pipeline stages
5. **Missing Integration Testing**: The state machine wasn't tested to see if it handles all README stages

---

## AFFECTED FILES SUMMARY

| File | Errors | Priority |
|------|--------|----------|
| README.md | E1, E7 | CRITICAL |
| academic-pipeline/SKILL.md | E1, E2, E3 | CRITICAL |
| academic-paper/SKILL.md | E5 | HIGH |
| academic-pipeline/references/pipeline_state_machine.md | E2, E4, E6 | HIGH |
| sart-research-graph/SKILL.md | E2, E4, E7 | HIGH |
| All SKILL.md files | E8 (version timeline) | MEDIUM |

---

## RECOMMENDATIONS

### Immediate Actions (Before Next Release)

1. **Fix academic-pipeline/SKILL.md**:
   - Add sart-research-graph to `depends_on` metadata
   - Add sart-research-graph stages (0, 1.5, 13) to the Pipeline Stages table
   - Document Stage 0 → Stage 1 transitions
   - Document Stage 1 → Stage 1.5 transitions
   - Document Stage 5 → Stage 13 transitions

2. **Update academic-pipeline/references/pipeline_state_machine.md**:
   - Add sart-research-graph stages to state machine
   - Define all legal transitions involving sart-research-graph
   - Add sart-research-graph materials to Material Dependency Matrix

3. **Fix academic-paper/SKILL.md**:
   - Classify `intake_agent`, `socratic_mentor_agent`, `revision_coach_agent` into Buckets C/D
   - Document the complete bucket classification for all 12 agents

4. **Reconcile README and academic-pipeline**:
   - Either update README to use academic-pipeline stage numbers OR
   - Update academic-pipeline to use README stage numbers
   - Choose one consistent numbering scheme

### Medium-Term Fixes

1. Add cross-skill integration tests to CI/CD
2. Create a "stage mapping" document showing README ↔ academic-pipeline equivalencies
3. Add pre-release validation that all skills mentioned in README are documented in orchestrator
4. Document sart-research-graph integration points more explicitly (when/if/why to use)

### Long-Term Improvements

1. Create a unified pipeline definition (e.g., JSON schema) that is authoritative
2. Auto-generate README from schema to prevent future drift
3. Add formal state machine validation (e.g., GraphQL schema)
4. Create an integration test suite that validates all documented pipelines

---

## Impact Assessment

### If Errors Are NOT Fixed

- ❌ Users will struggle to understand the complete workflow
- ❌ Implementations will be incomplete or incorrect
- ❌ The "full orchestrator" claim is misleading
- ❌ Phase boundary enforcement will have gaps
- ❌ Cross-session resume (Mode B) may fail unexpectedly

### If Errors Are Fixed

- ✓ Pipeline becomes self-documenting and unambiguous
- ✓ Implementations can rely on authoritative sources
- ✓ All 5 skills are properly integrated
- ✓ Phase boundary enforcement is comprehensive
- ✓ Users can trust the documentation

---

## Conclusion

The SART Research Skills repository is well-designed, but the late integration of sart-research-graph created significant inconsistencies in the orchestrator documentation. These errors must be resolved to ensure the pipeline is reliable, understandable, and implementable.

**Total Errors Found**: 8  
**Critical**: 2 (pipeline architecture broken)  
**High**: 3 (functionality affected)  
**Medium**: 3 (clarity affected)  

**Estimated Fix Time**: 4-6 hours for experienced developer familiar with the codebase.
