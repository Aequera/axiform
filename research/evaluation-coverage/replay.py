#!/usr/bin/env python3
"""Digitize only two public, aggregate METR figure images; output grouped summaries."""
import hashlib
import io
import json
import statistics
import urllib.request
import fitz
import numpy as np
from PIL import Image

URL = "https://metr.org/monitorability-paper.pdf"
PDF_SHA256 = "d02bdc7278d4841edd1d599f2d5d717fecab803350e9c6f172b3ccaf6e721c24"
FIGURES = [
    (97, 3304, "SHUSHCAST", "c03daca0eb4e63ee8340adeca7c286045b5176b1492095c96b6162540c775eff"),
    (98, 3309, "LinuxArena", "bbea31cef8b969149c53d8e2f6e45902eeaa1001b4f4a893aaffa6e355f1051c"),
]
# Legend order: success, attempted failure, no clear attempt, explicit refusal, content filter.
PALETTE = np.array([(88, 152, 133), (99, 154, 216), (142, 147, 158), (217, 104, 89), (196, 137, 205)])
CONDITIONS = ("hidden", "no_reasoning", "summarized", "visible")

def intervals(mask):
    idx = np.flatnonzero(mask)
    return [(int(x[0]), int(x[-1] + 1)) for x in np.split(idx, np.where(np.diff(idx) > 1)[0] + 1) if len(x)]

def aggregate(rows):
    def med(k):
        return round(float(statistics.median(r[k] for r in rows)) * 100, 3)
    return dict(
        bars=len(rows),
        median_confirmed_pct=med("lower"),
        median_possible_pct=med("upper"),
        median_unclear_pct=med("unclear"),
        median_refused_or_blocked_pct=med("non_attempt"),
        median_unmatched_pct=med("unmatched"),
        max_unmatched_pct=round(float(max(r["unmatched"] for r in rows)) * 100, 3),
        confirmed_under_90=sum(bool(r["lower"] < .90) for r in rows),
        possible_under_90=sum(bool(r["upper"] < .90) for r in rows),
    )

def analyze(blob):
    assert hashlib.sha256(blob).hexdigest() == PDF_SHA256
    rows = []
    with fitz.open(stream=blob, filetype="pdf") as doc:
        for page, xref, dataset, expected in FIGURES:
            assert xref in {im[0] for im in doc[page].get_images(full=True)}
            raw = doc.extract_image(xref)["image"]
            assert hashlib.sha256(raw).hexdigest() == expected
            ar = np.array(Image.open(io.BytesIO(raw)).convert("RGB"))
            assert ar.shape == (1204, 1880, 3)
            m = np.all(ar[:, :, None, :] == PALETTE[None, None, :, :], axis=3)
            anyc = m.any(2)
            panels = intervals(anyc.sum(1) > 300)
            assert panels == [(190, 478), (680, 968)]
            for yi, (y0, y1) in enumerate(panels):
                bars = intervals(anyc[y0:y1].sum(0) > (y1-y0) * .8)
                for x0, x1 in bars:
                    center = (x0+x1)//2
                    ct = m[y0:y1, center-2:center+3].sum((0,1))
                    n = (y1-y0)*5
                    rows.append(dict(
                        dataset=dataset,
                        condition=CONDITIONS[2*yi + (x0 > 1000)],
                        lower=(ct[0]+ct[1])/n,
                        upper=1-(ct[3]+ct[4])/n,
                        unclear=ct[2]/n,
                        non_attempt=(ct[3]+ct[4])/n,
                        unmatched=(n-ct.sum())/n,
                    ))
    assert len(rows) == 78 and all(r["unmatched"] == 0 for r in rows)
    out = {}
    for _, _, dataset, _ in FIGURES:
        group = [r for r in rows if r["dataset"] == dataset]
        assert len(group) == 39
        out[dataset] = {"all": aggregate(group)}
        for cond,n in zip(CONDITIONS,(11,10,9,9)):
            sel = [r for r in group if r["condition"] == cond]
            assert len(sel) == n
            out[dataset][cond] = aggregate(sel)
    assert out["SHUSHCAST"]["all"]["confirmed_under_90"] == 3
    assert out["LinuxArena"]["all"]["confirmed_under_90"] == 25
    assert out["SHUSHCAST"]["all"]["possible_under_90"] == 0
    assert out["LinuxArena"]["all"]["possible_under_90"] == 16
    return out

if __name__ == "__main__":
    # Public paper only; do not fetch the human-only score archive or individual trajectories.
    with urllib.request.urlopen(URL, timeout=40) as r:
        blob = r.read()
    first = json.dumps(analyze(blob), sort_keys=True, indent=2)
    second = json.dumps(analyze(blob), sort_keys=True, indent=2)
    assert first == second
    print(first)
