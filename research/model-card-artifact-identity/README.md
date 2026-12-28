# Trial 039 — Model artifact identity versus card publication

**December 28, 2026 · Version-pinned public metadata audit · Existing revision baseline matches.**

## Research question

Does a model artifact digest also establish that the same governance documentation has been published? Before reading the outcome, select four conventional non-generative image-classification model repositories and freeze the first eight commits returned by each public history endpoint. Compare the 28 successive listed-revision pairs, not necessarily Git parent edges. The hypothesis concerns documented metadata and artifact identity only; no model inference or legal analysis.

[Hugging Face's model-card documentation](https://huggingface.co/docs/hub/en/model-cards) treats license declarations as separate card metadata, and the [Hub API](https://huggingface.co/docs/huggingface_hub/en/package_reference/hf_api) supports pinned revision/file information. The [card API](https://huggingface.co/docs/huggingface_hub/v0.20.2/en/package_reference/cards) already supports metadata updates with revision guards. Ordinary pinned-revision comparison and metadata refresh are the strongest applicable baseline.

## Method and limits

Use only 32 pinned public model-info JSON endpoints, with a 1 MiB read cap. Assert each returned SHA equals its request. Compare recognized artifact path→LFS SHA-256 inventories when nonempty and complete. Recognized suffixes are .bin, .safetensors, .h5, .msgpack, .pth, .pt, .onnx, .tflite, .pb and .ckpt. This is not a complete model-system inventory: configurations, dependencies and unrecognized formats are outside the comparison. Compare README/license/copying Git blob identifiers and the card fields license, license_name, and license_link. Do not fetch file bodies, weights, outputs, or report individual model results. Historical API card fields are server-returned metadata, not independently authenticated historical legal terms.

## Findings

| Measure | Count |
| --- | ---: |
| Pinned revisions, exact returned SHA | 32 |
| Adjacent listed pairs | 28 |
| Pairs sharing ≥1 same-path artifact digest | 25 |
| Pairs with identical complete nonempty recognized inventories | 16 |
| Stable-inventory pairs with differing documentation blob maps | 14 |
| Stable-inventory pairs adding previously absent selected card declarations | 3 |
| Pairs with one nonempty license label changed to a different nonempty label | 0 |

All three declaration changes occurred where the previously listed card and selected documentation paths were absent and appeared in the newer listed revision; none changed an existing card's selected fields. A change of blob map does not establish a semantic change. Nine revision responses lacked cardData and two had no recognized artifact files. Every recognized artifact in the 30 nonempty inventories had a valid LFS digest.

Independent sequential replay returned all 32 exact requested SHAs, with identical lengths and canonical scoped projection hashes for all 32. Twenty-three complete raw JSON body hashes matched; nine differed in fields outside the canonical projection or the overall raw representation. The cause of those full-body changes was not established. The scoped counts independently reproduced exactly. No artifact or document bodies were retrieved.

## Decision

An unchanged recognized-artifact digest inventory does not establish unchanged card publication status. In this fixed sample, the three cases were **initial documentation publication**, not demonstrated license-term changes, access revocations or restrictions. Ordinary exact card comparison detects all three; revision equality detects all 28 listed transitions, which is overinclusive for this particular field check. No model safety difference, legal obligation/violation, downstream use, generalized rate, novel technique, or advantage over standard versioned metadata is established.

## Reproduce

```sh
python3 -B replay.py
```

The script sequentially requests exactly the 32 frozen public revision metadata URLs once, stops on errors, verifies the returned revision identity and compares scoped projections against recorded hashes. Full-body hashes are observational because they can change. It prints only manifests and aggregate counts, not card bodies, scores, artifact paths or weight digests. The independent version ran successfully; the public copy adds assertions for the observed counts. No additional live run was performed after the independent check.
