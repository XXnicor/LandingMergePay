# Plan — <task-id>

State: DRAFT | READY | NEEDS_DECISION | INVALIDATED

## Contract summary

- outcome:
- acceptance criteria:
- non-goals:
- invariants:
- risk:

## Execution graph

```text
P1 → P2 → P3
```

## P1 — <title>

```yaml
objective:
depends_on: []
context:
  - path/symbol
changes:
  modify:
    - path/symbol
  create: [] # path + 1-line reason why existing files cannot host it
oracle:
  - command/action
invalidation:
  - condition
rollback:
  - strategy
risk: LOW | MEDIUM | HIGH | CRITICAL
human_gate: false
```

## P2 — <title>

```yaml
objective:
depends_on: [P1]
context: []
changes:
  modify: []
  create: []
oracle: []
invalidation: []
rollback:
risk:
human_gate:
```

## Final integration verification

- [ ] acceptance criteria covered
- [ ] focal tests
- [ ] static/type checks
- [ ] relevant integration/E2E
- [ ] post-green prune & diff inspection
- [ ] docs if required
- [ ] residual risks recorded

## Human decisions

None | list decision IDs from `decisions.md`.
