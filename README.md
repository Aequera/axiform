![Axiform Research — Evidence. Authority. Recovery.](docs/visuals/research-masthead.svg)

# Axiform

**Independent research into evidence-aware AI infrastructure.**

[Website](https://axiform.dev) · [Research log](research/RESEARCH_LOG.md) · [Reproduce results](research/REPRODUCIBILITY.md) · [Roadmap](ROADMAP.md) · [Security](SECURITY.md)

When autonomous systems operate across different tools and providers, a successful response may not prove an action was authorized, or even that the intended effect occurred. Axiform studies how to establish trustworthy evidence of execution and recover safely after ambiguous failures.

> **Research in progress.** This is an experimental repository, not a released security product. We report null results, compare against established methods and do not claim a breakthrough or commercial advantage without evidence.

## Research

Three questions guide the work:

| Area | Research question |
| --- | --- |
| Evidence | How can an independent verifier determine what actually happened? |
| Authority | Can evidence distinguish an authorized action from an identical but unauthorized effect? |
| Recovery | When must a system hold a retry, and when is it safe to continue? |

**27 public research-log entries** are documented in the [evidence log](research/RESEARCH_LOG.md), including sources, method, results and limitations.

| Study | Verified finding | Outcome |
| --- | --- | --- |
| [027 — Receipt absence](research/receipt-absence/README.md) | 24 repeatable SQLite histories: scope-aware retention and an enforced fence resolve six safe absences. | Equivalent to native SQL. |
| [026 — Action attribution](research/effect-attribution/README.md) | Current value alone leaves nine of ten modeled histories ambiguous. | Complete correlated evidence resolves the model. |
| [025 — Recovery identity](research/native-recovery-key/README.md) | Failed orchestration can leave a committed effect; stable logical receipts prevented duplicate effects. | Existing transactional technique. |
| [024 — Plan and effect](research/native-plan-apply/README.md) | Native state experiments distinguish early rejection from partial application. | Existing early validation is stronger for the tested cases. |
| [001–005 — Systemic risk experiments](research/systemic-ai-risk/README.md) | Controlled evaluations compare model-pairing and recovery policies against stronger comparisons. | No novel improvement established. |

[Explore all studies and experimental branches →](research/README.md)

## Reproduce selected results

From the repository root, with Python 3.12 or newer:

```sh
python3 research/reproduce.py
python3 -m unittest discover -s research -p test_reproduce.py
```

This standard-library replay checks the exact JSON outcomes of studies 019–020, 022, 026 and 027 against committed fixtures. It uses no live cloud account or external provider APIs. Other results have separate platform/data requirements documented in the [reproduction guide](research/REPRODUCIBILITY.md).

## Repository map

| Component | Location | Maturity |
| --- | --- | --- |
| Research | [research/](research/README.md) | Evidence, selected snapshots, test scripts |
| Studio | [src/](src/) · [src-tauri/](src-tauri/) | Earlier local desktop prototype |
| Control | [python/](python/README.md) | Earlier Python oversight prototype |
| Experimental continuity & recovery | [branch inventory](docs/BRANCH_REVIEW.md) | Unmerged, independently reviewed before integration |
| Website | [site/](site/) · [axiform.dev](https://axiform.dev) | Historic source and separate live site |
| HQ | [AXIFORM.md](AXIFORM.md) · [STATUS.md](STATUS.md) · [TASKS.md](TASKS.md) | Mission, verification and coordination |

[Historical Studio development instructions →](docs/STUDIO_DEVELOPMENT.md)

## Work with Axiform

- [Contributing](CONTRIBUTING.md): propose a measurable question or a focused code change.
- [Pull requests](https://github.com/Aequera/axiform/pulls): review isolated changes and test evidence before integration.
- [Issues](https://github.com/Aequera/axiform/issues): reproducibility questions and research proposals.
- [Security policy](SECURITY.md): report sensitive findings privately, never in a public issue.

Research materials are publicly visible; no repository-wide open-source license has been approved. Third-party materials retain their respective licenses. See [provenance and license notes](docs/THIRD_PARTY_LICENSES.md).

**Axiform · Evidence. Authority. Recovery.**  
[axiform.dev](https://axiform.dev)
