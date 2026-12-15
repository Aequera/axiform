# ADR-0001: Keep Control as an isolated research track

- **Status:** Accepted for prototype development; revisit before product integration.
- **Date:** 2026-12-11

## Context

The repository contains a local-first desktop security workspace and a Python proof of concept for mediating AI agent actions. The desktop app currently registers project folders but does not monitor or control agents. Combining the product surfaces without clear boundaries could lead users to mistake planned UI for active enforcement or treat a demo broker as a hardened sandbox.

## Decision

Keep the Python oversight runtime and its security architecture as a distinct research track. Document its process boundary, threat assumptions, and readiness separately from the desktop app. Integrate the runtime into a desktop product only after the isolation, broker, approval, audit, adversarial testing, and independent review gates are met.

Use provider-neutral proposal and typed tool interfaces. Models can propose actions and advisory risk signals, but only the trusted broker, deterministic policy, authenticated human approval, and OS enforcement can authorize and constrain effects.

## Consequences

- Research claims and feature status remain tied to implemented code and evidence.
- The current desktop shell must not present the Python prototype as real agent containment.
- The oversight runtime can evolve and be evaluated independently of the desktop UI and model vendors.
- Integration is delayed until cross-platform isolation behavior is demonstrated; this may require multiple platform-specific implementations.

## Revisit when

The project has completed a versioned IPC design, managed process isolation on supported platforms, adversarial bypass evaluation, and an external security review—or when product requirements materially change.
