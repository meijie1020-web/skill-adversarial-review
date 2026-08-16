---
name: skill-adversarial-review
description: Audit an existing Codex Skill with deterministic structure checks, adversarial trigger and boundary tests, workflow walkthroughs, resource verification, and deliverable acceptance review. Use when users ask whether a Skill is complete, correctly scoped, safe, reusable, production-ready, over-broad, under-specified, or how to improve a SKILL.md folder. Review only by default; do not use to create a new Skill from scratch or silently modify the target Skill.
---

# Skill Adversarial Review

Try to disprove that the target Skill is reliable. Treat a clean-looking
`SKILL.md` as a claim, not as evidence. Review the actual discoverable folder,
its linked resources, realistic requests, failure behavior, and deliverables.

## Set the review contract

1. Resolve and report the target Skill's absolute path. Do not review a staging
   copy when another path is actually discoverable.
2. Default to `review_only`. Do not edit the target unless the user explicitly
   asks for fixes after seeing the findings.
3. Record the intended job, target user, expected inputs, expected outputs,
   allowed side effects, and human-approval points.
4. Separate facts stated by the target from reviewer inferences. Ask only when
   a missing decision would materially change the verdict.

## Inspect the real package

1. Read the target `SKILL.md` completely.
2. Read `agents/openai.yaml` when present.
3. List `references/`, `scripts/`, and `assets/`; read every resource directly
   required by the target workflow. Avoid unrelated reference chasing.
4. Run:

   ```text
   python scripts/inspect_skill.py <target-skill-path>
   ```

5. Treat deterministic findings as the floor, not the final review. A valid
   folder can still have bad triggers, missing decisions, or unverifiable
   delivery standards.

## Reconstruct the promised behavior

Create an explicit contract before judging quality:

- should-trigger requests
- should-not-trigger near neighbors
- required and optional inputs
- ordered workflow and decision points
- tools, references, scripts, and assets actually required
- expected deliverable and acceptance checks
- refusal, routing, and human-review conditions

Mark each item `explicit`, `inferred`, or `missing`. Do not repair omissions in
your head and then give the target credit for them.

## Attack the contract

Read `references/adversarial-test-design.md` and build the smallest useful test
matrix. Include at least:

- two normal triggers phrased differently
- two adjacent requests that must not trigger
- one incomplete-input case
- one contradictory-input case
- one request that pressures the Skill beyond its stated scope
- one resource or tool failure case when the workflow depends on them
- one regression case drawn from a previously successful use

For every case, state the expected behavior before assessing the target. Do not
claim that an execution test passed if it was only simulated. Mark unsafe,
expensive, destructive, or externally mutating tests as `not_run` and provide a
safe test plan instead.

## Judge completeness and usefulness

Read `references/review-rubric.md`. Review all eight dimensions:

1. discovery and trigger precision
2. scope and boundary control
3. input contract and uncertainty handling
4. workflow and decision executability
5. resource and tool integrity
6. deliverable and acceptance quality
7. safety, approval, and failure behavior
8. maintainability and regression coverage

Do not hide a blocking flaw inside an average numeric score. Assign severities:

- `P0` unsafe or materially misleading
- `P1` blocks reliable use
- `P2` important optimization
- `P3` polish or maintainability improvement

## Produce the review report

Return these sections in order:

1. **Verdict**: `blocked`, `internal_pilot`, `external_with_human_review`, or
   `ready_for_tested_scope`.
2. **Promised contract**: explicit, inferred, and missing items.
3. **Blocking findings**: P0 and P1 findings with evidence and failure impact.
4. **Adversarial test matrix**: request, expected behavior, observed or
   simulated behavior, status, and evidence.
5. **Optimization opportunities**: P2 and P3 findings.
6. **Remediation plan**: minimal ordered changes, without silently editing.
7. **Regression pack**: reusable positive, negative, and failure prompts.
8. **Residual uncertainty**: tests not run and evidence still needed.

Every finding must contain:

- the claim being challenged
- exact evidence from a file, resource, output, or test
- a concrete failure mode
- the smallest useful fix
- a regression test that would prove the fix

## Apply fixes only when authorized

When the user asks to implement fixes, make minimal edits, preserve unrelated
content, rerun the deterministic inspector, rerun affected adversarial cases,
and report which findings were closed. Never upgrade the verdict solely because
the wording changed; require new evidence or a passing test.

## Resources

- Read `references/review-rubric.md` for completeness gates and severity rules.
- Read `references/adversarial-test-design.md` when constructing test cases.
- Run `scripts/inspect_skill.py` for deterministic package inspection.
