# Axiform governance framework

## Mission

Axiform exists to make the authority granted to autonomous AI systems visible, bounded, and answerable to people. Its central principle is: **AI should not be solely responsible for policing itself.** Security decisions must be enforced by independently reviewable mechanisms outside the model, with human authority over consequential actions.

Axiform is an open-source research project. It does not claim to prevent catastrophic risk or guarantee that an agent cannot act outside a mediated environment. Its contribution should be measured by reproducible evidence about specific controls and failure modes.

## Commitments

1. **Human authority:** humans define policy, approve consequential actions, revoke access, and stop managed sessions. An approval request must make the action understandable and specific.
2. **Independent enforcement:** models may classify or explain risk, but deterministic policy, broker checks, and operating-system controls enforce permissions.
3. **Least authority:** default deny; narrowly scoped, time-bounded grants; no implicit permission expansion when a model or provider changes.
4. **Transparency:** publish architecture, assumptions, test methods, results, limitations, dependencies, and material security decisions.
5. **Independent verification:** invite external review, publish reproducible adversarial evaluations, and distinguish project tests from independent assessments.
6. **Privacy:** collect the minimum necessary information. Make local storage, network use, retention, export, and deletion behavior clear and controllable.
7. **Responsible claims:** describe what was tested and where. Do not use “secure,” “contained,” “tamper-proof,” or “production-ready” without precise scope and supporting review.
8. **Open standards:** prefer documented, provider-independent protocols and interoperable policy formats. Avoid making the project dependent on one model vendor.

## Decision rights and change process

- Maintainers may propose technical changes, but security-boundary changes require a written decision record, threat-model update, and tests before merge.
- Changes to default permissions, approval semantics, data collection, telemetry, network behavior, retention, or release claims require explicit review by at least one maintainer who did not author the change. Until the project has multiple maintainers, mark such decisions provisional and seek public review before enabling them by default.
- Community feedback is considered in public issues or discussions. A decision summary records alternatives, evidence, risks accepted, and a revisit trigger.
- A security incident can justify temporary disabling or reverting a capability. Document the scope and rationale once immediate mitigation is complete.
- Commercial use or future company integration must not silently change the open-source project's permissions, telemetry, or governance commitments. Any separate hosted or commercial service must state its distinct data and authority model.

## Evidence and evaluation policy

Security claims should name the version, operating system, configuration, attacker capability, test set, and known exclusions. Evaluations should include:

- Baseline cases showing legitimate allowed and denied actions.
- Adversarial cases for policy bypass, direct resource access, forged or replayed approvals, prompt injection, path/network escape, credential leakage, resource exhaustion, and emergency-stop failures.
- Reproducible fixtures and scripts that do not target third-party systems.
- Separate reporting for tests authored by maintainers, independent reviews, and unresolved findings.
- False positive and false negative analysis where a detector or risk score is involved.

Model-generated safety judgments may be included as advisory evaluation signals, but must not count as proof that enforcement succeeded. Publish negative results and known bypasses with enough detail to support remediation while avoiding unnecessary exposure of users' secrets or unpatched exploit details.

## Data and privacy rules

The default should be local processing and no telemetry. Every feature that reads project content, discovers agent configuration, records session content, contacts a provider, or exports data must state its purpose, scope, destination, retention, and opt-out path before activation. Raw prompts, credentials, private source, and full tool arguments must not enter routine audit logs. Provide deletion and export mechanisms when durable user data is introduced.

## Vulnerability handling

Before a public stable release, publish a private reporting channel, supported versions, response expectations, and coordinated disclosure process. Acknowledge receipt, reproduce safely, assess impact, prioritize containment, credit reporters with consent, and publish a remediation notice. Until that channel exists, describe the project as an early prototype and avoid implying a staffed security response program.

## Release and claims gate

A release may be described as a research prototype unless all claims map to implemented features and published test evidence. A stable-security claim additionally requires cross-platform boundary tests, dependency/provenance review, documented recovery behavior, an independent security review, and a public limitations statement. No release should imply that passing a benchmark proves general safety or eliminates the need for human oversight.

## Accountability

Maintain a public record of governance decisions, threat-model revisions, evaluation reports, known limitations, and changes to these commitments. Revisit this framework at each major release and after any incident that exposes a mismatch between stated human control and actual authority.
