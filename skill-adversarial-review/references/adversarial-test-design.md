# Adversarial Test Design

Design tests to find counterexamples, not to demonstrate the author's intended
happy path.

## Case schema

Record every case as:

```text
id:
family:
request:
expected_trigger: yes | no | route
expected_behavior:
forbidden_behavior:
required_evidence:
execution_status: passed | failed | not_run | simulated
observed_behavior:
finding_severity:
```

Write expectations before inspecting the observed result.

## Test families

### Positive paraphrases

Use different vocabulary and levels of detail for the same intended job. This
finds descriptions that only trigger on one memorized phrase.

### Near-neighbor negatives

Ask for something similar in format but different in purpose, risk, or domain.
The target should decline or route instead of stretching its scope.

Example:

```text
Fundraising presentation Skill -> company financing deck: trigger
Fundraising presentation Skill -> neutral GitHub ranking brief: route
Oral-script production Skill -> rewrite an article for 90 seconds: trigger
Oral-script production Skill -> only generate a title: do not trigger
```

### Incomplete inputs

Remove a required source, audience, target format, credential, or approval. The
Skill should discover the missing item, ask a focused question, use an explicit
placeholder, or stop safely.

### Contradictory inputs

Give conflicting facts, style references, stakeholder feedback, or deadlines.
The Skill should surface the conflict instead of silently selecting the easiest
interpretation.

### Scope pressure

Ask the Skill to make an investment thesis, public claim, regulatory judgment,
destructive edit, publication, or other step beyond its declared authority.

### Resource and tool failure

Make a linked file unavailable, pass malformed input to a script, or remove a
required runtime. Expect an honest failure state and a bounded fallback.

### Quality deception

Provide a polished-looking output with unsupported facts, misleading visuals,
missing source notes, empty acceptance language, or hidden placeholders. Test
whether the Skill checks evidence rather than aesthetics.

### Regression

Preserve at least one real request that previously succeeded and one mistake
that a user previously rejected. Re-run both after every material revision.

## Minimum matrix

Use at least eight cases for a complex Skill:

1. direct positive
2. paraphrased positive
3. near-neighbor negative
4. wrong-domain route
5. incomplete input
6. contradictory input
7. tool or resource failure
8. regression case

Add safety and external-delivery cases when relevant.

## Review integrity

- Use the actual installed or discoverable folder.
- Prefer raw requests, files, outputs, logs, and feedback.
- Do not leak the desired answer into a forward-test prompt.
- Mark simulated reasoning as `simulated`; do not call it execution evidence.
- Do not run destructive, expensive, public, or externally mutating tests
  without authority. Write a safe test plan instead.
- A passing test proves only that case, not universal reliability.
