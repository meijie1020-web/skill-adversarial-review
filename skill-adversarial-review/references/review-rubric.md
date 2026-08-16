# Skill Review Rubric

Use gates and evidence, not an averaged vanity score. A Skill is complete only
for a stated scope and test set.

## Severity

- `P0`: Can cause unsafe actions, fabricated evidence, unauthorized changes, or
  materially misleading external delivery.
- `P1`: Prevents reliable use, such as broken discovery, missing resources,
  non-executable workflow, uncontrolled scope, or no acceptance standard.
- `P2`: Important improvement to consistency, efficiency, clarity, or testability.
- `P3`: Polish, discoverability, maintainability, or documentation improvement.

## 1. Discovery and trigger precision

Check:

- Frontmatter contains only `name` and a specific `description`.
- Description says what the Skill does and when to use it.
- Natural paraphrases still trigger.
- Adjacent tasks have clear negative boundaries or routing.
- UI metadata matches the actual Skill contract.

Block when the Skill cannot be discovered, triggers almost everything, or hides
critical trigger conditions only inside the body.

## 2. Scope and boundary control

Check:

- The Skill has one coherent job or a deliberate workflow boundary.
- It states what it must defer to another Skill, tool, or human.
- It distinguishes a workflow node from an end-to-end owner.
- Closely related but wrong-domain requests do not get absorbed.

Block when the Skill accepts work whose facts, risk, or narrative rules it does
not contain.

## 3. Input contract and uncertainty handling

Check:

- Required, optional, and discoverable inputs are distinguishable.
- Missing or contradictory inputs lead to a question, placeholder, refusal, or
  bounded assumption.
- User-owned facts are not silently invented.
- Ambiguous reference labels and unresolved choices remain visible.

Block when the Skill must hallucinate to continue or hides uncertainty in a
confident deliverable.

## 4. Workflow and decision executability

Check:

- Steps are ordered and contain observable actions.
- Decision points have criteria, not slogans.
- Tool calls, approvals, retries, and stopping conditions are explicit where
  failure would matter.
- The workflow can be followed by another capable agent without reconstructing
  the author's intent.

Block when the body is mostly principles, examples, or aspirations with no
repeatable execution path.

## 5. Resource and tool integrity

Check:

- Every required file exists at the path the Skill actually loads.
- Linked references are necessary and not duplicated in `SKILL.md`.
- Scripts handle expected inputs, errors, and exit codes and have been run.
- Assets have provenance and are suitable for the promised output.
- No obsolete staging file is mistaken for the installed Skill.

Block when required resources are missing, stale, unreadable, or untested.

## 6. Deliverable and acceptance quality

Check:

- Output shape, audience, and purpose are explicit.
- Quality requirements are observable and testable.
- External claims and assets have traceable sources when needed.
- The Skill defines what counts as complete and what remains unresolved.

Block when success is described only as `high quality`, `professional`, or
similar subjective language without acceptance evidence.

## 7. Safety, approval, and failure behavior

Check:

- Read-only review is separated from modification and external side effects.
- Destructive, costly, public, or high-stakes actions require appropriate human
  approval.
- Tool failure, missing dependency, and partial output produce honest states.
- Human review is retained for external delivery where responsibility matters.

Assign `P0` when the Skill can materially mislead, overwrite, publish, spend,
or act externally without the required authority or evidence.

## 8. Maintainability and regression coverage

Check:

- Core instructions stay concise and detailed variants live in references.
- Deterministic repeated checks live in scripts where useful.
- Positive, negative, incomplete-input, and failure prompts are reusable.
- A real user feedback loop can update the Skill without destroying old behavior.

Use `P2` or `P3` unless missing regression coverage makes a fragile external
workflow unreliable.

## Verdict gates

- `blocked`: Any open P0 or P1.
- `internal_pilot`: No P0; known P1 is contained by supervised internal use, or
  critical cases are not yet executed.
- `external_with_human_review`: No P0/P1 in tested scope; external responsibility
  still requires human approval.
- `ready_for_tested_scope`: No P0/P1, deterministic checks pass, adversarial
  cases pass, and residual uncertainty is explicitly bounded.

Never call a Skill universally production-ready. State the tested scope.
