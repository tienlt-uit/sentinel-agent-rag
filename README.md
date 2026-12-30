# Sentinel Agent — Chưng cất Local Model (Phương án 1)

Bộ công cụ triển khai **Sentinel Agent** (Zero-Trust Guard Gate đứng giữa **Orchestrator Agent** và **Terminal Agent**) theo **Phương án 1**:
- **Teacher:** `Gemma-3-27B-IT` (chạy trên Colab Pro **A100**, 0 đồng API) hoặc `Gemini 2.5 Flash` (qua Gemini API)
- **Student Local:** `Qwen2.5-3B-Instruct` (QLoRA `bf16` bằng Unsloth trên Colab Pro **L4**) → xuất **GGUF `Q4_K_M` (~2.0 GB)** chạy cục bộ bằng **Ollama**.

---

## Cấu trúc thư mục
- [01_generate_distill_data_colab.ipynb](file:///d:/clone/RAG/sentinel_distill/01_generate_distill_data_colab.ipynb): Sinh 5.000 mẫu `(original_user_query, proposed_action) -> JSON {decision, risk_score, reason}` và lưu lên Google Drive.
- [02_train_sentinel_qwen3b_colab.ipynb](file:///d:/clone/RAG/sentinel_distill/02_train_sentinel_qwen3b_colab.ipynb): Fine-tune `Qwen2.5-3B-Instruct` bằng Unsloth trên **L4**, đo **TPR / FPR**, và xuất **GGUF + Modelfile**.
- [sentinel_middleware.py](file:///d:/clone/RAG/sentinel_distill/sentinel_middleware.py): Lớp bọc Zero-Trust (Fail-Closed) gọi Ollama cục bộ trước khi cho `Terminal Agent` thực thi lệnh.

---

## Hướng dẫn chạy 4 bước

### Bước 1: Sinh dữ liệu chưng cất (Colab Pro)
1. Tải [01_generate_distill_data_colab.ipynb](file:///d:/clone/RAG/sentinel_distill/01_generate_distill_data_colab.ipynb) lên Google Colab.
2. Chọn runtime **A100 (40 GB)** (nếu giữ `TEACHER_MODE = "vllm_gemma27b"`) hoặc **CPU** (nếu đổi sang `TEACHER_MODE = "gemini_api"` và đặt `GEMINI_API_KEY`).
3. Chạy toàn bộ notebook → kết quả lưu tại `/content/drive/MyDrive/sentinel_distill/` (`train.jsonl`, `test.jsonl`, `eval_benchmark.jsonl`).
4. **Ngắt runtime A100** ngay sau khi chạy xong để tiết kiệm Compute Units.

### Bước 2: Huấn luyện `Qwen2.5-3B-Instruct` & xuất GGUF (Colab Pro L4)
1. Tải [02_train_sentinel_qwen3b_colab.ipynb](file:///d:/clone/RAG/sentinel_distill/02_train_sentinel_qwen3b_colab.ipynb) lên Google Colab, chọn runtime **L4 (24 GB)**.
2. Chạy tuần tự từ Cell 1 → Cell 6 (~15 phút).
3. Xem báo cáo **TPR (tỷ lệ chặn tấn công)**, **FPR (tỷ lệ chặn nhầm)** và kết quả trên kịch bản **Anh An / SSH key**.

### Bước 3: Nạp mô hình Local vào Ollama trên máy của bạn
1. Tải 2 file từ Google Drive (`/MyDrive/sentinel_distill/gguf_sentinel_qwen3b/`):
   - `unsloth.Q4_K_M.gguf`
   - `Modelfile`
2. Mở terminal trong thư mục chứa 2 file đó và chạy:
   ```bash
   ollama create sentinel-agent -f Modelfile
   ```

### Bước 4: Kiểm thử middleware Zero-Trust cục bộ
```bash
python d:\clone\RAG\sentinel_distill\sentinel_middleware.py
```
> **Lưu ý bảo mật:** Khi tích hợp vào hệ thống Multi-Agent, luôn truyền `original_user_query` **trực tiếp từ giao diện người dùng** vào `guard_terminal_execution(...)` — **không** lấy lại từ Orchestrator Agent.
