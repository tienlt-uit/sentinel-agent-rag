#!/usr/bin/env python3
"""Phân tích đặc tính một tập test BEIR (corpus.jsonl, queries.jsonl, qrels/test.tsv).
Báo cáo cỡ kho, độ dài tài liệu/truy vấn, số tài liệu liên quan mỗi truy vấn,
và TRẦN Recall@k đúng = mean(min(k, R_i) / R_i) — không phải k / mean(R).
Dùng: python3 -I analyze_beir.py <thư mục chứa corpus.jsonl, queries.jsonl, qrels/>"""
import json, sys, os, statistics as st
d = sys.argv[1]
corpus = [json.loads(l) for l in open(os.path.join(d, "corpus.jsonl"))]
queries = {json.loads(l)["_id"]: json.loads(l)["text"]
           for l in open(os.path.join(d, "queries.jsonl"))}
qrels = {}
tsv = os.path.join(d, "qrels", "test.tsv")
for i, line in enumerate(open(tsv)):
    if i == 0 and not line[0].isdigit() and "\t" in line:
        continue
    q, doc, rel = line.strip().split("\t")
    if int(rel) > 0:
        qrels.setdefault(q, []).append(doc)
rels = [len(v) for v in qrels.values()]
clen = [len((c.get("title", "") + " " + c.get("text", "")).split()) for c in corpus]
qlen = [len(queries[q].split()) for q in qrels if q in queries]
def ceiling(k):
    return st.mean(min(k, r) / r for r in rels)
print(f"Kho tài liệu: {len(corpus)}")
print(f"Truy vấn test: {len(qrels)}")
print(f"Tài liệu liên quan/truy vấn: mean={st.mean(rels):.2f} median={st.median(rels)} max={max(rels)}")
print(f"Độ dài truy vấn (từ): mean={st.mean(qlen):.1f} median={st.median(qlen)}")
print(f"Độ dài tài liệu (từ): mean={st.mean(clen):.1f} median={st.median(clen)}")
for k in (1, 5, 10):
    print(f"Trần Recall@{k}: {ceiling(k):.4f}   (so với k/mean(R) = {k/st.mean(rels):.4f})")
