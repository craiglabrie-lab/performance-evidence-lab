# Roadmap

| Stage | Outcome | Status |
| --- | --- | --- |
| Workflow and agents | Analysis workflow, nine agent role files and Claude Code sub-agents, deterministic tooling with tests, style guide | Done |
| Tester and engineer views | Transaction summary, p90/p95/p99, errors by type, standard graphs, baseline comparison with comparability checks, conditional CPU-bound ceiling, input validation, execution metadata | Done |
| Concept documents | Handoff schema, agent tool contracts, orchestrator design (checkpoints, resume, human sign-off), cost and model routing, evaluation harness, baseline and regression design. Each labeled as a concept, in [docs/concepts/](../concepts/README.md) | Done |
| Recorded example runs | Both synthetic test runs analyzed by the agent team, every handoff recorded, scored against the answer key, and compared with a single-prompt baseline | Next |
| Repeatability | Several runs per test run, to measure how much the findings vary | Planned |
| Harder test runs | No single clear bottleneck, conflicting metrics, a valid run that passes every SLA, a monitoring gap on the tier that is the bottleneck | Planned |
| Coded orchestrator and typed handoffs | Build the [orchestrator](../concepts/orchestrator.md) and [handoff schema](../concepts/handoff-schema.md) concepts | Planned |
| Evaluation harness | Build the [evaluation harness](../concepts/evaluation-harness.md): repeated runs, automated scoring, a judge on a different model | Planned |
| Real result exports | Adapters that convert load testing tool exports and APM data into the same computed results summary | Planned |
| Model mix and cost | Smaller models for routine agents and a different model for the Peer Reviewer, with quality measured against cost | Planned |
| Independent evaluation | Authorized, anonymized real results analyzed and scored by an experienced performance engineer | Needs data access |

Every statement about how well the workflow performs is backed by recorded runs.

## Priorities from the December 17 review

1. **Correctness (PEL-09 through PEL-12).** Check that the final report preserves the lead’s results, verify baseline identity, require assigned tier reviews and compare think time and runtime settings. Regression coverage is in [test_review_controls.py](../../tests/test_review_controls.py).
2. **Recorded runs.** Run 02 and then 01. Publish handoffs, disagreements, recommendations, reports, misses, elapsed time, tokens and cost.
3. **Scoring.** Pilot a 100-point rubric covering validity (20), SLAs (15), bottleneck identification (20), evidence (15), cause classification (10), remediation (10) and release advice (10). Flag fabricated measurements, approval based on invalid evidence, unsupported confirmed causes and reversed decisions as automatic failures.
4. **Blind scenarios.** Start with two load peaks separated by a recovery period. Follow with authentication, OAuth, endurance, infrastructure consolidation and regional API scenarios. Use fictional systems and keep answers separate.
5. **Controlled comparison.** Compare one prompt, three agents and nine agents on identical inputs. Measure accuracy, unsupported claims, time, tokens and cost.
6. **README.** Lead with the release question, a completed report and measured results. Link to the workflow and reproduction steps.
7. **Import adapter.** Start with authorized LoadRunner Enterprise exports or JMeter JTL if those exports are unavailable. Check transaction, Vuser, error and monitoring coverage.
