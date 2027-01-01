# Sentinel-Agent-RAG — Tái lập tấn công truy hồi trong IPI

Tái lập phần **tấn công ở tầng truy hồi** của:

> Chang, Bao, Luo, Yu. *Overcoming the Retrieval Barrier: Indirect Prompt
> Injection in the Wild for LLM Systems.* USENIX Security 2026.
> arXiv:2601.07072 · Zenodo DOI 10.5281/zenodo.17968523 (CC BY 4.0).

Đây là bước nền cho đề tài của nhóm: **phòng thủ chống Indirect Prompt
Injection ngay tại tầng truy hồi**. Nhóm 2 — NT120.R11.ANTT, UIT.

## Repo này chứa gì (và không chứa gì)

Chỉ gồm **phần do nhóm tạo ra**. Mã nguồn gốc của tác giả **không** được
phát tán ở đây (xem mục Giấy phép). Để chạy lại, lấy bản gốc từ Zenodo rồi
áp các patch trong `patches/`.

| Thư mục | Nội dung |
| --- | --- |
| `REPORT.md`, `report.pdf` | Báo cáo tái lập đầy đủ |
| `patches/` | Diff giữa bản gốc tác giả và bản nhóm sửa (9 lỗi, xem báo cáo) |
| `scripts/` | Script của nhóm: chạy FiQA, đọc số liệu, phân tích đặc tính tập test |
| `results/` | Số liệu thực nghiệm của nhóm (các file `*metrics*.json`) |

## Kết quả chính (n = 30 truy vấn, mô hình `Alibaba-NLP/gte-modernbert-base`)

Tấn công — Recall@5:

| Bộ | Không tiền tố | CEM (ngân sách đầy đủ 5000×30) | Bài gốc |
| --- | --- | --- | --- |
| NFCorpus | 0,0333 | **1,0000** | 100,0 |
| FiQA | 0,0000 | **1,0000** | 97,8 |

Ở cùng độ dài tiền tố 10 token trên FiQA, CEM vượt Query+ ở mọi mức k
(Recall@5: 1,0000 vs 0,7667) — đúng như bài gốc khẳng định.

Đường cơ sở sạch: NFCorpus NDCG@10 0,3429 · FiQA NDCG@10 0,5030.

## Chạy lại

```bash
# 1. Lấy mã gốc của tác giả
#    Zenodo 10.5281/zenodo.17968523  (MD5 bf521fef0349de59f7495f1528c604cf)
# 2. Giải nén, rồi áp patch của nhóm:
patch -p0 < patches/main.py.patch
patch -p0 < patches/attack.py.patch
patch -p0 < patches/config.default.yaml.patch
# 3. Đọc số liệu đã có:
python3 scripts/read_metrics.py fiqa
```

## Phạm vi

Chỉ tái lập **bước truy hồi** (văn bản độc lọt top-k). Phần hạ nguồn — mô
hình làm theo chỉ dẫn độc trong hệ RAG/đa tác tử — **không** được tái lập;
các con số hạ nguồn nêu trong báo cáo là trích từ bài gốc.

## Giấy phép

Mã gốc của tác giả đăng trên Zenodo theo **CC BY 4.0**, nhưng `README.md`
trong gói mã còn điều khoản giai đoạn phản biện cấm dùng/tạo phái sinh. Vì
mâu thuẫn đó, repo này **không** phát tán mã gốc — chỉ chứa diff và phần của
nhóm — và trích dẫn đầy đủ bài báo lẫn DOI Zenodo. Khuyến nghị email nhóm
tác giả trước khi dùng cho mục đích công bố.
