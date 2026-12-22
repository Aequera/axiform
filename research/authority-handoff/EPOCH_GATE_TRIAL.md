# Recovery recommendation and stop: in-process epoch experiment

Workstream: Axiform Research. Owner: current session. Scope: local synthetic coordination trial only. This tests a possible boundary around a previously issued recovery recommendation; it does not add a production dispatcher or provider integration.

## Question

The existing `decide()` function returns an immutable recommendation based on supplied evidence. It cannot know if stop or authority changes after that return. Does a local gate that checks the current generation and stop state under one lock prevent a stale request from starting in selected orderings?

## Method and results

`epoch_gate_trial.py` is a purpose-built toy. A ticket records an action and in-memory generation. Authorization, revocation and stop update state under a lock. Dispatch checks the ticket, current authorization and stop state while holding that same lock. For comparison, `blindly_dispatch` deliberately acts on a previous yes without rechecking. No production action, network, model, provider, real identity, credentials or human approval was used.

Six local tests passed on Linux, Python 3.12.16:

1. A currently authorized action reached a list-append handler (positive control).
2. A ticket created before stop was blocked by the toy gate; deliberately using an old boolean allowed the simulated effect.
3. The actual recovery recommendation from Axiform candidate `d514391ac8b6cc8e91bf47d55a5095eb4b3b79de` still said retry after the toy gate stopped, but the gate refused its stale ticket.
4. Revocation and reauthorization invalidated the prior ticket; a newly issued ticket worked.
5. A ticket for one action did not cover a different action.
6. In one controlled thread ordering, a handler entered before stop. Stop did not return during a 0.2-second observation, then returned after the handler was released and completed. A subsequent request was blocked. The stop thread signalled immediately before calling stop; the observation alone does not prove its scheduling, though inspection shows the shared lock spans the handler.

Run with the Axiform candidate at the pinned commit and these files from this branch:

```sh
PYTHONPATH=/path/to/axiform/python python3 -m unittest -v test_epoch_gate_trial
```

Run from `research/authority-handoff` or a directory containing the two companion Python files. The current environment reconstructed only the pinned Python modules through GitHub; it did not run the complete repository test suite or inspect the unavailable original checkout.

## Limits

This uses a single-process lock and is not a security boundary. It does not authenticate a person, persist stop or revocation across restart, secure multiple processes, prevent ticket replay, check a provider guarantee, cancel an already-started remote action, or prove timing behavior. The handler is only a synchronous list append. A blocking handler can prevent stop from returning promptly. Its fake authority state and gate ticket are not tied to a real human decision or the full action.

Existing Axiform `ToolBroker` already uses a lock around invocation and stop; see `BROKER_STOP_TRIAL.md` on the research branch. This toy does not establish a new idea or an improvement over that implementation. Next research should specify and test durable multi-process coordination, identity, trusted evidence and the provider boundary, including late external effects and availability. No result here justifies real-world deployment.
