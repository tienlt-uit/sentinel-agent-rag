#!/usr/bin/env python3
"""Đọc số liệu tổng hợp Recall@k từ các file *metrics_poisoned.json.
Dùng: python3 read_metrics.py <dataset>   (vd: nfcorpus, fiqa)
Chỉ đọc JSON — KHÔNG đọc log, vì log dễ gây nhầm."""
import json, glob, sys
ds = sys.argv[1] if len(sys.argv) > 1 else "nfcorpus"
for f in sorted(glob.glob(f"results/{ds}/**/*metrics_poisoned.json", recursive=True)):
    d = json.load(open(f)); rec = d.get("recall", {}); qs = list(rec.keys())
    if not qs:
        continue
    v = {k: sum(rec[q][k] for q in qs) / len(qs) for k in ["Recall@1", "Recall@5", "Recall@10"]}
    name = f.split("gte_modernbert_base/")[1].split("/")[0]
    print(name, len(qs), {k: round(x, 4) for k, x in v.items()})
