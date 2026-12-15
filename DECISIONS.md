# Axiform decision register

| Decision | Status | Rationale or record |
| --- | --- | --- |
| HQ maintains one coordination record across four workstreams. | Founder-directed | Root coordination files contain current priorities, observed status, ownership, and decisions. Subsystem docs retain technical detail. |
| Security owns the commercial five-module desktop product. | Founder-directed | Axiform Studio is the current implementation name. A runtime branding migration requires a scoped task and compatibility review for persisted data and identifiers. |
| Control remains an independent oversight engine. | Founder-directed | The engine can serve multiple consumers, including the future desktop Control Center. Core publication remains subject to license and release decisions. |
| Make the Control core free at release and offer Security as a paid commercial product. | Founder-directed | Keep licensing and billing disclosures separate. The Control license, Security pricing, and commercial terms remain pending. |
| Isolate the Python Control research track from desktop runtime. | Existing ADR | [ADR 0001](docs/decisions/ADR-0001-control-isolated-research-track.md). |
| Use Python enforcement primitives in the reference prototype. | Existing ADR | [ADR 0002](docs/decisions/ADR-0002-python-enforcement-primitives.md). |
| Use `axiform.dev` for the company website. | Founder-directed | Existing Site publication and Cloudflare DNS are the deployment path for the current version. |
| Choose the authoritative private source remote and review publication boundaries. | Pending founder decision | Connected remote is `Aequera/axiform`. GitHub lists a distinct private `Aequera/axiform.` with a trailing period. See [STATUS.md](STATUS.md). |

Record new architectural decisions with their status, alternatives evaluated, rationale, and consequences. Link subsystem ADRs here when they affect other workstreams.
