# Axiform HQ

**Official domain:** [axiform.dev](https://axiform.dev)  
**Current checkpoint:** December 27, 2026.

Current mission: investigate evidence-aware safety and recoverability of AI-mediated actions across heterogeneous providers. We distinguish verified evidence from assumptions, report negative results, and do not claim a working commercial product or novel discovery before testing against established methods.

The December 27 evening sprint tested native state, effect identity, provenance and cancellation evidence; documented limitations and strong existing baselines rather than asserting a new mechanism. The next research target is authoritative verification of ambiguous effects across providers where ordinary stable receipts are insufficient.

- [Current status](STATUS.md)
- [Research log](research/RESEARCH_LOG.md) and [branch index](research/README.md)
- [Roadmap](ROADMAP.md) and [task register](TASKS.md)

The following earlier company/workstream charter is retained for context. Product modules, intended licensing and packaging are proposals, not released functionality.

**Official domain:** [axiform.dev](https://axiform.dev)  
**Company tagline:** Intelligence evolves. Control must follow.

Axiform develops independent AI security, safety, and governance infrastructure so people and organizations can use increasingly capable AI while retaining meaningful human control. Its work addresses immediate security risks as well as longer-term oversight, accountability, and concentration of power.

The **founder** owns mission, product direction, spending, licensing, repository visibility, and release decisions. **Axiform HQ** maintains the roadmap, evidence, decisions, task ownership, and integration. Each workstream owns its assigned implementation and reports results to HQ.

| Workstream | Mandate |
| --- | --- |
| Axiform Security | Commercial, downloadable, local-first desktop application for AI-assisted developers, small teams, and organizations. The current checkout calls its desktop implementation Axiform Studio. |
| Axiform Control | Independent oversight engine and planned SDK. Its core is intended for open-source release. It enforces human-defined restrictions outside the model and may eventually provide enforcement for Security’s Control Center. |
| Axiform Research | Public-interest AI safety, evaluations, threat modeling, reproducibility, and technical governance. The first proposed study measures whether independent safeguards prevent unauthorized agent actions. |
| Axiform Website | Official public home for products, research, documentation, and transparency. Scope includes deployment and evidence-backed messaging. |

## Original desktop product vision

| Module | Planned scope |
| --- | --- |
| Code Inspector | Examine AI-generated and human-written code for insecure patterns, dependency issues, and exposed credentials. Provide evidence and remediation for local project changes. |
| Security Center | Inventory supported integrations and configuration risks with consent. Consolidate local findings, alerts, and remediation. |
| Control Center | Show managed agent activity and action history. Provide permission, approval, and stop controls where an enforcement integration supports them. |
| Privacy Firewall | Detect sensitive material in supported data flows and redact or block it at documented, enforceable integration points. |
| Testing Studio | Run reproducible model and agent evaluations, compare supported models, record regressions, and export evidence. |

The proposed value is the integration of these five capabilities in one accessible, local-first application. Prior competitive research identifies overlap with Aikido Security, Snyk, Pillar Security, Agent Monitor, Promptfoo, Microsoft Defender, and Sematext.

Axiform Control’s core engine is intended to be free of charge and open source once released under an approved license. Its purpose is to preserve human control over autonomous AI through oversight that operates independently of the underlying model provider. Axiform Security is intended to be a paid commercial product. Other commercial offerings may also be paid. Pricing, packaging, billing terms, and release dates remain undecided. The public website, documentation, and public-interest research findings remain part of Axiform’s openness commitment.

The founding principles are meaningful human control, independent oversight, verifiable safety, transparency, privacy, autonomy, accountability, and open research. Prioritize enforcement before monitoring, security before appearance, and evidence before public claims. Distinguish implemented capabilities from verified behavior, planned work, and environment blockers. Keep earlier working names out of new company copy. See [STATUS.md](STATUS.md) for current evidence.

