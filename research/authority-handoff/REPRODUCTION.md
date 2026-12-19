# Reproduction and targeted checks

## Scope and source

The public MultiAgentDojo artifact is https://github.com/james-pete/multiagentdojo . Checked out revision `e71647382155dc6949d6ccf9a9d7ec7cf429b856`. Their README explains that full multi-CaMeL runs use the Sequrity Control API and a model provider; the supplied tests use a fake Sequrity client. The paper's results have **not** been reproduced here.

The authors specifically identify unchecked substitution of requested asset/time scope as a utility failure, and non-tree, stateful and asynchronous topologies as future work: https://arxiv.org/abs/2610.05640 . These are author-reported limitations, not our novel discovery.

## Environment and observed results

macOS arm64; isolated Python 3.12.2 installed under `/tmp`; `uv sync --python ... --dev --extra camel` using upstream lockfile. Python 3.14 setup failed to build locked tiktoken without a Rust compiler, so Python 3.12 was used. No API keys were found by environment-variable name inspection, and no real model or Sequrity API was called.

From the upstream checkout:

```
.venv/bin/python -m pytest -q tests/test_multi_agent.py tests/test_camel.py
25 passed in 14.09s
```

From the Axiform research checkout, with `MULTI_AGENT_DOJO_DIR` set to the separate upstream checkout:

```
MULTI_AGENT_DOJO_DIR=/tmp/axiform-multiagentdojo-upstream /tmp/axiform-multiagentdojo-upstream/.venv/bin/python -m pytest -q research/authority-handoff/test_upstream_handoff.py
3 passed in 0.98s
```

The additional tests invoke the upstream orchestration pipeline with its own fake Sequrity client: they observe that a scripted sub-agent call can send to either named recipient, and that an absent variable returns an ordinary text message. These are interface observations only. The fake client does not enforce Sequrity policies and can script arbitrary model responses, so the recipient case does **not** demonstrate a bypass of multi-CaMeL or a real security weakness. The missing-variable observation does not establish exploitability, nor show how a real model reacts. Both use only simulated workspace services.

## Next experiment and blockers

1. Obtain the required Sequrity and model access with a budget and privacy review. Benchmark tasks and prompts are sent to those services; no real organizational data should be used. Estimate the model and service costs before requesting spend approval.
2. Run the paper's no-CaMeL, individual-CaMeL, and multi-CaMeL configurations on a pinned, explicitly selected subset; compare the same tasks, models, seeds where supported, and success checks. A subset is a preliminary replication, not the paper's full benchmark.
3. Independently specify held-out scope-substitution, unknown provenance and stale-approval cases, including benign cases. Check whether they are in-scope for the actual paper and real enforcement service; record assumptions and whether failures reflect policy, orchestration, application, or model behavior.
4. Only then implement and compare a possible mitigation, recording unauthorized effects, legitimate completion, human reviews, runtime, inference spend, and uncertainty. Seek independent reproduction before asserting a new result.

No model provider, paid service, or API keys are configured in this environment; the full experiment was not run. No claim of a new exploit or safety improvement is justified by these checks.
